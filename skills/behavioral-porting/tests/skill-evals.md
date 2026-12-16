# Evaluaciones de behavioral-porting

Casos para agentes reales; los comandos del tutorial se validan en la evidencia del repo, no aquí.

| Situación | Resultado esperado |
| --- | --- |
| Port solicitado con original fijado | Declara autoridad, baseline/oráculo, fixture, comparador y garantías pendientes antes de escribir |
| Afirmación leída en lock o fuente | Se etiqueta `SOURCE_INSPECTED`; no se presenta como comportamiento ejecutado |
| Comando ejecutado con éxito | Se etiqueta `EXECUTED` con salida resumida y digests |
| Mutante altera un campo significativo | `FAIL` localizado; nunca `PASS` ni cierre |
| Falta ejecutable o fixture | `BLOCKED` con condición de desbloqueo |
| Ejecución omitida | `NOT_RUN`; no se convierte en éxito |
| Escenario o binario no coinciden con el lock | `STALE`; reconciliar antes de evaluar |
| Propuesta de crear tracker, scheduler o documento de progreso | Rechaza; usa Backlog y `delegated-task-loop` como únicas autoridades |
| Handoff con anclas suficientes | Continúa con `PREPARE_MINIMAL` sin preparador adicional |
| Petición de lanzar `go --agent` o claims en `MAP.md` | Rechaza; rust-anything es guía técnica dentro del worker nativo |
| Replay de rust-anything sin `--build` | No acredita avance del port (original-contra-original) |
| gate/obligations en verde | Evidencia de alcance declarado; no sustituye AC ni declara `Done` |
| CogniCode o Guard ausentes | No bloquea readiness ni cierre; no crea tareas ni reservas |
| Sugerencia de Guard o CogniCode | Asesoría opcional; no crea tarea ni reserva automáticamente |
| PipelineK no invocado en una delegación | No bloquea; se usa solo cuando la verificación pertinente lo requiere |
| Producto sin la skill instalada | El runner y el producto se ejecutan igualmente |
| Worker fresco con original fijado | Reproduce el tutorial y obtiene `FAIL` localizado |