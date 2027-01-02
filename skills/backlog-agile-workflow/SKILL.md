---
name: backlog-agile-workflow
description: "Gestiona tareas, decisiones y entregas con Backlog.md: captura, priorización, ejecución, cierre, coordinación entre agentes y recuperación de bloqueos. Usa la tarea y su aceptación para elegir el trabajo y evita seguimiento paralelo."
---

# Backlog Agile Workflow

Entregar incrementos útiles mediante la CLI/MCP oficial de Backlog.md. El tablero conserva tareas, decisiones, prioridades y evidencia; el agente elige cómo resolver el trabajo dentro del alcance autorizado. Esta skill aporta navegación y contratos, no otro gestor ni scheduler persistente.

Para diseñar tareas técnicas antes de escribir, usa technical-task-design si está disponible. Si el destino es otro gestor, conserva el diseño y emplea sus capacidades autorizadas. Las instrucciones específicas de Backlog.md que siguen solo aplican cuando ese es el proveedor.

## Contrato común

- Usar el Backlog del Home Repo observado como autoridad del ecosistema; distinguir su raíz del checkout de producto. No crear otro tablero, copiar conocimiento privado al producto ni modificar Markdown/frontmatter gestionado directamente. Si falta ubicación, consultar [descubrimiento](references/lenses/discovery.md) y [configuración](references/configuration.md).
- Respetar autorización vigente, alcance y políticas del proyecto. Antes de una operación con efectos, comprobar su configuración relevante: autoCommit, remoteOperations, bypassGitHooks y onStatusChange. Lecturas, etiquetas, digests y recomendaciones no conceden permisos. No instalar, inicializar, cambiar configuración ni borrar tareas automáticamente.
- Para escritores concurrentes, exigir claim confirmado sobre autoridad común, ámbitos compatibles y generación/fencing. isReady no significa libre. Un timeout no confirma parada ni libera recursos en cuarentena. Aplicar [coordinación](references/lenses/multi-agent-coordination.md) y [publicación](references/harness-interop.md) antes de afectar recursos compartidos.
- Al preparar un evolutivo o ZIP activa `evolution-review` si está disponible. Fija por AC intención, referencia versionada, efecto observable, contraejemplo y contrato que cambia. Tras importar, contrasta propuesta y tablero efectivo antes de delegar (`--compare-scope` opcional). Resuelve discrepancias de alcance en origen. Para revisión formal ejecuta el comprobador de esa skill o verifica cobertura, controles y huellas equivalentes.
- Antes de Done, también mediante un cierre externo, contrasta la matriz y los AC/DoD originales con evidencia primaria vigente del destino. Si ya hay `delivery-assessment`, úsalo como `deliveryAssessment` en la transición de [board_crud.py](scripts/board_crud.py) o comprueba manualmente tarea, contrato, destino y veredicto. Los recibos de integración no prueban uso. Un criterio obligatorio abierto, NOT_RUN o contradicho conserva candidato y pendientes sin cerrar. Si ya se cerró, recomienda reabrir con historial. Solo actúa con autoridad.
- Registrar cambios materiales y referencias en la tarea. WIP es orientación, nunca autorización; evitar gates administrativos, documentos de seguimiento paralelos y tareas por cada observación. Documentación técnica útil sí es producto. Archivar es distinto de cerrar; nunca archivar ni borrar por rutina.

Al definir una tarea, escribe el AC como situación, acción del consumidor y efecto observable. Incluye la restricción que podría romperse. Sitúa en DoD la forma de comprobarlo y el destino exigido cuando corresponda. Separa límites de ejecución del éxito. Si cambia un requisito, conserva los demás y revisa solo las evidencias afectadas. Reutiliza los campos existentes.

## Elegir el siguiente paso

Leer la tarea y referencias suficientes para conocer resultado, dependencias reales y aceptación. Reutilizar descubrimiento y autorización vigentes; confirmar la CLI/configuración cuando sean desconocidas o cambien. La ayuda instalada y `backlog instructions overview` prevalecen; consultar después solo las instrucciones de la operación. Ver [comandos](references/cli-reference.md) si hace falta; el paquete ocasional es `backlog.md`, no `backlog`.

Los objetivos amplios, incluido vaciar el backlog, excluyen `delivery:optional-optimization` salvo selección explícita del usuario.

Si la operación y sus precondiciones están claras, ejecutarla directamente mediante el proveedor autorizado. Para incertidumbre de navegación, `python3 scripts/affordances.py SESSION.json` selecciona referencias desde [el catálogo](references/lens-registry.json); no ejecuta ni certifica nada. Abrir normalmente una o dos lentes, ampliar solo para resolver una duda material. El contrato de entrada está en [navegación](references/navigation.md).

| Necesidad observada | Recurso a consultar |
|---|---|
| Capturar, crear o refinar | [Captura](references/lenses/capture.md), [creación](references/lenses/board-create.md), [refinamiento](references/lenses/refinement.md) |
| Priorizar y ejecutar un incremento | [Triage](references/lenses/triage.md), [ejecución](references/lenses/execution.md) |
| Verificar, cerrar, reabrir o archivar | [Verificación](references/lenses/verification.md), [transiciones](references/lenses/board-transitions.md), [archivo](references/lenses/board-archive-restore.md) |
| Delegar, completar un hito o adoptar trabajo | [Readiness](references/lenses/technical-readiness.md), [coordinación](references/lenses/multi-agent-coordination.md), [handoff](references/lenses/authority-handoff.md) |
| Repetición sin avance o bloqueo | [Recuperación](references/lenses/flow-recovery.md), [cesión](references/lenses/yield-negotiation.md) |
| Resolver autoridad o conocimiento | [Procedencia](references/lenses/decision-provenance.md), [contrato semántico](references/knowledge-contract.md) |
| Cambiar contratos de código o ownership | [Documentación](references/lenses/code-documentation.md), [Groma opcional](references/groma-integration.md) |
| Migrar planificación heredada solicitada | [Importación](references/lenses/specification-intake.md), [reconciliación](references/lenses/spec-reconciliation.md) |
| Revisar flujo u optimizar gates por elección | [Mantenimiento](references/lenses/review-maintenance.md), [optimización elegible](references/lenses/optional-gate-optimization.md) |

Delegar a skills disponibles cuando resuelvan una necesidad: delivery-first-testing selecciona garantías y presupuesto; software-knowledge recupera contexto; delegated-task-loop coordina workers; goldfish-review contrasta incertidumbres que requieran independencia. El supervisor coordina, el implementador decide su estrategia. Descubrir software-implementation como guía opcional del agente que modifica código; no crea otra fase de aceptación. Preparación y comprobación pueden compartir worker si no se exige independencia. Cognicode y guard-engineering son candidatos de contexto/asesoría solo ante necesidad material; Guard nunca decide readiness ni cierre, y sus hallazgos no generan tareas automáticamente. No importar archivos de otra skill ni invocarlas por cuota.

Tras intentos repetidos sin información nueva, cambiar de hipótesis o reducir el incremento según recuperación; una espera saludable no es estancamiento. El Goal de proyecto no obliga a mantener abierta una sesión: ante frontera sin trabajo ejecutable, presupuesto agotado o bloqueo externo, preservar tarea, recursos y condición de reanudación, y ceder control sin declarar Done. El supervisor elegido gobierna la continuidad; no añadir otro Goal/hook que compita. Cerrar cuando la aceptación esté demostrada, con resumen breve y límites. Si falta evidencia, registrar la siguiente acción concreta y continuar trabajo independiente autorizado. La falta de tracking no bloquea por sí sola el trabajo técnico.
