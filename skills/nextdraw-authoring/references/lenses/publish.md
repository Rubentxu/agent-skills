# Publicar un documento o reutilizar un marco

Trabaja desde la carpeta de la skill con el [motor](../runtime.md) preparado. Para una presentación nueva con tarjetas o tablas parte de un [guion](layout.md). Para una presentación ya editada publica su copia `.nextdraw`. Regenerar desde el guion perdería los retoques manuales. Estas operaciones son locales y dejan intacta la entrada.

## Un marco editable

Usa el ID del marco, distinto de su nombre visible. Si lo desconoces, consulta `scene DOC --inspect` y busca las entradas de tipo `frame`. Para ver solo una imagen basta con `scene DOC --frame ID --preview vista.svg`.

```sh
node scripts/nextdraw.mjs extract examples/relato.nextdraw --frame periodo --out periodo.nextdraw --preview periodo.svg
```

`extract` traslada el marco al origen y conserva sus objetos, grupos y conexiones internas. Reabre antes de escribir en un destino nuevo. Si un vínculo o grupo se extiende fuera del marco, conserva el documento completo y comunica el ID conflictivo.

## Una publicación por lotes

```sh
node scripts/nextdraw.mjs publish examples/presentacion.json --dest tirada-1 --png --pdf
node scripts/nextdraw.mjs publish tirada-1/deck.nextdraw --regions tirada-1/regions.json --previous tirada-1 --dest tirada-2 --png --pdf
```

La carpeta de destino tiene que ser nueva y su directorio padre debe existir. Si falla la publicación se retira la carpeta creada por esa ejecución. Para SVG y editables omite `--png` y `--pdf`. Los dos requieren Inkscape 1.x y el segundo también `pdfunite` de Poppler. El PDF se compone con las páginas completas, en orden de marcos. La resolución de cada PNG corresponde al marco o al recorte. Rigen los [límites de la vista estática](review.md).

| Salida | Qué verificar |
|---|---|
| `deck.nextdraw` | Copia reabierta, con hasta cuatro marcos por fila. Conserva el original para la distribución inicial del lienzo |
| `slides/01.nextdraw` y `slides/01.svg` | Una pareja por marco. El nombre numérico sigue el orden en el documento |
| `figures/02.nextdraw` y `figures/02.svg` | Solo las figuras solicitadas. Mantienen el número de la diapositiva, incluso si se omite la portada |
| `*.png`, `slides/*.pdf` y `presentation.pdf` | Vistas opcionales. Comprueba los textos, las flechas y la legibilidad al tamaño final |
| `regions.json` | Receta editable para volver a publicar los recortes y el énfasis tras cambiar el dibujo |
| `manifest.json` | Marco, rutas relativas sin extensión, SHA-256, geometría, ajustes visuales y derivados reutilizados |

Lee primero el resumen. `geometry` suma las revisiones por diapositiva. Los fondos declarados separan contenciones intencionales de incidencias pendientes. `capped` o `unsupported` dejan cobertura incompleta, incluso con `actionable: 0`. Para una alerta abre solo el marco afectado y aplica la [revisión por ID](review.md).

`--previous` solo admite una salida local propia de confianza. Se vuelven a verificar los editables y a generar los SVG. Para cada marco se pueden reutilizar PNG y páginas PDF cuando coinciden el ID, la vista, el motor, la versión del visor, la huella tipográfica y el hash de la copia. Sin Fontconfig se renderiza de nuevo. Tras cambiar fuentes, configuración o equipo, omite `--previous`.

## Seleccionar una figura sin cabecera

Con un guion se generan las regiones. Para un `.nextdraw` existente puedes pasar `--regions regiones.json`. El mapa usa IDs reales, nunca números de página. Este ejemplo extrae la figura de la segunda lámina de [presentacion.json](../../examples/presentacion.json) ya publicada.

```json
{
  "recorrido__frame": {
    "backgroundId": "recorrido__paper",
    "body": [40, 224, 1560, 760],
    "omitGroups": ["recorrido__group-heading", "recorrido__group-footer"],
    "bold": ["recorrido__title-0"]
  }
}
```

- `body` indica izquierda, arriba, derecha y abajo relativos al marco. Usa `omitGroups` con grupos completos que deban quedar fuera. El recorte falla si deja objetos a medias o vínculos sin destino. Si falta `body` solo se produce la lámina completa.
- `backgroundId` identifica un rectángulo de fondo que coincide con el marco. Se ajusta al recorte. Decláralo solo si queda detrás del contenido.
- `bold` marca IDs de texto para proyección. La negrita y las correcciones de posición de [vista previa](review.md) afectan a SVG, PNG y PDF. El editable conserva los estilos del motor. Para comparar con el exportador literal usa `scene DOC --svg original.svg`.

El lote admite 1–64 marcos estáticos independientes en Excalidraw v2, hasta 32 MiB de documento y 2 MiB de regiones. Para material con imágenes, movimiento, grupos entre marcos o metadatos especiales conserva el original. No aplanes el documento ni elimines elementos para forzar la publicación.
