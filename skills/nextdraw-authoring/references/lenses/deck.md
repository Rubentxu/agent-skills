# Presentar en el lienzo

Para tarjetas, filas o tablas repetibles usa el [guion de diapositivas](layout.md). Para separar un editable por marco, reutilizar figuras sin cabecera o producir un PDF sigue [publicación](publish.md).

Empieza por el cambio que buscas en la audiencia. Ordena la pregunta, la evidencia y la conclusión. Una idea y una jerarquía clara por marco. Decide por el contenido antes de elegir la herramienta.

## Marcos libres para explicar, enseñar y contar

Para una historia con ilustraciones, cronología, diagramas o composiciones distintas adapta [relato.nextdraw](../../examples/relato.nextdraw). Usa `scene` con el [motor local](../runtime.md) o crea marcos con `F` y enmarca selecciones con `W` en el editor si lo anuncia.

Usa marcos `type="frame"` con `id` y `name`, área 1280 × 720 y orígenes horizontales separados 1360 unidades como punto de partida. Sitúa cada hijo en coordenadas globales y referencia el marco por `frameId`. Desplaza también a los hijos al cambiar de origen. Numera y ordena los marcos. Comprueba que no se recorta ningún texto y que la lectura funciona al recorrerlos uno a uno. Guarda los marcos como documento editable. Una secuencia de marcos por sí sola no acredita una sesión de presentación.

## Portada y comparativas nativas

Para comparar alternativas, adapta [decision.json](../../examples/decision.json). Mantén sus recursos y las claves únicas. Primera diapositiva `cover` con título, subtítulo opcional y figura opcional `rectangle`, `ellipse` o `diamond`. Para `comparison` usa de dos a cuatro opciones con título y cuerpo breve. Envía `slides` y `resources` a `deckPreview` y `deck`. La respuesta identifica `nd/deck/v1`. La petición no lleva ese campo. [El adaptador](../runtime.md) lo hace en una sesión nueva.

En la interfaz, menú superior izquierdo → Componer desde una receta → `deck`, si está disponible. Pega una línea completa por diapositiva. Reserva `|` y `=` para la estructura.

```text
inicio=cover|¿Dónde probar?|Elegir según el riesgo|diamond
alcance=comparison|Qué comprobar|local=En local=Una regla aislada|cola=En integración=El contrato con la cola
```

Previsualiza. Si hay desbordamiento, revisa la división que propone el editor o simplifica el texto sin perder datos. Aplica la versión revisada. Fuera del campo de texto avanza y retrocede con las flechas. En esa receta `Esc` durante la presentación conserva el deck, mientras que Cancelar puede deshacerlo. Guarda y reabre.

El contrato MCP v1 de referencia carece de herramienta de deck. Si solo tienes MCP, conserva el guion y comprueba si puedes trabajar sobre otra superficie autorizada. Mantén también la petición de autoría si va a regenerarse. Exportar marcos no garantiza conservar la estructura del deck ni genera un PPTX. [Verificar y entregar](../delivery.md).

Para cruces, solapes deliberados, medición de tinta o una vista de un solo marco, consulta [revisión por ID](review.md).
