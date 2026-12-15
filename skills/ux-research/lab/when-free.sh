#!/usr/bin/env bash
# Optional admission check. Does not change clocks, priority or the driver.
set -euo pipefail
cd -- "$(dirname -- "$0")"
gpu=${DEXTER_GPU:-0}
min_free=${MIN_FREE_MIB:-8192}
max_load=${MAX_GPU_PERCENT:-25}
for n in "$gpu" "$min_free" "$max_load"; do [[ $n =~ ^[0-9]+$ ]] || exit 2; done
good=0
echo "Esperando tres lecturas con al menos $min_free MiB libres y un uso de hasta el $max_load %."
for ((attempt=0;attempt<120;attempt++)); do
    sample=$(nvidia-smi -i "$gpu" --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits)
    if [[ $sample =~ ^[[:space:]]*([0-9]+),[[:space:]]*([0-9]+)[[:space:]]*$ ]]; then
        free=${BASH_REMATCH[1]}
        load=${BASH_REMATCH[2]}
    else
        echo "No se pudo interpretar la lectura de la GPU." >&2
        exit 2
    fi
    if ((free >= min_free && load <= max_load)); then
        good=$((good+1))
        if ((good >= 3)); then exit 0; fi
    else
        good=0
    fi
    sleep 5
done
echo "Se omite esta sesión por carga o memoria de la GPU." >&2
exit 75
