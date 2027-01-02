---
name: supervised-task-loop
description: "Coordina sesiones externas acotadas sobre Backlog.md: una tarea por sesión, handoff recuperable, presupuesto acumulado y aceptación con evidencia. Úsala para encadenar tareas, recuperar sesiones interrumpidas o medir entregas sin repetir trabajo."
---

# Bucle supervisado

El supervisor exterior configura, lanza, reconcilia y mide; cada sesión decide cómo resolver una tarea dentro del encargo autorizado. Un proceso nuevo inicia una conversación nueva. Backlog.md conserva tareas y decisiones; el handoff conserva continuidad y referencias. El runtime no sustituye al verificador técnico ni certifica una entrega por cambiar el tablero.

## Entrada y recorrido mínimo

1. Resolver workspace, Home Repo, tablero, perfil, runtime y límite de ejecución mediante la configuración observada. Si hay varias autoridades posibles, resolver esa ambigüedad antes de lanzar. El supervisor exterior controla la continuidad: comprobar Goals nativos y hooks efectivos de continuación; no activar un Goal que compita. Si hay conflicto o incertidumbre material, conservar checkpoint y resolver por capacidad real del host o intervención del usuario; nunca deshabilitar controles de seguridad. El estado operativo permanece fuera del checkout. [Preparación e instalación](references/runtime-setup.md).
2. Reconciliar intentos y operaciones existentes. Adoptar un informe válido o medir una sesión ya terminada; no repetir trabajo para obtener otro informe. Una sesión incompleta conserva candidato, evidencia, recursos y condición de reanudación. [Recuperación](references/04-failure-modes.md).
3. Preparar el [contrato de sesión](references/02-session-contract.md) y renderizar [el prompt](assets/agent-prompt.md). Transmitir tarea, autoridad, anclajes, límites y resultado esperado. Descubrir las skills instaladas; cargar solo las necesarias para la decisión actual. El implementador elige herramientas, estrategia y pruebas pertinentes.
4. Lanzar una sesión por tarea con deadlines absolutos y watchdog del host. Supervisar hechos materiales; no dedicar agentes a esperar ni importar transcripts al contexto. Medir finalización, continuidad y aceptación por separado.
5. Registrar resultado y siguiente acción. Liberar únicamente recursos propios cuya terminación y falta de necesidad se hayan confirmado. Preservar el trabajo parcial; detenerse al cumplir el objetivo, agotar presupuesto, encontrar un bloqueo real o recibir una petición de parada.

Reanuda desde la primera obligación pendiente tras comprobar cambios en el encargo, candidato y destino. Conserva pruebas compatibles. Un Goal que desaparece, un límite alcanzado o un turno que acaba no acreditan aceptación. Si se repite el mismo fallo sin información nueva, cambia la hipótesis o la comprobación antes de gastar otro intento.

## Presupuesto y garantías

Adoptar autorización, perfil y presupuesto vigentes del objetivo. Si `delivery-first-testing` está disponible, usar su plan proporcional y reutilizar evidencia válida. El reloj no se reinicia al cambiar de sesión. Antes de ejecutar un gate, verificar recursos y control de duración; cancelar solo operaciones propias cancelables y conservar reservas hasta terminal confirmado. Cortar comprobaciones opcionales no convierte garantías pendientes en satisfechas.

El runtime limita cada sesión a 60 minutos como máximo. Un segundo intento requiere recuperación explícita de la misma tarea; el relay conserva el presupuesto acumulado de 120 minutos. El soft deadline precede al hard y exige checkpoint recuperable. Las operaciones desprendidas requieren reconciliación: un timeout no demuestra su parada. Detalles de límites y adopción en [recuperación](references/04-failure-modes.md).

Para continuar automáticamente tras un cierre, el verificador autorizado aporta `AGENT_DELIVERY_OBSERVATION`, ligada a snapshots, tarea y sesión. Sin esa observación, la entrega es `NOT_RUN`; el worker no la fabrica. La validación estructural no autentica al revisor. [Contrato de aceptación](references/delivery-observation.md).

## Navegación según necesidad

| Situación observada | Recurso |
|---|---|
| Entender etapas o configurar ejecución | [Supervisor](references/01-supervisor.md), [instalación](references/runtime-setup.md) |
| Elegir herramientas, aislamiento o política de PR del host | [Guía opcional](references/host-guidance.md) |
| Explicar coste, contexto y cobertura de métricas | [Medición](references/03-measurement.md) |
| Otros harnesses comparten tareas o recursos | [Coordinación global](references/global-supervision.md) |
| Falta contexto técnico | `software-knowledge`, si está instalada, por anclajes de la tarea |
| Hace falta crítica independiente | `goldfish-review`, si está disponible y el riesgo o política lo exige |

Conservar claims, generaciones y autoridad de publicación. La existencia de una herramienta no autoriza a ejecutarla. Los medidores describen consumo observado; contexto desconocido es `null`, y elegir shell o `Read` no determina calidad. No cargar todas las referencias, revisar todos los documentos ni crear gates administrativos por rutina.
