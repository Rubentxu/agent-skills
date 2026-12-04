# pipelinek-local-ci

Skill agent-first para **instalar, crear, migrar, revisar y operar PipelineK como CI/CD local**.

La entrada breve selecciona referencias según el encargo. El agente convierte la política real del repositorio en `pipeline.kts`, descubre la DSL soportada y usa eventos/outcomes como evidencia. Los modos de lectura cierran con observaciones y límites: no exigen instalar runtime ni ejecutar una pipeline.

## Instalar la skill

```bash
npx skills add Rubentxu/agent-skill --skill pipelinek-local-ci --agent opencode
```

## Modos

- `bootstrap`: instala/fija PipelineK con mise o asdf y verifica identidad.
- `scaffold`: crea una pipeline real por stack.
- `review`: audita una pipeline existente.
- `run`: usa PipelineK como gate local durante desarrollo.
- `migrate`: mueve política CI desde Jenkins/Actions/GitLab.
- `diagnose`: resuelve DSL, toolchains, shims, eventos y fallos.
- `discover` / `plan`: encuentra workflows y propone comprobaciones según impacto observado.
- `evidence` / `metrics`: interpreta recibos y métricas existentes, sin relanzar para completar informes.
- `resume`: continúa una operación durable mediante su identidad original.
- `automate`: convierte un procedimiento recurrente en workflow real.
- `certify`: verifica garantías sobre artefacto/consumidor con evidencia vigente e independencia cuando se exija.
- `publish`: automatiza desde la CI local **producto confirmado → staging → upload por canal → verificación remota**, delegando descubrimiento/selección de registros en `distribution-first-release`. Leer [`09-artifact-publishing.md`](references/09-artifact-publishing.md).

## Instalación de PipelineK

La skill incluye recetas para mise y asdf en `references/04-version-resolution.md`. Usarlas cuando el encargo cubra instalación, no como prerrequisito de toda revisión. Las recetas terminan comprobando identidad; instalar no acredita un run del producto. Crear o migrar una pipeline ejecutable conserva su positivo real y negativo discriminante; sin entorno, la validación queda pendiente.

El presupuesto pertenece al objetivo, el timeout al comando y la espera a la interacción. Los adaptadores nativos conservan reloj, handles y reservas; una espera agotada no autoriza duplicar un run. Las observaciones de recursos del watcher son las aportadas por el host, no monitorización remota continua. Para actualizar presión usar telemetría existente y declarar su frescura.

## Ejemplos incluidos

- `minimal.pipeline.kts` — sólo `echo`, sin comandos ficticios.
- `gradle-ci.pipeline.kts` — Gradle wrapper + timeout + artifact.
- `maven-ci.pipeline.kts` — Maven wrapper + verify + artifact.
- `node-ci.pipeline.kts` — npm + ramas lint/test paralelas.
- `rust-ci.pipeline.kts` — fmt/clippy/test.
- `python-uv-ci.pipeline.kts` — uv + ruff/pytest.
- `go-ci.pipeline.kts` — vet/test/build.
- `jenkins-familiar.pipeline.kts` — composición de `withEnv`, `timeout`, `retry`, `parallel`, `stash/unstash` y `archiveArtifacts`.

Los templates son **starters condicionados**: sólo se adoptan si el repositorio contiene la herramienta/script correspondiente y la instalación de PipelineK valida la DSL.

## Principio

```text
coding agent
   ↓
affected verification
   ↓
PipelineK local CI
   ↓ typed events / durable outcome
fix ↺                close
```

El objetivo es que PipelineK sea el equivalente local agent-first de una pipeline Jenkins: familiar en DSL, pero con contratos tipados, replay durable y hechos observables para automatización.
