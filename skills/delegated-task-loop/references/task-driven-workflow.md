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


## Objetivos amplios y Flow Resolver

Con goalMode observado, el router ofrece plan-goal (schedule-work del proveedor
Backlog) en vez de seleccionar solo una tarea lista. En PENDING, mantiene
WAIT_PENDING y las reservas y ofrece replan-independent cuando hay presupuesto;
solo otros workers con ámbitos compatibles y claims confirmados pueden avanzar.
Tras resultado, reconciliar primero y refrescar autoridad antes de replanificar.
No relanzar operaciones por cambiar de agente. Usar frontierChanged únicamente
para evitar repetir análisis sin novedad, no para saltarse checks.

Flow Resolver es un rol fresco de exploración de solo lectura, no una skill,
servicio ni autoridad adicional. Solo se ofrece con blockerRef observado,
presupuesto, fresh y explorationReadOnly confirmados. Brief mínimo: objetivo,
taskId y digest, generación, bloqueo observado, intentos anteriores,
referencias permitidas, pregunta falsable, presupuesto y resultado esperado.
Devuelve causa y evidencia, alternativa mínima, tareas afectadas y condición de
reanudación; si no hay prueba, UNKNOWN. No escribe, cambia AC, dependencias,
claims ni publica. El supervisor utiliza el contrato read-only existente
y solicita ejecución autorizada separada si hace falta. No invocar por
costumbre ante una espera conocida; sin capacidad real, NOT_RUN o diagnóstico
acotado autorizado.


Validar un brief con `delegation_contract.py resolver-request REQUEST`:
flow-resolver-request v1 contiene project/runId/attemptId/taskId, objective,
goalTaskIds, generation, taskDigest (sha256:...), frontierDigest (hex),
snapshotRef, blockerRef, hypothesis, sourceRefs, attemptRefs,
priorHypothesisDigests y budgetMs. El resultado CANDIDATE_ONLY permite
referenciar el brief validado como resolverRequestRef en el router;
ALREADY_INVESTIGATED pide adoptar el diagnóstico anterior, no otra llamada.
El digest liga hipótesis y frontera material; el historial de digests
procede del checkpoint existente, no de otro tracker.

`delegation_contract.py resolver-result REQUEST RESULT CURRENT` valida
flow-resolver-result v1 con identidad, requestDigest, verdict
(CONFIRMED/REFUTED/UNKNOWN), cause, evidenceRefs, alternative
(action/rationale/requiresAuthority), affectedTasks y resumeWhen.
CURRENT contiene taskDigest/generation/frontierDigest recién observados.
STALE o repetido no produce recomendación; ningún resultado autoriza
escrituras. Un veredicto no acredita fuentes por sí solo: contrastar
evidencia primaria. Enviar al planificador solo el resultado material y
su referencia; no exigir esta ruta para bloqueos sencillos.


Con objetivo amplio y ciclo observado, el router en learn ofrece
audit-flow-cycle solo si retrospective-cycle-audit está disponible y
cycleObservationRef apunta al paquete de observaciones existente. El
análisis es opcional, fuera del camino crítico de entrega y no crea otra
autoridad. No inferir métricas sin resultados del host.


La salida de schedule-work se consume por supervision.py en modo
flow-frontier-input (ver [supervisión por eventos](event-supervision.md)).
El supervisor conserva solo referencia al último checkpoint reconciliado y
digests, no inventa otro scheduler ni copia los AC. Cada acción mantiene
el router especializado y CAS existentes. Para capacidad read-only usar
capabilities.explorationReadOnly de host_probe, no inferirla de fresh.
