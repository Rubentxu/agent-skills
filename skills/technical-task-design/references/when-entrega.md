# ¿Cómo refutar y entregar el encargo?

Ejecuta los comandos desde la raíz de la skill salvo indicación distinta.

## Redactar y refutar

Usa el formato del destino. Incluye resultado, exclusiones, anclajes, decisiones, secuencia, ejemplos, comprobaciones y dependencias pertinentes. Distingue restricciones vinculantes con su fuente, recomendaciones modificables con evidencia y detalles locales libres. Un patrón propuesto por ti no adquiere autoridad del usuario.

Por criterio describe situación, acción, observable exacto, contraejemplo, prueba, superficie y evidencia que deberá aportar el ejecutor. Mantén separadas las pruebas previstas y los resultados obtenidos. Incluye la regresión de lo que debe seguir funcionando. Conserva la DoD aplicable.

Lee la tarea como si solo dispusieras de ella y sus enlaces. Intenta construir una solución equivocada que pasaría los criterios. Cierra el hueco. Prueba también una mejora legítima para detectar sobreespecificación. Comprueba que las referencias se pueden abrir desde el destino del worker. Si una duda cambia contrato, seguridad, coste irreversible o producto, resuélvela o marca únicamente el tramo afectado como borrador con pregunta y método. Entrega los demás tramos.

## Transferir

Usa [proyección por capacidades](boards.md). El [ejemplo técnico](../examples/plan.json) muestra el formato opcional para lotes. Desde esta carpeta ejecuta `python3 scripts/brief.py examples/plan.json markdown` o sustituye markdown por hodei-preview. El helper solo comprueba estructura y prepara texto. Nunca exige JSON para una tarea normal. Una vez importada, la tarea del proveedor es la autoridad. Al recibir evidencia contradictoria revisa la decisión, sus consumidores y solo las pruebas afectadas.
