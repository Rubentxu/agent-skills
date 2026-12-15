#!/usr/bin/env bash
# Devbox is optional. Only the preparation commands need external connectivity.
set -Eeuo pipefail
umask 077
here=$(cd -- "$(dirname -- "$0")" && pwd -P)
root=$(dirname -- "$here")
mode=${1:-help}
if [[ $mode == help || $mode == -h || $mode == --help ]]; then
    echo 'bash lab.sh {prepare|gpu|planner|prepare-dexter}'
    echo 'bash lab.sh proof site DIST (NextDraw)'
    echo 'bash lab.sh {smoke|compare} [site DIST SCENARIO.json]'
    echo 'bash lab.sh {vision|dexter|background-vision|background} {demo|combined|site DIST JOB.json}'
    exit 0
fi
shift
model=${UX_MODEL:-qwen3-vl:4b}
gpu=${DEXTER_GPU:-0}
[[ $gpu =~ ^[0-9]+$ && $model =~ ^[[:alnum:]][[:alnum:]_./:-]{0,100}$ ]] || exit 2
site= input= target=demo
case "$mode" in
  background|background-vision|vision|dexter|smoke|compare|proof)
    if [[ ${1:-} == site ]]; then
        target=site
        if [[ $mode == proof ]]; then
            [[ $# == 2 ]] || exit 2
        else
            [[ $# == 3 && $3 = /* && -f $3 && ! -L $3 ]] || exit 2
            input=$3
        fi
        site=$2
        [[ $site = /* && -d $site && ! -L $site && -f $site/index.html ]] || {
            echo "Indica una ruta absoluta a una distribución con index.html." >&2; exit 2; }
        special=$(find "$site" ! -type d ! -type f -print -quit)
        [[ -z $special ]] || { echo "Usa solo ficheros y carpetas en la distribución." >&2; exit 2; }
    elif [[ $mode == proof ]]; then
        exit 2
    elif [[ $# == 1 && $1 == combined && $mode != smoke && $mode != compare ]]; then
        input="$root/examples/lab-combined.json"
    elif [[ $mode == smoke || $mode == compare ]]; then
        [[ $# == 0 ]] || exit 2
        input="$root/examples/compare.json"
    else
        [[ $# == 1 && $1 == demo ]] || { echo "Indica demo o site DIST JOB.json" >&2; exit 2; }
        input="$root/examples/lab-demo.json"
    fi ;;
  prepare|planner|gpu|prepare-dexter) [[ $# == 0 ]] || exit 2 ;;
  *) echo "Usa bash lab.sh help." >&2; exit 2 ;;
esac
[[ $(id -u) != 0 ]] || { echo "Ejecuta Podman como tu usuario, sin sudo." >&2; exit 2; }
command -v podman >/dev/null || { echo "Falta Podman." >&2; exit 2; }
[[ $(podman info --format '{{.Host.Security.Rootless}}') == true ]] || {
    echo "Se necesita Podman rootless." >&2; exit 2; }
worker=localhost/ux-research-web:106
dex=localhost/ux-dexter:106
ollama=docker.io/ollama/ollama:latest
hfvol=uxweb106-hf
llmvol=uxweb106-ollama
pod= pre= out= client= llm= server=
close_lab() {
    local rc=$?
    trap - EXIT
    set +e
    if [[ -n $out ]]; then
        if [[ -n $client ]]; then
            podman logs "$client" > "$out/client.log" 2>&1
            podman cp "$client:/results/." "$out/" || { echo "Error al copiar las evidencias." >&2; rc=2; }
        fi
        if [[ $rc != 0 ]]; then
            [[ -z $llm ]] || podman logs "$llm" >"$out/planner.log" 2>&1
            [[ -z $server ]] || podman logs "$server" >"$out/dexter.log" 2>&1
        fi
        echo "Resultados en $out"
    fi
    if [[ -n $pod ]]; then
        podman pod rm -f "$pod" >/dev/null || { echo "Revisa el pod $pod" >&2; rc=2; }
    fi
    if [[ -n $pre ]]; then podman rm -f "$pre" >/dev/null || rc=2; fi
    if [[ -n $out ]]; then printf '%s\n' "$rc" > "$out/exit-code.txt"; fi
    exit "$rc"
}
trap close_lab EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
wait_ready() {
    local id=$1
    shift
    for ((attempt=0;attempt<120;attempt++)); do
        if podman exec "$id" "$@" >/dev/null 2>&1; then return 0; fi
        [[ $(podman inspect -f '{{.State.Running}}' "$id") == true ]] || break
        sleep 1
    done
    echo "Servicio sin respuesta. Consulta los registros." >&2
    return 2
}
case "$mode" in
  prepare)
    podman build -t "$worker" --ignorefile "$here/build.ignore" -f "$here/Worker.Containerfile" "$root"
    exit 0 ;;
  gpu)
    nvidia-smi -i "$gpu" --query-gpu=name,driver_version,memory.total,memory.free,utilization.gpu --format=csv
    podman run --rm --pull=never --network=none --device "nvidia.com/gpu=$gpu" "$worker" nvidia-smi -L
    exit 0 ;;
  planner)
    podman pull "$ollama"
    pre=$(podman run -d --timeout=3600 -e OLLAMA_HOST=127.0.0.1:11434 \
        -v "$llmvol:/root/.ollama" "$ollama" serve)
    wait_ready "$pre" ollama list
    podman exec "$pre" ollama pull "$model"
    exit 0 ;;
  prepare-dexter)
    podman build -t "$dex" --ignorefile "$here/build.ignore" -f "$here/Dexter.Containerfile" "$root"
    podman run --rm -v "$hfvol:/models" "$dex" /dex/server/.venv/bin/python -c \
        'from huggingface_hub import snapshot_download; print(snapshot_download("SteelmanLabs/Dexter-1-0.8B"))'
    exit 0 ;;
  background|background-vision)
    next=vision
    if [[ $mode == background ]]; then next=dexter; fi
    exec systemd-run --user --collect --same-dir --unit=ux-research-lab \
        --setenv=UX_WAIT_GPU=1 --setenv="DEXTER_GPU=$gpu" --setenv="UX_MODEL=$model" \
        --setenv="MIN_FREE_MIB=${MIN_FREE_MIB:-8192}" --setenv="MAX_GPU_PERCENT=${MAX_GPU_PERCENT:-25}" \
        --setenv="XDG_STATE_HOME=${XDG_STATE_HOME:-$HOME/.local/state}" \
        /usr/bin/bash "$here/lab.sh" "$next" "$@" ;;
esac
runs="${XDG_STATE_HOME:-$HOME/.local/state}/ux-research/runs"
if [[ -n ${UX_RUN_DIR:-} ]]; then
    [[ $UX_RUN_DIR = /* ]] || exit 2
    mkdir -m 700 -- "$UX_RUN_DIR"
    out=$UX_RUN_DIR
else
    mkdir -p "$runs"
    out=$(mktemp -d "$runs/$mode-XXXXXXXX")
fi
echo "Sesión $out"
if [[ ( $mode == dexter || $mode == compare ) && ${UX_WAIT_GPU:-0} == 1 ]]; then
    bash "$here/when-free.sh"
fi
pod=$(podman pod create --name uxweb-local-106 --network=none --share=net)
printf '%s\n' "$pod" > "$out/pod-id.txt"
base=(--pod "$pod" --pull=never --security-opt=no-new-privileges --http-proxy=false)
podman run --rm "${base[@]}" --timeout=20 --cap-drop=ALL "$worker" python -c '
import socket
if {name for _, name in socket.if_nameindex()} != {"lo"}:
    raise SystemExit("La red del pod no es exclusivamente local.")
with socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    sock.listen()
    socket.create_connection(sock.getsockname(), 2).close()
'
if [[ $mode == dexter || $mode == compare ]]; then
    nvidia-smi -i "$gpu" --query-gpu=name,memory.free,utilization.gpu --format=csv > "$out/gpu-before.csv"
    server=$(podman run -d "${base[@]}" --timeout=1200 --cpus=3 --memory=12g --device "nvidia.com/gpu=$gpu" \
        -e HF_HUB_OFFLINE=1 -v "$hfvol:/models" "$dex")
    wait_ready "$server" /dex/server/.venv/bin/python -c \
        'import socket; socket.create_connection(("127.0.0.1",8765),1).close()'
fi
if [[ $mode == vision || $mode == dexter ]]; then
    llm=$(podman run -d "${base[@]}" --timeout=1200 --cpus=4 --memory=10g \
        -e OLLAMA_HOST=127.0.0.1:11434 -e OLLAMA_NO_CLOUD=1 -e OLLAMA_NUM_PARALLEL=1 \
        -v "$llmvol:/root/.ollama" "$ollama" serve)
    wait_ready "$llm" ollama list
    podman exec "$llm" ollama show "$model" >/dev/null
    args=(python scripts/ux_lab.py "$mode" --steps "${UX_LAB_STEPS:-8}" --model "$model" "--$target" --job /input/job.json --out /results/run)
elif [[ $mode == proof ]]; then
    args=(python scripts/ux_proof.py)
else
    args=(python scripts/adapters.py compare --scenario /input/job.json --rounds 10 --out /results/run)
    if [[ $target == demo ]]; then args+=(--demo); else args+=(--url http://127.0.0.1:8080/); fi
    args+=(--providers playwright)
    if [[ $mode == compare ]]; then args+=(dexter); fi
fi
if [[ $target == site ]]; then
    http=$(podman create "${base[@]}" --timeout=1200 --cap-drop=ALL --cpus=1 --memory=512m "$worker" \
        python -m http.server 8080 --bind 127.0.0.1 --directory /site)
    podman cp "$site/." "$http:/site/"
    podman start "$http" >/dev/null
    wait_ready "$http" python -c \
        'from http.client import HTTPConnection; c=HTTPConnection("127.0.0.1",8080,timeout=2); c.request("HEAD","/"); assert c.getresponse().status==200'
fi
client=$(podman create "${base[@]}" --timeout=900 --cpus=2 --memory=3g --pids-limit=384 \
    --shm-size=512m --cap-drop=ALL --unsetenv=DISPLAY --unsetenv=WAYLAND_DISPLAY \
    --unsetenv=DBUS_SESSION_BUS_ADDRESS --unsetenv=XAUTHORITY "$worker" "${args[@]}")
if [[ $mode != proof ]]; then podman cp "$input" "$client:/input/job.json"; fi
podman start "$client" >/dev/null
status=$(podman wait "$client")
podman logs "$client"
[[ $status =~ ^[0-9]+$ ]] || exit 2
exit "$status"
