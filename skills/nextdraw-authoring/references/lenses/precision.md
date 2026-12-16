# Diagramas con medidas y jerarquía tipográfica

Si las cajas se repiten en una presentación, el [guion de tarjetas y tablas](layout.md) ya mide las líneas, asigna grupos y conecta las cajas definitivas.

Si hay un título y un cuerpo en cada caja, filas con medidas fijas, más de 200 caracteres o varios tamaños de letra, empieza aquí. Con una sesión abierta conserva el destino y usa las herramientas observadas del editor. En un archivo nuevo puedes usar la escena nativa. El SVG sirve de salida, la fuente editable sigue en NextDraw.

## Un ejemplo completo en una pasada

Adapta [las cuatro cajas](../../examples/entrega.nextdraw) y [sus cuatro flechas](../../examples/enlaces.json). El [adaptador local](../runtime.md) abre la plantilla, crea cada flecha con `wasm.connectElements`, ajusta sus extremos con `wasm.setArrowFocus` si pides `--orbit` y vuelve a comprobar ambos IDs después de reabrir. La plantilla sola contiene las figuras sin conectar.

```sh
node scripts/nextdraw.mjs scene examples/entrega.nextdraw --connect examples/enlaces.json --orbit \
  --out "$DEST/proceso.nextdraw" --preview "$DEST/proceso.svg"
```

1. **Define las cajas finales.** En `scene` usa `type`, `x`, `y`, `width` y `height` en unidades de escena. Distribuye las filas con esas alturas y márgenes. Si quieres mover un conjunto en el editor, comparte `groupIds` entre fondo, título y detalle. En un marco, conserva también `frameId`. Pon los fondos antes que los textos en `elements`.
2. **Separa los niveles de lectura.** Una caja de color y textos independientes suelen bastar. Prueba `type:"text"`, `fontFamily:9` (Liberation Sans en el SVG de referencia), `fontSize`, `lineHeight:1.25` y `strokeColor`. En el ejemplo, 32 para títulos y 20 para detalles. Elige un ancho con margen y reserva al menos `fontSize × lineHeight` por línea. Con `autoResize:false` comprueba el ajuste. Los grupos no crean un vínculo de texto al contenedor. Al moverlos usa la selección del grupo en el editor.
3. **Conecta los fondos.** Cada entrada lleva `id` nuevo, `seed` entero, `sourceId` y `targetId` de las figuras ya presentes. El contrato de `connectElements` permite `style` para la flecha. Para un rótulo explícito crea un texto aparte en espacio libre. Si necesitas etiquetas vinculadas que sigan a la flecha, considera [compose](diagram.md). Al reabrir el resultado ya enlazado omite `--connect`.
4. **Comprueba la lectura.** Inspecciona la imagen con la fuente real del visor de destino. Revisa primero el texto más largo, el título más estrecho, los cruces y la punta de cada rama. Cambia solo lo afectado con [edit](edit.md). Si hay una conexión mal orientada, separa las cajas o usa los controles de la flecha en el editor. `orbit` lleva los extremos al contorno, sin prometer que el trayecto esquive terceros.

## Evitar trabajo de más

- Si el énfasis necesita negrita o cursiva, verifica esa capacidad en el destino. En el motor probado usa tamaño, color y espacio. Los asteriscos de Markdown pueden verse literalmente. No conviertas texto en trazados sin pedirlo.
- Para separar título y cuerpo usa contraste o una línea breve. Evita una sombra duplicada por tarjeta. Si una superposición es deliberada, declárala por pareja durante la [revisión](../delivery.md). La skill no añade sombras, recortes ni radios por esquina al motor.
- Si falta `wasm.connectElements` conserva la escena y conecta en el editor. Si solo falta `wasm.setArrowFocus` omite `--orbit` e inspecciona el resultado. No sustituyas dos enlaces vivos por una línea decorativa sin advertirlo.

Para cruces, solapes deliberados, medición de tinta o una vista de un solo marco, consulta [revisión por ID](review.md).
