# Task-driven workflow — delegar decisiones técnicas, coordinar resultados

Backlog.md es autoridad del objetivo, AC/DoD, dependencias, destino y decisiones. El supervisor es router y coordinador: no necesita reconstruir la arquitectura del producto. Selecciona un perfil sobre hechos observados, delega la preparación técnica y la comprobación de evidencias cuando aporten valor, y conserva la responsabilidad de autorización, claims, recursos y registro final. No hay otro scheduler, tracker ni servicio.

| Perfil | Ruta mínima orientativa |
| --- | --- |
| fast | Implementar/verificar en un mismo intento; adoptar evidencia y entregar |
| standard | Preparar si falta contexto; implementar; comprobar evidencia; integrar |
| critical | Resolver impacto y oráculos críticos; implementar; revisión independiente cuando obligatoria; integrar/certificar según objetivo |
| research | Pregunta falsable, fuentes, resultado y límites; no imponer cambios de código |
| release | Preflight de candidato y compatibilidad; certificar lo pendiente; promoción autorizada |
| recovery | Reconciliar claim, candidato, evidencia y operaciones; continuar solo pendientes |

Tipo de tarea, garantías, riesgo, destino, dependencias y capacidades reales determinan la ruta. Una etiqueta es una pista, no autorización. Incertidumbre crítica escala; nunca se reduce una garantía obligatoria por un perfil. No despachar una etapa cuyo resultado observado y vigente ya exista. Un worker puede cumplir varios roles compatibles; la independencia exigida no se fusiona.

## Preparación y aceptación delegadas

En el router existente aportar workflowProfile observado (fast, standard, critical, research, release, recovery), y explorationReadOnly solo si el host confirmó herramientas de lectura y aislamiento. Con tarea lista, recursos claros y fresh real, delegate-technical-preparation recomienda un encargo de lectura: tarea y digest, políticas, revisión inmutable, pregunta, fuentes y presupuesto. El preparador devuelve anclajes, impacto, propuestas de implementación, candidatos de verificación de delivery-first-testing y dudas materiales. No modifica código, AC/DoD, claims ni publica. El supervisor comprueba atribución, permisos y contratos, compone el envelope existente, no vuelve a investigar el producto. Si ya hay preflight válido, delegar directamente. Sin capacidad demostrada, mantener preparación normal o registrar limitación; no simular aislamiento.

Para la aceptación, delegate-technical-verification requiere fresh y reviewReadOnly confirmados. El verificador contrasta la evidencia primaria, revisión, AC/DoD y destino mediante proporcional-verification; si necesita ejecución con efectos, devuelve el oráculo pendiente para un ejecutor autorizado con reserva correspondiente. No obtiene autoridad de cierre ni publicación. La observación de aceptación existente se atribuye al verificador real; el supervisor valida identidad, vigencia, autoridad y resultado, no repite análisis ni tests. Goldfish sigue siendo crítica independiente cuando requerida, no aceptación automática. Sin informe suficiente no se ofrece cierre; el router solo recomienda.

## Progreso recuperable

El tablero contiene fase, espera, candidato y referencias a evidencias mediante campos nativos y eventos existentes; las etiquetas son índices. No copiar logs ni planes completos si ya están en el proveedor. El supervisor usa resultado compacto (taskId, revision, garantías pendientes, próxima acción, evidencia y operationRef). PENDING no libera efectos vivos. Adoptar por identidad y revalidar al recibir resultado. Continuar trabajo independiente autorizado sin bloquear por documentación ni por espera ajena. Mantener CAS, fencing y límites de autonomía. No introducir eventos nuevos incompatibles con instalaciones antiguas.

Consultar [navegación](workflow-navigation.md), [composición](skill-composition.md), [handoff](handoff-engineering.md) y [verificación](proportional-verification.md) solo según la acción disponible.
