# ¿Qué hacer ante cierres contradichos o bloqueos recurrentes?

Ejecuta los comandos desde la raíz de la skill salvo indicación distinta.

## Cierres contradichos
Si una tarea Done no resulta consumible, reconstruir AC originales, destino, PR y evidencia primaria; distinguir el veredicto de sesión del de entrega. Buscar bypass de fixtures, pruebas que omiten cliente exigido, falta de integración y cambios de alcance. Refutar antes de reabrir; preservar commits y notas, comprobar dependientes y entregar un caso de regresión focalizado. Una tarea abierta con código existente se inspecciona antes de redelegar.


## Flujo y bloqueos recurrentes (opcional)

Al cerrar un objetivo amplio o cuando se solicita retrospectiva de flujo,
usar scripts/flow_cycle.py por stdin con flow-cycle-observations v1:
cycleRef y episodes (id, rootKey, category, taskIds, status resolved/open,
resolutionMs observado o null, evidenceRefs). La fuente son eventos,
operaciones y checkpoints existentes, no otro registro. El resumen agrupa
raíces recurrentes y métricas de episodios; no deduce causas ni suma tiempos
como makespan cuando se solapan. Investigar solo una hipótesis material por
grupo, refutar primero y proponer mejoras a la tarea/decisión correspondiente.
No crear tickets por cada espera ni bloquear el cierre por esta revisión.
Sin episodios observados: NOT_OBSERVED. Usar métricas en evaluate_runs.py
de delegated-task-loop si está disponible, conservando evidencia y controles.

## Economía de validación opt-in

Si delivery-first-testing está instalada, analizar oportunidades comunicadas por su governor solo tras entrega o cuando el usuario elija la campaña. Comparar alcance, herramienta, caché y presión de recursos de runs; distinguir deuda del harness de saturación, no relanzar batería para medir sin presupuesto. Proponer retirada/composición de pruebas con garantía equivalente, ahorro y escapes observables. No crear automáticamente tarea, gate, regresión permanente ni dependencia de release; respetar selección de usuario y Backlog.md como autoridad.

Para economía de gates, si está instalada delivery-first-testing, usar gate_optimizer.py sobre las observaciones ya disponibles (no relanzar suites). Corroborar oportunidades, elegir solo la campaña solicitada y devolver propuesta deduplicable no bloqueante al flujo de Backlog.md.

Si el usuario elige comparar economía antes/después, usar pilot_summary.py de delivery-first-testing sobre recibos disponibles; diferenciar resultados de entrega, presupuesto, presión y escapes desconocidos. No convertir la campaña en gate.
