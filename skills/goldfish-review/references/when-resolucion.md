# ¿Qué recursos usar y cómo resolver desacuerdos?

Ejecuta los comandos desde la raíz de la skill salvo indicación distinta.

## Seleccionar recursos

| Pregunta o necesidad | Referencia |
|---|---|
| Elegir coste y número de revisores | [Perfiles](review-profiles.md): lite, focused o deep según riesgo |
| Verificar capacidades del anfitrión | [Capacidades](host-capabilities.md), [aislamiento](isolation.md) |
| Comprobar comprensión del contrato | [Comprensión](reviewers/comprehension.md) |
| Contrastar responsabilidades y seams | [Arquitectura](reviewers/architecture.md) |
| Verificar afirmaciones sobre implementación | [Código](reviewers/codebase.md) |
| Investigar un modo de fallo concreto | [Fallos](reviewers/failure.md) |
| Reconciliar hallazgos y discrepancias | [Resolución](resolution.md) |
| Evaluar delegación real | [Pilotos](pilots.md) |

Una pregunta puede bastar. Dar al verificador objetivo, criterios originales y candidato. Recoger su observación del destino antes de contrastarla con las conclusiones del autor. Si un cierre contradice un criterio abierto, citar ambos y conservar la discrepancia.

## Cierre

Recibir observaciones ancladas a fuentes y distinguir ejecución completa, fallo y NOT_RUN; informe ausente no equivale a cero hallazgos. El helper puro `scripts/review_contract.py` valida o agrega resultados, no lanza agentes ni verifica aislamiento. Un acuerdo entre modelos tampoco demuestra un defecto.

Contrastar cada candidato y decidir KEEP_AS_IS, CORREGIR, EXPERIMENTO, ACEPTAR_RIESGO o FALTA_EVIDENCIA. Detener al resolver preguntas materiales o agotar presupuesto, preservando pendientes. No exigir rondas sin una hipótesis nueva ni cambiar AC/DoD para aceptar una propuesta.

Persistir solo aprendizaje durable por el proveedor autorizado; si se usa Backlog, hacerlo por CLI/MCP y con referencias compactas en la tarea. No crear tickets por observación, modificar estados ni inventar IDs. Componer otras skills solo cuando estén disponibles; no importar sus archivos. Las comprobaciones puras y los ejemplos no certifican un host real ni sustituyen un oráculo técnico obligatorio.
