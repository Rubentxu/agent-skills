# ¿Qué queda por demostrar tras la entrega?

## Verificar una entrega

1. **Delegar.** Conserva la obligación original del consumidor en el [handoff](handoff-engineering.md), con AC/DoD, canal, destino, autoridad, revisión, restricciones y presupuesto. Separa mejoras opcionales. Valida contrato y recursos antes del primer efecto.
2. **Contrastar.** Compara cada paso obligatorio con evidencia vigente de su canal y revisión. Un PASS web deja pendiente el paso nativo. READY_FOR_REVIEW abre revisión. Un resultado parcial, desconocido o NOT_RUN mantiene abierta la obligación afectada. [Recorrido](contracts.md#recorrido-y-destino).
3. **Comprobar.** Elige la menor [prueba](proportional-verification.md) capaz de refutar la entrega integrada. Reutiliza evidencia válida. Si corresponde revisión independiente, preserva identidad, contexto fresco y solo lectura. En evolutivos de riesgo aplica `evolution-review`. Entrega objetivo, restricciones y artefacto sin conclusiones. Recoge diagnóstico antes del acta. Comprueba control positivo, defecto rechazado y mejora admitida.
4. **Resolver.** Devuelve el contraejemplo al responsable dentro del presupuesto. Si falta autorización, dependencia o reserva, conserva por paso evidencia, responsable y condición observable para reanudar. Retoma desde la unión pendiente. Backlog cierra con autoridad, AC/DoD, evidencia y destino verificados. Las mejoras opcionales y el aprendizaje no bloquean.

Al terminar un intento, separa fin de sesión, resultado del worker y aceptación. Si el evaluador solo ve la conversación, muestra criterio, esperado, observado, destino y límites sin secretos. Para localizar huecos en observaciones integradas v2 puedes usar el [resumen opcional](contracts.md#resumen-de-pendientes). Un veredicto del modelo no sustituye al verificador.
