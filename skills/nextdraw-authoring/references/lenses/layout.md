# De un guion a diapositivas y figuras editables

Para presentar una idea y reutilizar el diagrama en un informe, adapta [presentacion.json](../../examples/presentacion.json). Conserva el guion para volver a generar los marcos. Si necesitas la receta de presentación nativa de NextDraw, consulta [deck](deck.md). Para posiciones libres y tamaños exactos, usa [escenas](precision.md).

## Primera publicación

Desde la carpeta de la skill, comprueba el [motor local](../runtime.md). La maqueta necesita Python 3 con Pillow 8 o posterior y Liberation Sans. Indica `--font-dir DIR` si la búsqueda en las carpetas estándar de Linux falla. El directorio debe contener `LiberationSans-Regular.ttf` y `LiberationSans-Bold.ttf`. Elige siempre una carpeta de destino nueva.

```sh
node scripts/nextdraw.mjs publish examples/presentacion.json --dest salida-01
```

Para explicar un proceso basta con una diapositiva. Este guion completo produce dos tarjetas enlazadas.

```json
{
  "slides": [{
    "id": "flujo",
    "kind": "cards",
    "title": "Cómo se tramita una consulta",
    "cards": [
      {"id": "entrada", "title": "Registrar", "body": "Guardar la pregunta."},
      {"id": "salida", "title": "Responder", "body": "Explicar la solución."}
    ],
    "connections": [["entrada", "salida"]]
  }]
}
```

## Qué admite el guion

Usa un archivo JSON UTF-8 de hasta 2 MiB con una lista `slides` de 1 a 64 elementos. Cada diapositiva requiere `id`, `kind` y `title`. Empieza cada ID con una letra minúscula ASCII y usa solo letras minúsculas ASCII, números y guiones, hasta 32 caracteres. Los IDs de diapositiva son únicos en el guion y los de tarjeta en su diapositiva.

| `kind` | Contenido |
| --- | --- |
| `cover` | El título y la entradilla ocupan el centro de la portada. |
| `cards` | De 1 a 9 objetos en `cards`, cada uno con `id`, `title` y opcionalmente `body`. `columns` elige de 1 a 3 columnas, con un máximo de 3 filas. Por defecto aprovecha hasta 3 columnas. |
| `table` | `headers` contiene de 2 a 5 encabezados. `rows` contiene de 1 a 5 filas con tantos textos como encabezados. |
| `rows` | `rows` contiene de 1 a 5 pares de textos. Por ejemplo, `[["Síntoma", "Qué observa el usuario"], ["Causa", "Por qué sucede"]]`. |

- Añade `section` para el nombre de la sección, `lead` para la entradilla y `footer` para la conclusión. Todos son opcionales. `margin` fija el margen lateral en unidades enteras de 56 a 140, por defecto 76. El fondo `background` admite `navy` (por defecto en portada), `paper` (resto) o `white`.
- En `cards`, `connections` admite hasta 32 pares dirigidos de IDs distintos de esa diapositiva sin repetir el mismo par. Ordena las tarjetas por filas para acercar origen y destino. Comprueba visualmente los cruces y las puntas aunque los vínculos sean correctos.
- Cada texto admite de 1 a 4096 caracteres y debe caber en el espacio disponible. Los saltos `\n` se respetan, los espacios sucesivos se reducen a uno y las líneas largas se ajustan por palabras. Para evitar cortes, un exceso de ancho o alto detiene la generación e indica la zona y las medidas. Acorta la palabra, reduce columnas o reparte el contenido. Puedes comprobar solo la maqueta con `python3 -I scripts/layout.py guion.json > /dev/null` en sistemas Unix.

## Revisar y volver a generar

Cada marco mide 1600 × 900. Las líneas son textos independientes con ancla superior izquierda y `fontFamily:9`. El centrado se calcula por posición. La negrita se reserva para las vistas derivadas. Instala la misma fuente en el visor y en el entorno de renderizado, ya que `--font-dir` solo guía la medición. [Revisa la vista y los elementos por ID](review.md) antes de entregar.

```sh
node scripts/nextdraw.mjs publish guion.json --dest salida-02 --png --pdf
node scripts/nextdraw.mjs publish guion.json --dest salida-03 --png --pdf --previous salida-02
```

`--png` y `--pdf` requieren Inkscape 1.x. El PDF combinado requiere además `pdfunite` de Poppler. Conserva los IDs entre versiones para que `--previous` pueda reutilizar imágenes y páginas PDF verificadas de tu publicación local anterior. Consulta `manifest.json` para comprobar los ficheros reutilizados. Si editaste el dibujo a mano, guarda esa copia aparte antes de regenerar desde el guion.

[Publicar por marcos](publish.md)
