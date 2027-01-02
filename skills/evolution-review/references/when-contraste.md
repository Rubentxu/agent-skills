# ¿Cómo refutar la paridad y decidir el cierre?

## Intentar refutar

- Reconstruye prerrequisitos desde un checkout limpio sin configuración personal. Sigue cada dependencia hasta el resultado si falta. En transiciones de estado exige demostrar la salida del origen y el cumplimiento positivo del destino. Ensaya un tercer estado erróneo que también abandone el origen.
- Sigue la ejecución desde el perfil hasta la aserción final. ¿Qué permite pasar? ¿Se confunde medir con cumplir? Recalcula los veredictos desde datos crudos con un criterio independiente. Comprueba cobertura, identidad, frescura y casos omitidos. Distingue error del producto, del instrumento y de la especificación.
- Ejecuta en aislamiento un control correcto, una mutación defectuosa y una mejora permitida. Busca falsos verdes y bloqueos de mejoras. Registra comandos, valores y límites. No modifiques bases ni rebajes umbrales para pasar.
- Si se dispone de revisión independiente, proporciona intención, restricciones y candidato sin conclusiones previas. Congela el diagnóstico antes de revelar el acta y contrastar discrepancias. Sin independencia acreditada, declara la limitación.
- Evita reactivar el mismo recorrido si ya está en curso. Consulta bajo demanda a code-quality-evidence-review para diseño, seguridad y mantenibilidad, ux-research para uso, delivery-first-testing para coste y perfiles, retrospective-cycle-audit para causas. Si faltan, aplica los controles anteriores directamente.

## Decidir y aprender

Entrega una tabla por requisito con esperado, observado, evidencia y límite. Distingue ejecutado, inspeccionado e inferido. FAIL requiere contraejemplo, INVALID indica medición defectuosa, NOT_RUN ausencia de ejecución, INCONCLUSIVE evidencia insuficiente y REVIEW_REQUIRED juicio pendiente. Solo PASS demuestra el contrato obligatorio. Una sustitución necesita sucesor aprobado. Mantén observaciones aparte. Si hay discrepancias recomienda reabrir el criterio original, preserva el historial y registra defectos independientes por separado. Nunca cambies el tablero sin autorización.

En cierre formal aplica el [protocolo de evidencia](../README.md) con el contrato original congelado. Un resultado estructural favorable requiere además verificar el contenido. Repite el caso escapado y una mejora legítima tras corregir producto, prueba o instrucciones. Mide reincidencias, falsos rechazos y coste por cambio. Detén reintentos sin progreso y escala la contradicción concreta.
