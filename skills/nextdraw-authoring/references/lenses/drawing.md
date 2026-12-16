# Dibujar por capas

Decide qué debe reconocerse a tamaño pequeño. Coloca primero la silueta y el espacio vacío. Asigna un color al foco, otro al contexto y un neutro para el contraste. Añade detalles solo si cambian la lectura. Alinea bordes, repite proporciones, agrupa las piezas que se moverán juntas y conserva los textos editables.

**En el editor** comprueba los atajos visibles. En la versión de referencia `R` dibuja rectángulos, `O` elipses, `D` rombos, `L` polilíneas, `P` trazo libre y `T` texto. Usa `V` para seleccionar. Ajusta trazo, relleno, opacidad y orden por selección. Para conectar formas con significado usa [diagrama](diagram.md).

**En un archivo nuevo** prepara una escena JSON de intercambio v2. Usa coordenadas de escena, identificadores únicos, dimensiones positivas y semillas enteras estables. El orden de `elements` sitúa el fondo antes del motivo. El [faro](../../examples/faro.nextdraw) muestra cómo sacar siluetas de formas superpuestas sin convertirlas en una imagen. Consulta solo unos elementos para empezar.

```json
{
  "type":"excalidraw","version":2,
  "elements":[
    {"id":"cielo","type":"rectangle","x":0,"y":0,"width":480,"height":320,"seed":1,"strokeColor":"transparent","backgroundColor":"#172b4d","fillStyle":"solid","roughness":0},
    {"id":"luna","type":"ellipse","x":288,"y":54,"width":108,"height":108,"seed":2,"strokeColor":"transparent","backgroundColor":"#fff1c6","fillStyle":"solid","roughness":0}
  ]
}
```

Para varias piezas relacionadas comparte `groupIds`. Para un título usa `type="text"` con `text`, `fontSize`, `fontFamily`, `lineHeight`, caja y `strokeColor`. Evita dibujos que dependan de una fuente no disponible. Para una serie de vistas usa el [ejemplo con marcos](../../examples/relato.nextdraw).

Abre con [scene](../runtime.md) o Abrir en NextDraw. Contrasta contorno, profundidad y contraste en la vista real. Las intersecciones intencionales de cielo, horizonte y silueta pueden aparecer como solapamientos. No separes todas las capas por sistema. Comprueba que cada grupo siga editable al [reabrir](../delivery.md).
