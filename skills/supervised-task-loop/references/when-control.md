# ¿Cómo gestionar presupuesto y continuidad?

## Presupuesto y garantías

Adoptar autorización, perfil y presupuesto vigentes del objetivo. Si `delivery-first-testing` está disponible, usar su plan proporcional y reutilizar evidencia válida. El reloj no se reinicia al cambiar de sesión. Antes de ejecutar un gate, verificar recursos y control de duración; cancelar solo operaciones propias cancelables y conservar reservas hasta terminal confirmado. Cortar comprobaciones opcionales no convierte garantías pendientes en satisfechas.

El runtime limita cada sesión a 60 minutos como máximo. Un segundo intento requiere recuperación explícita de la misma tarea; el relay conserva el presupuesto acumulado de 120 minutos. El soft deadline precede al hard y exige checkpoint recuperable. Las operaciones desprendidas requieren reconciliación: un timeout no demuestra su parada. Detalles de límites y adopción en [recuperación](04-failure-modes.md).

Para continuar automáticamente tras un cierre, el verificador autorizado aporta `AGENT_DELIVERY_OBSERVATION`, ligada a snapshots, tarea y sesión. Sin esa observación, la entrega es `NOT_RUN`; el worker no la fabrica. La validación estructural no autentica al revisor. [Contrato de aceptación](delivery-observation.md).
