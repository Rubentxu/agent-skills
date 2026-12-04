# Árbol de decisión para adoptar PipelineK

## 1. Inferir el modo por el encargo

| Intención | Modo |
|---|---|
| Localizar workflows, firmas o capacidades | `discover` |
| Revisar código/política sin ejecutar | `review` |
| Elegir comprobaciones afectadas | `plan` |
| Leer resultados o métricas existentes | `evidence` / `metrics` |
| Instalar o fijar versión | `bootstrap` |
| Crear o ampliar automatización | `scaffold` / `automate` |
| Sustituir CI existente | `migrate` |
| Ejecutar comprobaciones | `run` |
| Continuar tras caída | `resume` |
| Investigar fallo | `diagnose` |
| Acreditar artefacto/consumidor o distribuir | `certify` / `publish` |

La falta de PipelineK es una observación, no una orden de instalar. En modos de lectura, usar fuentes/recibos existentes y declarar limitaciones. Para una adopción ejecutable autorizada, normalmente hace falta bootstrap si falta el runtime, autoría y run. Reutilizar la autorización del objetivo; no pedir confirmaciones de pasos ya cubiertos.

## 2. Detecta stack por evidencia

| Evidencia | Comandos candidatos | Regla |
|---|---|---|
| `gradlew` | `./gradlew ...` | wrapper antes que Gradle global |
| `mvnw` | `./mvnw ...` | wrapper antes que Maven global |
| `package-lock.json` | `npm ci`, scripts de `package.json` | no inventar `lint/test/build`: leer scripts |
| `pnpm-lock.yaml` | `pnpm install --frozen-lockfile`, scripts | usar sólo si pnpm está provisionado |
| `yarn.lock` | yarn del repo | detectar versión/config |
| `pyproject.toml` + `uv.lock` | `uv sync --frozen`, `uv run ...` | comprobar tools definidas |
| `poetry.lock` | `poetry install`, `poetry run ...` | comprobar scripts/tools |
| `Cargo.toml` | `cargo fmt/clippy/test/build` | respetar workspace/features |
| `go.mod` | `go vet/test/build` | respetar módulos/build tags |
| `Makefile` | targets reales de `make` | inspeccionar target antes de usar |
| `justfile` | recipes reales de `just` | `just --list` si disponible |

Si hay varios, trátalo como monorepo/poliglota y diseña stages por componente. No presupongas que `files:` o un gestor cambia el cwd de los procesos.

## 3. Elige forma de pipeline

```text
barato + secuencial     → stages lineales
checks independientes   → stage con parallel { branch(...) }
operación flaky real    → retry(count) { ... }
operación con presupuesto → timeout(time, unit) { ... }
subdirectorio          → dir(path) { ... }
env temporal           → withEnv(...) { ... }
secreto                → withCredentials(...) { ... }
salida entre stages    → stash / unstash
salida final           → archiveArtifacts
```

No uses `parallel` por estética: branches deben ser independientes. No uses retry para esconder defectos deterministas.

## 4. Fast lane / slow lane

Durante desarrollo seleccionar tests afectados y stages focales. Ejecutar integración completa o certificación cuando las garantías y política del proyecto lo requieran, dentro del presupuesto autorizado. No convertir la secuencia de carriles en una batería acumulativa por tarea; reutilizar resultados y preparación compatibles.

## 5. Cierre por modo

| Modo | Evidencia suficiente para el encargo |
|---|---|
| `discover`, `review`, `plan` | fuentes y comandos observados, alcance, hallazgos/propuesta y limitaciones; sin run ni instalación obligatorios |
| `evidence`, `metrics` | procedencia y vigencia de recibos disponibles; faltantes `NOT_RUN`/`NOT_MEASURED`, sin reejecutar para completar un informe |
| `bootstrap` | binario resuelto, versión solicitada y capacidades observadas; no acredita el CI del producto |
| `scaffold`, `migrate`, `automate` con implementación | comandos reales, DSL compilada, positivo real y negativo discriminante del nuevo wiring; entorno ausente deja candidato con ejecución pendiente, no entrega verificada |
| `run`, `resume` | identidad/artefacto, exit y terminal, cobertura real, primer fallo causal, skips y limpieza; resultado parcial no se convierte en global |
| `diagnose` | causa sustentada o hipótesis con siguiente comprobación; si incluye corrección, verificar la garantía afectada |
| `certify` | evidencia primaria vigente sobre artefacto/consumidor y controles/independencia exigidos; reutilizar solo si sigue siendo válida |
| `publish` | destinos autorizados, bytes/digests y comprobación desde el canal; archivo local no equivale a distribución |

En todos los modos conservar autoridad, aislamiento, identidad, secretos y estado durable. Una compilación no valida efectos. No ampliar scope para rellenar casillas: informar qué se pudo demostrar y qué sigue pendiente.
