# Tutorial reproducible: diferencia localizada con el original fijado

Objetivo: un worker fresco, con el original fijado y el repositorio del producto, reproduce `PASS` base, la autoprueba de estados, un `FAIL` localizado al mutar una salida significativa y un fallo inducido con rust-anything. No modifica el producto: toda salida va a un directorio temporal.

## Preparación

Requisitos observados: Python 3.11+ (`tomllib`), Bash, el checkout del producto `hodei-boards` con `compat/`, el ejecutable del oráculo fijado por `compat/oracle.lock` y, para el paso 4, el binario `rust-anything` de la revisión fijada en `compat/locks/rust-anything.lock`.

```bash
export WORKSPACE=/ruta/al/workspace
export BOARDS="$WORKSPACE/hodei-boards"
export ORACLE_BIN="$WORKSPACE/lab/oracle-bin/backlog-oracle-236629be"
export RA_BIN="${RA_BIN:-rust-anything}"   # binario fijado o ruta al build de la revisión fijada
export OUT="$(mktemp -d)"
sha256sum "$ORACLE_BIN"                    # debe coincidir con compat/oracle.lock
```

## 1. Baseline original-contra-original

```bash
cd "$BOARDS"
python3 compat/runner/run_compat.py oracle-selfcheck --output "$OUT/baseline"
```

Esperado: código 0 y `"outcome": "PASS"` en `$OUT/baseline/create-view-edit/receipt.json`.

## 2. Autoprueba de estados

```bash
python3 compat/runner/run_compat.py self-test --output "$OUT/selftest"
```

Esperado: código 0 y `"all_pass": true`; cubre `PASS`, `FAIL` (mutantes de ID, orden, campo de fichero, stderr y salida), `STALE`, `BLOCKED` y `NOT_RUN`.

## 3. Mutante de una salida significativa con el runner

El mutante envuelve al oráculo fijado y cambia solo el estado mostrado (`Status: ○ To Do` → `Status: ● Done`):

```bash
cat > "$OUT/mutant_status.sh" <<'EOF'
#!/usr/bin/env bash
set -u
oracle="${ORACLE_BIN:?ORACLE_BIN must point to the pinned oracle executable}"
tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT
"$oracle" "$@" >"$tmp"
status=$?
sed 's/Status: ○ To Do/Status: ● Done/' "$tmp"
exit "$status"
EOF
chmod +x "$OUT/mutant_status.sh"

ORACLE_BIN="$ORACLE_BIN" python3 compat/runner/run_compat.py oracle-selfcheck \
  --candidate-bin "$OUT/mutant_status.sh" --output "$OUT/mutant"
```

Esperado: código 1 y recibo con `"outcome": "FAIL"` y dos diferencias localizadas:

- `step[0:create].stdout:L6` — `Status: ○ To Do` frente a `Status: ● Done`
- `step[1:view].stdout:L6` — la misma diferencia al leer la tarea

Un cambio significativo no puede pasar como `PASS`; la comparación nombra paso, canal y línea.

## 4. Fallo inducido con rust-anything fijada (app replay)

El piloto `lab/ra-pilot` contiene el corpus grabado con `app record` real (`compat/pilot/pilot-receipt.json`, procedencia `SOURCE_INSPECTED`). Se relanza un replay contra el mutante fijado del producto, que altera `TASK-1` por `TASK-9` en stdout:

```bash
"$RA_BIN" app replay "$WORKSPACE/lab/ra-pilot" \
  --build "bash $BOARDS/compat/pilot/mutants/mutant_id.sh $ORACLE_BIN" \
  --case task-create --json
```

Esperado: código 1, `passed: 0`, `total: 1`, y un problema `stdout` localizado en `line: 3`, `column: 11` con contexto esperado `Task TASK-1 - Pilot task` y actual `Task TASK-9 - Pilot task`. Sin `--build` el replay sería original-contra-original y no acreditaría nada contra un candidato.

Los recibos reales de esta ejecución están en [evidence/tutorial-receipt.json](evidence/tutorial-receipt.json). Las rutas del host se normalizan a variables para no publicar rutas personales; los digests identifican los artefactos exactos.

## 5. Descubrimiento en el host previsto y límites

- Instalación local de la skill entregada (sin push ni publicación):

```bash
npx skills add <clon-local-de-agent-skills> --skill behavioral-porting \
  --global --agent minimax-code --copy --yes --no-telemetry
```

Tras publicar la rama, la forma equivalente es `npx skills add Rubentxu/agent-skills --skill behavioral-porting`. El catálogo global es `~/.agents/skills/<nombre>/SKILL.md` y el gestor mantiene `~/.agents/.skill-lock.json`. Verificar `test -f ~/.agents/skills/behavioral-porting/SKILL.md`, el frontmatter `name: behavioral-porting` y `description` no vacía, y `npx skills list`.

Declarar solo lo observado: la sesión agente en curso no recarga su catálogo de skills; el descubrimiento se acredita por el fichero instalado y el listado del gestor, no por una invocación nueva en la misma sesión. El runner del producto no lee esta skill, por lo que el producto se ejecuta sin ella instalada. La observación concreta del host está en [evidence/host-discovery.json](evidence/host-discovery.json).
