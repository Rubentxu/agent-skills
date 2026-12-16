# Recorridos e historias

Determina si se pide pasar de un marco a otro, animar objetos en el tiempo o entregar vídeo. Para lo primero usa [presentación](deck.md). Para animación, parte de una escena recuperable y anota los IDs estables, los estados inicial y final y qué debe pasar entre ambos.

En la versión observada busca controles de historia o línea de tiempo. Si el host anuncia `edit_story` lee su esquema antes de editar. Para una receta de `nextdraw://recipes/index` consulta su detalle y comprueba qué pasos requieren el núcleo. Una composición estática cubre únicamente la parte visual. No deduzcas que `compileStory` o `evaluateStory` son herramientas MCP.

Usa la ruta de reproducción disponible. Comprueba estado inicial, transición, final y vuelta al inicio. Conserva el documento y el archivo de historia separado si así lo exige la versión. Verifica su asociación al reabrir. Una imagen de un fotograma solo demuestra ese instante.

Si no hay reproducción, prepara los marcos o un guion temporal con tiempos, cambios de objeto y transición. Identifica el avance y el límite. Para vídeo comprueba por separado la existencia y reproducción del archivo final. [Entrega](../delivery.md).
