# Observación por eventos: filtro antes del LLM

El supervisor usa únicamente las notificaciones o suscripciones nativas disponibles, o checkpoints naturales cuando el host sea síncrono. No hay daemon, hook global, sondeos periódicos ni ejecución de agentes mediante Python. Los hooks del host son una fuente opcional, no un canal de despertar garantizado.

En hosts instrumentados: el adaptador anfitrión normaliza hechos observados a un evento pequeño (identidad run/attempt/task/handle, seq contiguo por intento, kind, ref). No enviar argumentos, stdout, mensajes completos ni transcript. Solo la referencia recuperable. No inventar secuencias perdidas; reconciliar fuente si hay hueco. La proyección es rolling: conservar la última salida projection en estado privado fuera de Git y usarla como previous en la siguiente llamada. El helper no escribe. Serializar acceso desde el supervisor, no invocar múltiples reducers que sobrescriban la misma proyección.

```bash
python3 scripts/supervision.py < examples/supervision.json
```

Tipos: routine, operation-running, progress, new-hypothesis, error (fingerprint estable de error equivalente observado), active-without-progress (activeSeconds y operation healthy/waiting/none/unknown), question, scope-drift, context-pressure, budget-exhausted, result, terminal. Un hito es evidencia material, no un cambio de texto o latido. Un resultado o fin requiere reconciliar operaciones antes de liberar. No inferir contexto, presupuestos ni tiempo activo sin observación del host.

El reductor detecta dos errores equivalentes (reset con avance o hipótesis nueva); 20 minutos de trabajo activo observado sin avance y sin operación en curso producen stalled. Espera saludable/desconocida no es un bloqueo. El LLM recibe newAlerts solamente al aparecer una nueva señal; las pendientes se coalescen. Cada alerta guarda primera y última referencia/secuencia (lastRef/lastSeq); recuperar del origen el rango si hay varias preguntas o hechos distintos. Acknowledge por signal y lastSeq exacto únicamente después de decidir/registrar intervención; un evento posterior invalida el acuse antiguo. Al reconocer una alerta se recomienda atender la siguiente pendiente. Acknowledgement no suprime un problema futuro. El ciclo combina señal viva con el router existente. No cerrar tareas ni conceder permisos con esta salida.

Secuencia: observar evento → reducir → guardar projection → si wakeRecommended, recuperar evidencia pertinente y aplicar affordances/flow-recovery → decidir → reconocer alerta. Si hay pendientes al recuperar tras caída, atender signal aunque wakeRecommended sea falso. Las operaciones de host reales siguen siendo explícitas. El host decide cómo notificar un supervisor inactivo; si no puede, reportar capacidad result-only.

El filtro opera con hasta 64 eventos por lote y referencias de tamaño limitado, conserva solo cursor/último digest, último progreso, fingerprint/contador de fallo y un número acotado de alertas. Repetición exacta del último evento es idempotente; otros replays/huecos exigen reconciliación. No es un bus de eventos ni certifica la veracidad de inputs.

Señales adicionales pending, silence y resource-drift proceden de [liveness](telemetry.md) y reconciliación observada; no terminan reservas. Un heartbeat no demuestra avance material.

En un evento material, el host puede adjuntar la proyección opcional del
[medidor](telemetry.md#medidor-compacto-opcional). Consumir solo datos que cambien
una decisión: presupuesto observado agotado, contexto nativo bajo presión o
estado de una operación ya identificada. Mantener fuente, unidad y antigüedad;
no generar señales a partir de null ni convertir acumulados de uso en contexto
actual. El medidor no genera eventos, umbrales, relojes ni llamadas al modelo.
No añadirlo a cada evento rutinario ni guardar otro historial. Las alertas de
autoridad, alcance, evidencia o recursos conservan prioridad aunque las métricas
parezcan favorables.


## Objetivos globales: conectar la frontera al mismo reductor

Tras una señal material y la reconciliación de propiedad/operaciones, el
supervisor del objetivo pide snapshot al proveedor Backlog y schedule-work.
Cuando existe una nueva propuesta, pasar por stdin a supervision.py
flow-frontier-input v1: schemaVersion, kind, snapshotRevision (tip Git
observado), proposal (salida completa multi-agent-proposal-v1), proposalRef
y previousHandled (null, o goalDigest/frontierDigest/checkpointRef).
La propuesta debe llevar authorityRevision del mismo snapshot.
El reductor devuelve ROUTE_ACTIONS en el orden del proveedor, o
AWAIT_OBSERVED_CONDITIONS, WAIT_MATERIAL_CHANGE, RECONCILE_GOAL.
Solo referencias a acciones, nunca ejecuta, cambia la planificación ni
autoriza cierre. RECONCILE_GOAL pide evidencia final independiente,
no acredita aceptación. Las acciones de espera no son lanzamientos.
Si una acción es para otro escritor, respetar su propietario; no
multiplicar el journal local, usar supervisores/slots nativos con
aislamiento y claim global confirmado.

El checkpoint anterior significa **frontera reconciliada**, no última
propuesta vista. Registrar el digest después de reconciliar/adoptar
operaciones, despachos y resultados; tras caída, revisar handles y
claims antes de reconocer. Si un evento cambia recursos, contrato o
evidencia, volver a observar el proveedor. Sin cambios materiales,
esperar notificación nativa, no repetir el mismo razonamiento.
Ninguna comparación de digest sustituye reconciliar una alerta de
seguridad, liveness o cancelación; esos caminos conservan prioridad.

## Continuaciones rechazadas (Goals y hooks de parada)

Un rechazo de parada efectivamente observado por el host, que obliga a repetir una continuación sin nueva acción ejecutable, se normaliza como `continuation-blocked` con `fingerprint` estable derivado de objetivo/condición/bloqueo (no del texto, timestamp ni número de turno). La identidad y secuencia del intento ya vienen en el evento. No inferir el origen de un hook a partir de su aviso; no clasificar controles de seguridad como bucles de continuidad ni generar estos eventos por una espera ordinaria. Si solo existe evidencia al retorno, reconciliar allí; no inventar eventos anteriores.

Dos rechazos equivalentes sin progreso material generan `continuation-loop`; el contador se satura en dos y usa la proyección privada existente. Un bloqueo distinto reinicia su contador; progreso material lo elimina. Los avisos ya pendientes requieren reconocimiento explícito tras reconciliar, incluso si hubo progreso posterior. No resetear el presupuesto ni el checkpoint al recibir una continuación. Los replays exactos no suman. El router pide checkpoint, reconciliación de la autoridad y recursos, y cesión legítima o intervención autorizada; no ordena un nuevo lanzamiento, cancelación ni otro intento de steering. Replanificar con schedule-work solo después de reconciliar el estado y si queda presupuesto. Si no existe acción ejecutable, devolver PARTIAL/PENDING con condición de reanudación; el objetivo global sigue pendiente. En un host sin control de Goal, pedir intervención una sola vez cuando sea posible y preservar la evidencia; no prometer que el helper puede forzar la parada.
