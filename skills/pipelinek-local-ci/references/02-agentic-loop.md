# Bucle agentic: PipelineK como autoridad CI local

## Lanes

| Momento | Qué ejecutar | Objetivo |
|---|---|---|
| edición | test/check afectado | feedback rápido |
| bloque funcional | consumidores + stage relevante | detectar integración local |
| integración | compilación y checks exigidos por el contrato de integración | gate del HEAD con alcance observado |
| release | pipeline + gates/release harness definidos por el proyecto | evidencia final |

No conviertas la full suite en respuesta refleja tras cada edición, ni cierres un bloque sólo con tests focales si la política exige integración.

## Preflight

```bash
git rev-parse HEAD
git status --short
command -v pipelinek
readlink -f "$(command -v pipelinek)"
pipelinek version
pipelinek doctor
```

Si hay mise/asdf conflictivos, detente y usa `04-version-resolution.md`.

## Estado durable fuera del repo

```bash
root="$(git rev-parse --show-toplevel)"
repo_id="$(python3 -c 'import hashlib,os,sys; print(hashlib.sha256(os.path.realpath(sys.argv[1]).encode()).hexdigest()[:16])' "$root")"
state="${XDG_STATE_HOME:-$HOME/.local/state}/pipelinek/${repo_id}"
mkdir -p "$state"
```

La identidad deriva del path canónico del worktree, no de su basename. Preferir los helpers instalados de métricas/reanudación si están disponibles; no compartir journal entre clones homónimos.

## Validate

```bash
pipelinek validate --compile-only "$root/pipeline.kts"
```

`validate --compile-only` acredita compilación, no comportamiento de Steps. `validate` sin esa opción evalúa el cuerpo: usarlo únicamente cuando esa evaluación confiable esté dentro del encargo. No repetir compilación/evaluación si ya hay evidencia vigente suficiente.

## Run observable

```bash
pipelinek run \
  --workspace "$root" \
  --db "$state/run.sqlite" \
  --control-root "$state/control" \
  "$root/pipeline.kts"
rc=$?
printf 'pipelinek_exit=%s\n' "$rc"
```

stdout/stderr quedan visibles; conservar exit y eventos/outcome mediante la autoridad nativa. No archivar por defecto el stream bruto, que puede contener datos sensibles; para métricas usar su proyección de campos permitidos. Si el proyecto autoriza `tee`, proteger el fichero y usar `pipefail`/`PIPESTATUS` para conservar el exit causal. Una espera de interfaz no termina el run: conservar su handle y no volver a lanzarlo al recuperar control.

## Oracle

Usa conjuntamente:

1. exit real;
2. `RunFinished.outcome`;
3. primer `StepFailed`/fallo causal;
4. eventos específicos de block/directive cuando la semántica dependa de ellos.

Si exit y outcome se contradicen: **FAIL/INVESTIGATE**, no elijas el favorable.

## Auto-fix loop

```text
failure
  ↓
classify
  ├─ code/test bug
  ├─ pipeline DSL bug
  ├─ dependency/toolchain
  ├─ environment/workspace
  ├─ credentials
  ├─ timeout/concurrency
  └─ PipelineK defect/unknown
  ↓
smallest causal fix
  ↓
affected check
  ↓
required PipelineK gate
```

Un rerun de infraestructura sólo es válido si hay evidencia de causa transitoria. No conviertas flaky en `retry` por defecto.

## Resume / rerun

- `--resume`: para un run durable interrumpido cuando el contrato de la instalación lo soporte.
- `--rerun`: nueva ejecución deliberada tras cambiar inputs/código.

No uses simultáneamente dos `--resume` contra el mismo run/state salvo que estés ejecutando una prueba explícita de concurrencia: ownership cross-process ha sido una frontera histórica sensible.

## Reporte de cierre

```text
HEAD:
PipelineK realpath/version:
pipeline:
workspace:
gate:
exit:
RunFinished:
first causal failure:
stages executed/skipped:
evidence path:
remaining blocker:
```
