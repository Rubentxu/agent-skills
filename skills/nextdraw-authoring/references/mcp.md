# MCP, SDK y WebMCP

Trabaja con la sesión habilitada por el anfitrión. Si debes configurar stdio y dispones de un binario verificado, consulta su ayuda. `nextdraw-mcp --document archivo.nextdraw` sirve un documento por stdio en lectura de forma predeterminada. El propietario del host determina los permisos adicionales. No cambies perfiles, confirmaciones, permisos o conexiones para franquear una denegación.

## Buscar la operación más pequeña

1. Reutiliza el registro de la sesión o consulta `tools/list` con su paginación y los recursos disponibles. Si necesitas contexto, pide `nextdraw://capabilities`, después el esquema o detalle concreto. `nextdraw://recipes/index` resume recetas. Abre solo la elegida. No presupongas que las funciones del núcleo están disponibles como herramientas.
2. Lee el mínimo con `inspect_scene` y `{"include":["summary"]}`. Localiza por predicado con `find_elements` y `{"filter":{"text":"Probar"},"limit":5}`. Para relaciones usa `{"from":"id-observado","relation":"outgoing"}`. Para consultar tramos de una flecha usa `inspect_scene` con `id`, `include:["handles"]` y liga la revisión. Evita volcar la escena.
3. En una extensión sobre un ancla existente, sustituye el ID del [ejemplo](../examples/mcp.json) y proporciona un `operationId` propio. `compose_diagram` acepta `spec.nodes` y `spec.edges`. El primer nodo parte de `anchorId` y los demás pueden referir claves anteriores por `anchor`. La versión de referencia admite 32 nodos y 64 aristas. Con lienzo vacío usa el [recorrido de creación](lenses/diagram.md) compatible con el destino.
4. Consulta `permissions.preview` y `permissions.apply`. `compose_diagram` y `revise_diagram` pueden requerir `write` incluso para planificar. `export_diagram` usa `file`. Solicita primero `dryRun: true` donde exista. Examina el plan y sus efectos. La previsualización no demuestra que la escritura vaya a funcionar ni autoriza su aplicación.
5. Tras comprobar el permiso y la confirmación requeridos, conserva la operación revisada y aplica con `dryRun: false` y `expectedRevision` de la revisión observada. En herramientas ordinarias v1 es una cadena. El [constructor](lenses/component.md) usa un entero en la aplicación. Nunca reutilices la misma identidad para una intención diferente.
6. Comprueba `isError`, `structuredContent`, estado, motivo, revisión y objetos afectados. Una respuesta `refused` puede viajar sin error de transporte. Usa `review_diagram` con `{"checks":["unlabelled","freeArrows","locked"]}` si aporta información. Contrasta los textos visibles, no solo el número de IDs. Para [editar](lenses/edit.md) evita lotes de acciones dependientes sin garantía explícita de atomicidad.

## Variantes

- Si el host suministra el SDK, usa `sdk.tools.inspect_scene({include:["summary"]})` o el método anunciado con el nombre MCP. `fromMcpClient` y `fromCodeModeHost` adaptan el transporte. Usa los permisos reales del anfitrión. Para generativos un resultado `available:false` obliga a consultar el motivo.
- WebMCP es opcional. Observa si se registraron `getSceneSummary`, `queryElements`, `getElement` o `getConnections`. La edición y `exportDiagram` requieren capacidades adicionales. El conjunto de primitivas puede carecer de `compose_diagram`. Con un registro ampliado confirma los nombres y los rótulos resultantes. Nunca supongas acceso a la sesión WASM interna.
- Una capacidad anunciada sin operación invocable es información. Para una versión diferente adapta las entradas al esquema efectivo y vuelve a comprobar el resultado.

[Diagnosticar y guardar](delivery.md)
