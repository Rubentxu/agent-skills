---
name: supervised-task-loop
description: "Coordina sesiones externas acotadas sobre Backlog.md: una tarea por sesión, handoff recuperable, presupuesto acumulado y aceptación con evidencia. Úsala para encadenar tareas, recuperar sesiones interrumpidas o medir entregas sin repetir trabajo."
---

# Bucle supervisado

Un solo supervisor externo controla continuidad. Resuelve autoridad, presupuesto, Goals y hooks antes de lanzar. Evita competidores. Reconcilia operaciones y claims. Estado fuera del checkout. Una tarea por sesión, watchdog y checkpoint antes del límite de 60 minutos.

Segundo intento solo por recuperación explícita, máximo acumulado de 120. Un timeout mantiene reservas hasta terminal confirmado. Respeta parada. Para continuar tras cierre exige AGENT_DELIVERY_OBSERVATION del verificador autorizado ligada a snapshots, tarea y sesión. Sin ella NOT_RUN. El worker nunca la fabrica.

Consulta solo lo que falte.

- [¿Qué transmitir a la sesión?](references/02-session-contract.md)
- [¿Cómo recuperar un intento?](references/04-failure-modes.md)
- [¿Qué valida la entrega?](references/delivery-observation.md)
- [¿Cómo preparar y lanzar la sesión?](references/when-arranque.md)
- [¿Cómo gestionar presupuesto y continuidad?](references/when-control.md)
- [¿Qué recurso de supervisión consultar?](references/when-recursos.md)
