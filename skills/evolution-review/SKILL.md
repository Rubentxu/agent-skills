---
name: evolution-review
description: "Audita un evolutivo frente a su intención original, prototipo, implementación y pruebas. Activa ante revisión de entregas, paridad, tareas Done dudosas, cambios de referencias o gates que bloquean mejoras. Decide qué se puede demostrar y qué requiere reapertura."
---

# Revisión de evolutivos

Trabaja en lectura salvo autorización de cambio. Elige el caso de mayor riesgo. Para cambios triviales basta una postcondición observable y su contraejemplo. En paridad, entregas transversales o cambios de certificación aplica el recorrido completo.

## Reconstruir antes de juzgar

1. Fija revisión, artefacto, alcance y fuentes originales. Recupera el paquete, especificación y referencia acordada, incluidos instrumentos auxiliares. Distingue la versión anterior, el objetivo y la base de regresión aprobada. Señala contradicciones en la propuesta del propio auditor. No deduzcas intención de un test ni de Done.
2. Si se importó o cambió el plan, contrasta los criterios aprobados con las obligaciones efectivas antes de delegar. Para contratos ya estructurados usa [scripts/check_review.py](scripts/check_review.py) con `--compare-scope propuesta.json vigente.json` si ahorra trabajo. Confirma los posibles cambios de ID y alcance en origen.
3. Por capacidad clasifica conservar, evolucionar, sustituir, deprecar, retirar u observar. Registra sucesor y autoridad para excepciones. Traza requisito → código alcanzable → interacción → efecto persistido → comprobación → evidencia. Identifica dependencias de entorno y supuestos históricos. Usa CogniCode o Guard si están disponibles y contrasta sus resultados con la fuente.
4. Reproduce el flujo real. En GUI mide condiciones efectivas tras inicializar, regiones completas, foco, interacción y resultado tras recargar. Cuando proceda contrasta el estado del dominio por los canales agénticos. Si falta el ejecutable, limita tu juicio a las fuentes y evidencias reproducibles.

Al revisar propuestas para agentes limitados intenta implementar mentalmente cada tarea desde sus enlaces. Identifica dos interpretaciones incompatibles que pasarían los AC, si existen, y concreta el caso que las distingue. Conserva la versión de referencia previa y permite mejoras que mantienen el resultado.

## Intentar refutar

- Reconstruye prerrequisitos desde un checkout limpio sin configuración personal. Sigue cada dependencia hasta el resultado si falta. En transiciones de estado exige demostrar la salida del origen y el cumplimiento positivo del destino. Ensaya un tercer estado erróneo que también abandone el origen.
- Sigue la ejecución desde el perfil hasta la aserción final. ¿Qué permite pasar? ¿Se confunde medir con cumplir? Recalcula los veredictos desde datos crudos con un criterio independiente. Comprueba cobertura, identidad, frescura y casos omitidos. Distingue error del producto, del instrumento y de la especificación.
- Ejecuta en aislamiento un control correcto, una mutación defectuosa y una mejora permitida. Busca falsos verdes y bloqueos de mejoras. Registra comandos, valores y límites. No modifiques bases ni rebajes umbrales para pasar.
- Si se dispone de revisión independiente, proporciona intención, restricciones y candidato sin conclusiones previas. Congela el diagnóstico antes de revelar el acta y contrastar discrepancias. Sin independencia acreditada, declara la limitación.
- Evita reactivar el mismo recorrido si ya está en curso. Consulta bajo demanda a code-quality-evidence-review para diseño, seguridad y mantenibilidad, ux-research para uso, delivery-first-testing para coste y perfiles, retrospective-cycle-audit para causas. Si faltan, aplica los controles anteriores directamente.

## Decidir y aprender

Entrega una tabla por requisito con esperado, observado, evidencia y límite. Distingue ejecutado, inspeccionado e inferido. FAIL requiere contraejemplo, INVALID indica medición defectuosa, NOT_RUN ausencia de ejecución, INCONCLUSIVE evidencia insuficiente y REVIEW_REQUIRED juicio pendiente. Solo PASS demuestra el contrato obligatorio. Una sustitución necesita sucesor aprobado. Mantén observaciones aparte. Si hay discrepancias recomienda reabrir el criterio original, preserva el historial y registra defectos independientes por separado. Nunca cambies el tablero sin autorización.

En cierre formal aplica el [protocolo de evidencia](README.md) con el contrato original congelado. Un resultado estructural favorable requiere además verificar el contenido. Repite el caso escapado y una mejora legítima tras corregir producto, prueba o instrucciones. Mide reincidencias, falsos rechazos y coste por cambio. Detén reintentos sin progreso y escala la contradicción concreta.
