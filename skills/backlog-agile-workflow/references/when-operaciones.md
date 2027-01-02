# ¿Qué operación corresponde al estado del tablero?

Ejecuta los comandos desde la raíz de la skill salvo indicación distinta.

## Elegir el siguiente paso

Leer la tarea y referencias suficientes para conocer resultado, dependencias reales y aceptación. Reutilizar descubrimiento y autorización vigentes; confirmar la CLI/configuración cuando sean desconocidas o cambien. La ayuda instalada y `backlog instructions overview` prevalecen; consultar después solo las instrucciones de la operación. Ver [comandos](cli-reference.md) si hace falta; el paquete ocasional es `backlog.md`, no `backlog`.

Los objetivos amplios, incluido vaciar el backlog, excluyen `delivery:optional-optimization` salvo selección explícita del usuario.

Si la operación y sus precondiciones están claras, ejecutarla directamente mediante el proveedor autorizado. Para incertidumbre de navegación, `python3 scripts/affordances.py SESSION.json` selecciona referencias desde [el catálogo](lens-registry.json); no ejecuta ni certifica nada. Abrir normalmente una o dos lentes, ampliar solo para resolver una duda material. El contrato de entrada está en [navegación](navigation.md).

| Necesidad observada | Recurso a consultar |
|---|---|
| Capturar, crear o refinar | [Captura](lenses/capture.md), [creación](lenses/board-create.md), [refinamiento](lenses/refinement.md) |
| Priorizar y ejecutar un incremento | [Triage](lenses/triage.md), [ejecución](lenses/execution.md) |
| Verificar, cerrar, reabrir o archivar | [Verificación](lenses/verification.md), [transiciones](lenses/board-transitions.md), [archivo](lenses/board-archive-restore.md) |
| Delegar, completar un hito o adoptar trabajo | [Readiness](lenses/technical-readiness.md), [coordinación](lenses/multi-agent-coordination.md), [handoff](lenses/authority-handoff.md) |
| Repetición sin avance o bloqueo | [Recuperación](lenses/flow-recovery.md), [cesión](lenses/yield-negotiation.md) |
| Resolver autoridad o conocimiento | [Procedencia](lenses/decision-provenance.md), [contrato semántico](knowledge-contract.md) |
| Cambiar contratos de código o ownership | [Documentación](lenses/code-documentation.md), [Groma opcional](groma-integration.md) |
| Migrar planificación heredada solicitada | [Importación](lenses/specification-intake.md), [reconciliación](lenses/spec-reconciliation.md) |
| Revisar flujo u optimizar gates por elección | [Mantenimiento](lenses/review-maintenance.md), [optimización elegible](lenses/optional-gate-optimization.md) |

Delegar a skills disponibles cuando resuelvan una necesidad: delivery-first-testing selecciona garantías y presupuesto; software-knowledge recupera contexto; delegated-task-loop coordina workers; goldfish-review contrasta incertidumbres que requieran independencia. El supervisor coordina, el implementador decide su estrategia. Descubrir software-implementation como guía opcional del agente que modifica código; no crea otra fase de aceptación. Preparación y comprobación pueden compartir worker si no se exige independencia. Cognicode y guard-engineering son candidatos de contexto/asesoría solo ante necesidad material; Guard nunca decide readiness ni cierre, y sus hallazgos no generan tareas automáticamente. No importar archivos de otra skill ni invocarlas por cuota.

Tras intentos repetidos sin información nueva, cambiar de hipótesis o reducir el incremento según recuperación; una espera saludable no es estancamiento. El Goal de proyecto no obliga a mantener abierta una sesión: ante frontera sin trabajo ejecutable, presupuesto agotado o bloqueo externo, preservar tarea, recursos y condición de reanudación, y ceder control sin declarar Done. El supervisor elegido gobierna la continuidad; no añadir otro Goal/hook que compita. Cerrar cuando la aceptación esté demostrada, con resumen breve y límites. Si falta evidencia, registrar la siguiente acción concreta y continuar trabajo independiente autorizado. La falta de tracking no bloquea por sí sola el trabajo técnico.
