# Del significado a las conexiones

Escribe primero la pregunta que resuelve el mapa. Enumera entidades, dirección y verbos. Distingue hipótesis y hechos. Para arquitectura implementada conserva [la procedencia](../handoff.md). Elige una dirección dominante. Usa un rombo solo si hay una decisión y rotula las salidas. Separa planos o subprocesos antes de encoger textos.

## Elegir antes de escribir

Si importan las medidas exactas, el tamaño de letra o varios niveles por caja, empieza por [maquetación con escena nativa](precision.md). Para etiquetas breves vinculadas a sus figuras usa `compose`. En la distribución 0.21.0 ten en cuenta lo siguiente.

- Hasta 200 puntos de código Unicode por `label` en nodos y conexiones, descontando espacios exteriores. Los saltos interiores cuentan. Abrevia o divide por sentido sin truncar contenido en silencio. El Markdown se muestra como texto.
- `kind` admite `rectangle`, `ellipse` y `diamond`. En `node.style` usa `strokeColor`, `backgroundColor`, `fillStyle`, `strokeStyle`, `strokeWidth`, `opacity` y `roughness`. No envíes campos tipográficos. En `connections` usa `inkOfSource` para heredar el trazo.
- La validación y el trazado inicial ocurren **antes** de `--resize`. Si ves un rechazo no pruebes alturas arbitrarias. Ensaya la misma petición sin conexiones y con `--inspect` para leer las medidas estimadas, aumenta solo la separación que falta o usa `scene --connect`. Ningún paso necesita guardar.
- El adaptador identifica `connections[i]` desde cero, el ID y los extremos cuando puede deducirlos. Un prefijo que reproduce un rechazo acota el problema, no establece causalidad. Si los extremos reales difieren de los pedidos revisa las cajas indicadas, también tras `--orbit`. Un solape permitido no excusa enlaces incorrectos.

## Empezar en blanco

Para Node o CLI adapta [flujo.json](../../examples/flujo.json), una petición `CompositionSpec`. El motor calcula tamaños, enlaces y etiquetas. Usa `operationId` estable al repetir la misma operación. Asigna a cada nodo `key`, `id`, `seed`, `kind` y posición. Elige un único origen por nodo, ya sea `x` e `y`, `anchorKey` anterior o `anchorId` existente. Para posición relativa usa `relation` y `gap`. Cada conexión lleva sus propios `id` y `seed`, un origen `sourceKey` o `sourceId` y un destino `targetKey` o `targetId`. La etiqueta `label` se vincula al objeto.

- Motor web local en memoria. [Ejecuta compose](../runtime.md) con `--orbit` para llevar los extremos al contorno. Inspecciona la vista y los anclajes. Para ampliar una copia añade `--base` y usa IDs nuevos. Una repetición con el mismo `operationId` puede devolver `replayed`. No la uses para cambiar textos.
- CLI si su ayuda anuncia estos comandos. Desde el directorio de trabajo, con `SPEC` apuntando a la petición y en una carpeta nueva, ejecuta el ensayo antes de guardar. Para un original existente usa su copia.

```sh
printf '%s\n' '{"type":"excalidraw","version":2,"elements":[]}' > base.nextdraw
nextdraw-cli compose base.nextdraw "$SPEC" --dry-run
nextdraw-cli compose base.nextdraw "$SPEC" --out flujo.nextdraw
nextdraw-cli query flujo.nextdraw --full --limit 20
nextdraw-cli diagnose flujo.nextdraw
```

Verifica el código de salida, `ok` y `result` de cada paso antes del siguiente. Sin `--out` la CLI puede modificar el original. En la versión de referencia `compose` admite 64 nodos y 128 conexiones. Divide por unidad de lectura antes de alcanzar los límites.

## Cuando una palabra se parte dentro de una figura

Inspecciona la imagen aunque la geometría no dé avisos. Prueba una etiqueta más breve o, si `probe` devuelve `wasm.resize`, ajusta la caja del nodo recién creado antes de enlazar al contorno. El adaptador acepta `--resize '["pruebas",255,0,180,100]' --orbit` junto a `compose`. Repite la opción solo para las demás cajas que necesiten ajuste. Los cinco valores son ID, x, y, ancho y alto en unidades de escena. No añadas `width` al nodo del contrato. Revisa las salidas y la separación con el resto.

## Trabajar dentro del editor

Si está presente, menú superior izquierdo → Componer desde una receta. Para `process` usa una línea `clave=rol=etiqueta` con roles `actor`, `step`, `decision` y `output`. Para `architecture` usa `entry`, `service`, `store` y `external`. Por ejemplo, una secuencia sencilla de proceso admite lo siguiente.

```text
persona=actor=Autora
revision=step=Revisar el cambio
resultado=output=Informe
```

Revisa la cadena propuesta. Para bifurcaciones usa composición con conexiones explícitas o enlaza manualmente las figuras. En [MCP](../mcp.md) usa `spec.nodes` y `spec.edges` con ancla existente, nunca la entrada de CLI. Una vista C4 dibujada por composición general sigue siendo una representación manual. No invoques `compose_context` por ver `c4.context` en un índice.

[Comprueba](../delivery.md) que cada flecha conserva ambos extremos, que los verbos corresponden al sentido y que el lector puede seguir las ramas sin adivinarlas.
