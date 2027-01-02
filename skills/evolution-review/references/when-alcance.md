# ¿Qué debía conservarse o cambiar?

Ejecuta los comandos desde la raíz de la skill salvo indicación distinta.

Trabaja en lectura salvo autorización de cambio. Elige el caso de mayor riesgo. Para cambios triviales basta una postcondición observable y su contraejemplo. En paridad, entregas transversales o cambios de certificación aplica el recorrido completo.

## Reconstruir antes de juzgar

1. Fija revisión, artefacto, alcance y fuentes originales. Recupera el paquete, especificación y referencia acordada, incluidos instrumentos auxiliares. Distingue la versión anterior, el objetivo y la base de regresión aprobada. Señala contradicciones en la propuesta del propio auditor. No deduzcas intención de un test ni de Done.
2. Si se importó o cambió el plan, contrasta los criterios aprobados con las obligaciones efectivas antes de delegar. Para contratos ya estructurados usa [scripts/check_review.py](../scripts/check_review.py) con `--compare-scope propuesta.json vigente.json` si ahorra trabajo. Confirma los posibles cambios de ID y alcance en origen.
3. Por capacidad clasifica conservar, evolucionar, sustituir, deprecar, retirar u observar. Registra sucesor y autoridad para excepciones. Traza requisito → código alcanzable → interacción → efecto persistido → comprobación → evidencia. Identifica dependencias de entorno y supuestos históricos. Usa CogniCode o Guard si están disponibles y contrasta sus resultados con la fuente.
4. Reproduce el flujo real. En GUI mide condiciones efectivas tras inicializar, regiones completas, foco, interacción y resultado tras recargar. Cuando proceda contrasta el estado del dominio por los canales agénticos. Si falta el ejecutable, limita tu juicio a las fuentes y evidencias reproducibles.

Al revisar propuestas para agentes limitados intenta implementar mentalmente cada tarea desde sus enlaces. Identifica dos interpretaciones incompatibles que pasarían los AC, si existen, y concreta el caso que las distingue. Conserva la versión de referencia previa y permite mejoras que mantienen el resultado.
