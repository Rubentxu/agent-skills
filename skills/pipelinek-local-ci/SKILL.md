---
name: pipelinek-local-ci
description: "Diseña, revisa y opera CI/CD local con PipelineK: bootstrap, scaffold, migrate, discover, review, plan, run, resume, diagnose, evidence, certify, publish y metrics. Descubre DSL real, reutiliza runs y produce evidencia sin CI remoto obligatorio."
metadata:
  version: "2.3.0"
---

# PipelineK local CI

Usar PipelineK como autoridad local ejecutable del proyecto. Inferir el modo por el encargo y abrir solo su referencia. Elegir herramientas y estrategia con las capacidades observadas; no convertir una consulta en instalación, ejecución o certificación.

## Contratos esenciales

- Identificar `command → realpath → pipelinek version` antes de acreditar un run. Runtime distinto del solicitado significa `IDENTITY_MISMATCH`. Reutilizar wrappers, pipelines y comandos reales del repo; no inventar DSL, targets ni placeholders.
- Descubrir firmas disponibles. `validate --compile-only` compila; `validate` sin esa opción evalúa el cuerpo. Ejecutar código solo dentro del alcance confiable y autorizado. Compilar no demuestra comportamiento.
- Mantener fallos visibles y contrastar exit, eventos y `RunFinished.outcome`. No ocultar errores con `|| true`, `/dev/null` o pipes sin `pipefail`; un resultado filtrado es `SUBSET`, nunca PASS global.
- Conservar journal/control-root fuera del repo salvo política explícita, con identidad de repo/worktree. Adoptar el run existente y consultar recuperación antes de relanzar: un efecto externo incierto requiere reconciliación.
- Proteger credenciales: bindings soportados, sin secretos en argv/logs y `PIPELINE_CREDENTIALS_MASKING=required` en CI/certificación durable. Cancelar solo operaciones propias bajo control comprobado; conservar reservas hasta terminal y limpieza confirmados.
- Reutilizar autorización vigente para el objetivo. Publicar o cambiar política requiere alcance suficiente; un recibo no concede permisos. Mantener el CI local sin GitHub Actions ni servicios remotos obligatorios. `archiveArtifacts` no acredita publicación externa.

## Rutas por intención

| Modo | Referencias |
|---|---|
| `discover`, `automate` | [firmas](references/10-dsl-discovery.md), [layout](references/11-project-automation-layout.md) |
| `bootstrap` | [resolución e instalación](references/04-version-resolution.md) |
| `scaffold`, `migrate` | [autoría](references/01-pipeline-authoring.md), [DSL familiar](references/06-jenkins-familiar-dsl.md), [migración](references/03-migration-hosted-ci.md) cuando corresponda |
| `review` | [revisión](references/08-review-checklist.md) |
| `plan` | [verificación progresiva](references/12-progressive-verification.md) |
| `run` | [bucle de ejecución](references/02-agentic-loop.md), [verificación progresiva](references/12-progressive-verification.md) |
| `resume` | [recuperación](references/15-crash-resume.md) |
| `diagnose` | [diagnóstico](references/05-events-and-troubleshooting.md), [resolución](references/04-version-resolution.md) si afecta al runtime |
| `evidence`, `certify` | [contrato de evidencia](references/13-evidence-contract.md) |
| `publish` | [distribución](references/09-artifact-publishing.md) |
| `metrics` | [métricas existentes](references/14-local-metrics.md) |

Consultar [decisiones y cierre por modo](references/00-decision-tree.md) para un caso ambiguo y [seguridad](references/07-security.md) al manejar credenciales o aislamiento. Los ejemplos son starters condicionados a herramientas y comandos realmente presentes.

## Presupuesto y continuidad

Si `delivery-first-testing` está disponible, consumir su plan, garantías y presupuesto; no repetir la planificación. El perfil limita esfuerzo, no obliga a añadir agentes o suites. Adaptar el detalle de las instrucciones al modelo según evidencia sin rebajar aceptación.

Distinguir presupuesto del objetivo, timeout del comando y espera de interfaz. Conservar el reloj original y reserva de entrega al delegar o reanudar; una espera agotada no cancela ni autoriza duplicar trabajo. Preferir eventos/handles nativos y usar [control presupuestado](references/16-native-budget.md) solo con run propio, cancelable y exclusivo. Sus observaciones pueden estar desactualizadas; informar su alcance y nunca confundir estimación con progreso medido.

## Finalizar según el encargo

`discover`, `review`, `plan`, `evidence` y `metrics` cierran con observaciones y límites; no exigen un run ni bootstrap. Para `run`/`resume`, acreditar únicamente el resultado observado. Crear/migrar una pipeline ejecutable exige compilación, positivo real y negativo discriminante; sin entorno, entregar candidato con validación pendiente. `certify` exige evidencia vigente del artefacto/consumidor; `publish`, comprobación del canal autorizado.

Reportar identidad, alcance, evidencia primaria, outcome y faltantes aplicables. Backlog recibe IDs y referencias cuando esté disponible; nunca marcar Done solo por un verde. Conservar la autoridad del runner y sus recibos, sin otro ledger ni scheduler.
