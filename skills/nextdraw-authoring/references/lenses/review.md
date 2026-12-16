# Revisar solo lo necesario

Usa el asistente de esta skill desde su carpeta. La revisión de geometría se ejecuta al reabrir cuando el motor la ofrece, incluso sin pedir una imagen. Usa la misma ruta al preparar un lote. No des por bueno un trayecto solo porque estén bien sus anclajes.

## 1. Empezar por el resumen

```sh
node scripts/nextdraw.mjs scene dibujo.nextdraw
```

- Si falta `geometry`, el motor no ha evaluado la geometría. Si `capped` es verdadero, el resultado es parcial. Un resumen sin avisos pendientes en ese caso no prueba que la selección esté limpia. Reduce el caso conservando los vecinos antes de concluir.
- `geometry.sample` conserva la muestra original. `actionable` cuenta los hallazgos que quedan por revisar y `unsupported` los que el motor no sabe reparar. Un resultado sin reparación automática puede ser un defecto real.
- `geometry.focus` destaca un cruce `edgeThroughNode` aunque falte en los tres primeros avisos. Devuelve `ids` (flecha, obstáculo), el número observado y, si comparten marco sin rotar, `frame` y `local` en unidades de ese marco. Elige `--inspect-id` para esos dos ID. Comprueba `ends`, el trayecto y el espacio alrededor de la punta. No deduzcas que la figura atravesada es un extremo.
- Si necesitas ayuda para seleccionar la lente, pasa solo la señal `review` de `geometry.focus`, `textFocus` o el error de tamaño al [router](../navigation.md). No envíes la escena al router.

## 2. Distinguir el fondo de un conflicto

Para un único solape intencional conserva `--allow-overlap '["banda","tarjeta"]'`. Para un lote declara, por ejemplo, este fichero `decoracion.json` con los identificadores reales del dibujo.

```json
{"backgrounds":["papel"],"contained":[["punto","tarjeta"]]}
```

```sh
node scripts/nextdraw.mjs scene dibujo.nextdraw --decorations decoracion.json
node scripts/nextdraw.mjs scene dibujo.nextdraw --inspect-id flecha --inspect-id tarjeta
```

`backgrounds` admite un rectángulo declarado como fondo que coincide con su marco. `contained` admite parejas ordenadas de detalle y rectángulo. Solo se clasifican solapes de figuras sin giro en el mismo marco mientras se mantenga la contención rectangular. Si el detalle sale, el aviso de solape vuelve a contar mientras haya intersección. Un fondo inválido o una pareja mal formada produce un error. No se suprimen cruces de flecha. Los recuentos se conservan en `geometry.decorations` y forman parte de `intentional`. No combines una excepción por pareja sin condiciones con la misma regla de contención. Confirma la intención visual, el orden de capas y las esquinas antes de declarar los roles.

## 3. Acercarse al problema

```sh
node scripts/nextdraw.mjs scene examples/entrega.nextdraw --frame sistema --max-width 900 --preview-png detalle.png
node scripts/nextdraw.mjs scene examples/entrega.nextdraw --inspect-id build-titulo --ink-in build
```

- `--frame` elige los miembros explícitos de un marco sin giro. Omite su título y borde de editor. `--max-width` reduce la vista en proporción, sin ampliarla. Se aplican solo a `--preview` y `--preview-png`. El informe de geometría, `--out` y `--svg` siguen siendo globales. La extracción parte del SVG del documento completo. Si no puede aislar la escena, revisa el original. Para un lienzo extenso, prueba primero un marco o una miniatura.
- `--inspect-id` devuelve las medidas pedidas y, para una figura, su etiqueta vinculada. `boxFit:null` es una ausencia de medición geométrica. Para un texto libre, `textFocus` sugiere la comprobación opcional. Con `--ink-in` da un único ID de texto y el ID de la tarjeta rectangular o del marco. El texto y el destino deben estar en el mismo marco y sin giro.
- La medición opcional rasteriza solo ese texto en una muestra transparente ampliada a un píxel por unidad. Usa Inkscape 1.x y Python 3 con Pillow accesible mediante `python3 -I`. `ink.margins` da las distancias al rectángulo exterior. El signo negativo señala tinta fuera. `ink.selectionFit` se refiere a la caja del propio texto. `ink.fit` se refiere a la tarjeta o marco. `unknown` exige revisar la causa. No prueba oclusión, recorte visible, radios de esquina, tipografía efectiva del navegador ni fidelidad de Canvas. Si faltan herramientas, usa la vista SVG y explicita lo que no se ha medido.
- La vista derivada aproxima la línea base de ciertos textos libres de una fila en Liberation Sans cuando el exportador emite el origen superior como línea base. En esa misma firma se usa el centro o el extremo derecho de la caja si el ancla SVG estaba en el borde izquierdo. `previewAdjustments.freeBaselines` cuenta esas filas si hubo corrección. Para diagnosticar el producto contrasta `--svg` literal con el editor. No atribuyas el ajuste al editable.

Tras una corrección reabre la copia, comprueba los avisos pendientes y vuelve a medir solo el caso afectado. [Entrega y recuperación](../delivery.md).
