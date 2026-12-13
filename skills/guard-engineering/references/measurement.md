# Observabilidad: medir valor sin crear burocracia

Usar checkpoints/resultados ya existentes. No instalar hooks, daemon ni base de métricas. El host puede proyectar contadores reales del medidor delegated-task-loop, recibos CogniCode/Guard y observaciones de un operador, sin entregar transcripts ni argumentos de herramientas. Nunca sumar tiempos concurrentes para calcular reloj de entrega; overhead es tiempo atribuible a herramientas/interpretación en la ruta crítica si el host lo puede observar. Si no, null.

El helper local, puro y opcional, agrega filas ya observadas:

    python3 scripts/advisory_metrics.py examples/observations.json

Cada fila de schemaVersion 1 contiene runId único, cohort (baseline/advisory), sourceRef, optional pairId para tareas comparables elegidas previamente, status (observed/partial/not-run/unknown), y metrics con valores enteros no negativos o null:
- elapsedMs (reloj global); advisoryMs (overhead atribuido, no tiempo sumado de procesos); tokens (contador normalizado del host); contextBytes (bytes entregados, no tokens); calls (consultas observadas); reused (evidencias reutilizadas, según criterio estable).
- findings, confirmed, dismissed, actedOn: contadores deduplicados dentro del mismo alcance. actedOn <= confirmed; confirmed + dismissed <= findings cuando los tres se conocen. Los pendientes no son falsos positivos.
- No presentar faltantes como cero. Fuente, revision, tool versions, task class y criterio de medición deben poder recuperarse desde sourceRef; no almacenar código, prompts ni secretos en estas filas.

La salida incluye cobertura por métrica, medianas por cohorte, conteo de runs por estado y deltas de pares completos (advisory menos baseline) con denominador por métrica. No mezcla pares incompletos, no atribuye causalidad ni estima tiempo ahorrado. Una cohorte es observacional; para comparación elegir tareas similares, misma política, modelo/harness y condiciones razonablemente comparables, documentar confusores. Sin comparador no afirmar mejora de productividad.

En retrospectiva existente: mantener si la evidencia cambia decisiones con coste razonable; reducir alcance si repite contexto o no aporta valor; retirar consultas sin utilidad observada. La medición es opcional, nunca un gate ni un nuevo campo obligatorio del backlog. Reportar adopción/descartes con denominadores; no fijar cuota de hallazgos.
