# Evaluación operacional por pares

La recuperación semántica y los benchmarks documentales pertenecen a software-knowledge. Esta evaluación mide el workflow completo, no el ranking de conocimiento. No usa agentes como simuladores de tokens.

Diseñar casos con un conjunto fijo de tareas y base Git exacta, AC/DoD, política de acceso, límites de esfuerzo y orden reproducibles; hash SHA-256 del manifiesto (workloadDigest). Comparar agente único, supervised-task-loop y delegated-task-loop; usar clones desechables equivalentes, sin compartir memoria generada entre variantes. Repetir y alternar el orden para reducir sesgo de caché. environmentDigest representa el modelo/host/versión, presupuesto, permisos y herramientas comunes, excluyendo únicamente el tratamiento comparado. Si no se puede igualar la configuración, declarar comparabilidad limitada; no agrupar pares distintos.

Medir desde el host: totalTokens suma supervisor, workers y revisores incluyendo intentos fallidos; si falta algún consumo, omitir la métrica. Separar transferBytes de tokens. Medir pico de contexto del supervisor solo con contador real, no longitud del checkpoint. Latencia en ms, lecturas repetidas equivalentes, intervenciones, recuperación, recursos huérfanos y tareas reabiertas. Ausencia no es cero. Un evaluador independiente contrasta aceptación y evidencias; no usar el estado Done como única evidencia. Para aceptación pass, todas las tareas del caso deben estar aceptadas y el run completado. Registrar resultados parciales/failed/blocked con costes observados, no descartarlos. Reaperturas requieren ventana igual para los tres tratamientos.

El ejemplo es sintético, no una campaña ejecutada:

```bash
python3 scripts/evaluate_runs.py examples/evaluation-plan.json
```

Guardar esa plantilla y las observaciones reales en estado privado, no en el checkout del consumidor. Ejecutar evaluate_runs.py PLAN OBSERVACIONES. Cada registro incluye case, pair, variant, runId, workloadDigest, environmentDigest, status, metrics, acceptance, reviewerRef y evidenceRefs. El planDigest impide confundir planes. NOT_RUN no lleva mediciones. Métricas admitidas: acceptedTasks, totalTokens, elapsedMs, transferBytes, supervisorPeakContextTokens, repeatedReads, interventions, recoveryMs, resourceLeaks, reopenedTasks, confirmedDefects. Todas enteras no negativas; desconocidas se omiten.

El informe compara el candidato frente a cada baseline por separado. Registra muestras excluidas, regresiones de completitud/calidad y deltas con tamaño de muestra, incluyendo el coste de fallos. Tokens y tiempo por entrega se calculan solo entre ejecuciones aceptadas. Sin observaciones: not-evaluated, medianas null. No certifica los datos ni permite afirmar superioridad a partir de fixtures. Una muestra pequeña es exploratoria, no significación estadística.

Los resultados no se inyectan al supervisor habitual; consultarlos al evaluar metodología o ajustar presupuestos.

Métricas adicionales opcionales: briefPreparationMs, firstUsefulChangeMs, contextQuestions, redundantVerificationMs, administrativeWorkerMs, stewardMs, bureaucracyBlockedMs, duplicateOperations, workerOutputTokens, workerRounds. Medir solo con evidencia observada, misma unidad y alcance. [Telemetría](telemetry.md) local; coste de todos los agentes incluidas esperas, intentos e intervenciones. Ajustar model routing por coste por entrega aceptada, no por precio/token aislado.

## Piloto real fijado

Ver [protocolo piloto](pilot-validation.md). El plan v2 fija variantes, pares previamente asignados y orden rotado; distingue ejecución sin registro de NOT_RUN explícito. Incluye baseline delegado anterior. role_cost.py agrega costes por sesiones de todos los roles e intentos, solo si inventario y uso son completos; no suma duraciones solapadas. La evidencia de host y la aceptación independiente permanecen necesarias.

## Endurance: comparación específica

Añadir una campaña distinta del piloto corto existente. V2 de evaluate_runs permite variants/candidate: continuous-context (sin relevo, con compactación permitida), fixed-relay (45/50/60 y mismo presupuesto), adaptive-relay (Endurance). Fijar un conjunto de cambios reales de diagnóstico y evolución de contrato suficientemente difíciles para superar el primer intento; nunca forzar esperas artificiales. Mantener mismo modelo, permisos, AC/DoD, entorno, límite global de tarea y coste total. No comparar la ejecución continua con un presupuesto de 60 si los otros tienen 120; mismo presupuesto total. Rotar orden, al menos 3 pares exploratorios; no afirmar significación. Nuevas métricas enteras opcionales relayCount, relayPreparationMs, successorFirstUsefulChangeMs, repeatedHypotheses, lostProgressEvents, deadlineOverruns, tasksAcceptedWithinHour. Usar tiempos observados y contabilidad role_cost de todos los intentos, incluyendo transferencia y revisiones. Exigir no incremento de defectos/reopens y cero operaciones duplicadas o pérdida demostrada de trabajo antes de optimizar tiempos. Sin agente nativo = NOT_RUN, no inventar ensayo. Los canarios Linux solo prueban conservación de plazo y reserva con operaciones reales.

## Comparar dos versiones del workflow sin cambiar el producto

El piloto existente admite `python3 scripts/pilot.py plan --workflow-before <SHA> --workflow-after <SHA> --repetitions 2`. Fija ambas revisiones completas de skills y los mismos workloads/oráculos de código existentes. Dos repeticiones por caso (12 ejecuciones planificadas, no observadas), orden alternado; ampliar pares solo si el coste/objetivo lo justifica. Instalar cada versión de skills de forma selectiva en contextos separados, con checkout de producto idéntico al baseRevision del manifest de workloads; no modificarlo para acomodar un tratamiento. Los IDs de variante incluyen SHA, y los resultados se registran con evaluate_runs.py, no con otra base de datos. Medir tiempo hasta aceptación, tokens de todos los roles, duplicados y defectos, y los cuatro relojes observados de role_cost.py. Los intervalos de categorías simultáneas no son aditivos. Usar los oráculos existentes independientemente de cada agente. Solo el host puede lanzar sesiones nativas; este plan no ejecuta ninguna. Ausencia de agentes/observaciones es NOT_RUN/not-evaluated, no reducción de tiempos acreditada. Para otros ecosistemas, usar el contrato v2 de evaluate_runs con casos reales equivalentes, revisiones y digest de workload observados, sin introducir un runner o una puerta obligatoria.


## Flow-first: medir cierre del objetivo, no despacho

Para contrastar el evolutivo, fijar un workload real con dependencias en
diamante, tarea ocupada, candidato no integrado, operación viva, recurso
compartido y una tarea final explícita. Comparar versión previa y posterior
en evaluate_runs v2, mismos AC/DoD, presupuesto, host, modelo y permisos,
rotando el orden. Nuevas métricas opcionales: resolvedBlockers,
unresolvedBlockers, recurringBlockerRoots, blockerResolutionMs (suma de
duraciones observadas de episodios resueltos, pueden solaparse),
deliveryLagMs (tiempo medido de candidato a entrega según el mismo alcance).
Makespan = elapsedMs hasta aceptación completa. No extrapolar tokens o
tiempos de un canario de scripts; si no existen sesiones nativas reales,
la campaña se mantiene NOT_RUN. Usar retrospectiva para hipótesis, no
alterar prioridades o aceptación por una métrica.
