# Piezas reutilizables

Para una pieza de biblioteca que ya existe, inspecciona el nombre y la procedencia. En el editor selecciona sus objetos y comprueba las acciones de Biblioteca. Prueba la reinserción en una escena vacía autorizada. Una biblioteca `.excalidrawlib` y un paquete de contenido de NextDraw tienen formatos distintos. Si la CLI ofrece `pack inspect`, inspecciona antes de reutilizar. No instales ni publiques por el hecho de crear una pieza.

Para un constructor [MCP o SDK](../mcp.md), comprueba `nextdraw://capabilities` y el registro efectivo. La operación generativa puede anunciarse fuera de `tools/list`. Hace falta un transporte que permita invocarla.

1. Lee `nextdraw://constructors/index` o `sdk.generative.index()`. Si viene vacío, no infieras un catálogo completo. Recupera solo el detalle pertinente por su URI o `sdk.generative.detail(id)`.
2. Adapta el ejemplo del detalle y valida campos requeridos, tamaños, versión y recursos. [constructor.json](../../examples/constructor.json) presupone que `tarjeta` y sus parámetros fueron encontrados. Evita fijar datos de un pack ajeno.
3. Solicita `invoke_constructor` con `dryRun: true` y `expectedRevision: null`. Comprueba el estado, las partes y la revisión. Si responde `refused`, corrige el parámetro o el presupuesto indicado. Si cambia el pack vuelve a consultar el detalle.
4. Solo con autorización, misma propuesta y revisión válida, aplica con `dryRun: false` y `expectedRevision` entero de la vista previa. En SDK usa `sdk.generative.preview(invocation)` y `sdk.generative.apply(invocation, {expectedRevision})`. Verifica la disponibilidad y el resultado estructurado.
5. Conserva `instanceKey` e IDs para las siguientes ediciones. Comprueba que actualizar la pieza respeta las partes separadas o bloqueadas. [Cierre](../delivery.md).

Si no existe el constructor, usa [formas y grupos](drawing.md) para una pieza independiente e indica la diferencia.
