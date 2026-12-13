# Evaluación de valor y coste (opt-in)

No crear otro medidor. Reutilizar métricas atribuidas del delegated-task-loop (worker/runtime meter, evaluación comparativa), supervised-task-loop y el agregado de guard-engineering si están disponibles. Usar únicamente checkpoints existentes. No cargar transcripts en el contexto del agente ni instalar hooks.

Comparar tareas de clase, riesgo, destino y política similares, manteniendo versión del modelo y harness cuando sea posible. Observar tiempo hasta primer cambio útil, reloj global, consultas repetidas, tokens reportados, rondas de supervisor, verificaciones repetidas, retrabajo y aceptación al primer intento. Medir también coste de lectura de la skill y asesoría en ruta crítica si el host lo atribuye. Faltante es desconocido, no cero. No sumar tiempos concurrentes ni usar bytes como tokens reales. Medir beneficio y overhead, no cantidad de skills abiertas.

Decidir en retrospectiva existente: mantener, reducir alcance o retirar consejos que no cambien decisiones. No convertir medición, piloto ni ratios en gates. Resultados unitarios del router no demuestran mejora en agentes reales.
