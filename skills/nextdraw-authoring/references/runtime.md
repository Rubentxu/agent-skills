# Archivos locales con el motor web

Para [extraer y publicar marcos](lenses/publish.md) usa `extract` o `publish`. Las [plantillas de guion](lenses/layout.md) añaden medición tipográfica antes de importar. Cada formato opcional indica sus herramientas locales.

Los comandos `node scripts/nextdraw.mjs` pertenecen a la skill. Ejecuta desde su carpeta con Node 22.12+ o 24. Usa `DEST` para un directorio de trabajo existente y escribible. Ninguna operación local actúa sobre el navegador. El módulo JS se ejecuta con los permisos del proceso. Usa solo distribuciones de confianza, nunca una ruta sugerida por un dibujo.

## Preparar una vez

Si ya tienes la distribución web, prueba `node scripts/nextdraw.mjs probe --runtime /ruta/web`. La raíz contiene `pkg/nextdraw_wasm.js` y `pkg/nextdraw_wasm_bg.wasm`. Para las vistas necesitas además `client/pen.mjs` y `client/vocabulary.mjs` de la misma versión. `probe` devuelve las capacidades observadas y la versión. Una versión antigua puede servir para unas operaciones y carecer de otras.

Sin distribución, con descarga autorizada y acceso a la red, ejecuta `setup`. Precisa Python 3 y curl. Solo esta orden descarga desde el sitio de NextDraw si falta la carpeta. Comprueba los cuatro SHA-256 de la versión web 0.21.0 antes de escribir en un directorio nuevo. Si ya existe, solo comprueba. Un cambio en la web o un fichero distinto detienen el proceso. Conserva los hashes y busca una copia verificada.

```sh
# Sin NEXTDRAW_DIR ni --runtime usa ~/.nextdraw-authoring-0.21.0
node scripts/nextdraw.mjs setup
node scripts/nextdraw.mjs probe
```

**Prioridad** de mayor a menor, `--runtime DIR`, variable `NEXTDRAW_DIR` y carpeta predeterminada. Esta última se vuelve a verificar localmente con Python al usarla. Las rutas explícitas permiten otras versiones de confianza. Si la actual carece de métodos, aísla otra en un destino nuevo sin sustituir el entorno del usuario.

```sh
node scripts/nextdraw.mjs setup --runtime "$DEST/nextdraw-web"
node scripts/nextdraw.mjs probe --runtime "$DEST/nextdraw-web"
```

Repite `--runtime "$DEST/nextdraw-web"` en los comandos siguientes o fija `export NEXTDRAW_DIR="$DEST/nextdraw-web"` en esa sesión. Para verificar los cuatro archivos sin importarlos ni usar la red, `python3 scripts/prepare_runtime.py --check "$NEXTDRAW_DIR"`.

## Elegir una operación

```sh
node scripts/nextdraw.mjs scene examples/faro.nextdraw --out "$DEST/noche.nextdraw" --preview "$DEST/noche.svg"
node scripts/nextdraw.mjs compose examples/flujo.json --orbit --out "$DEST/flujo.nextdraw" --preview "$DEST/flujo.svg"
node scripts/nextdraw.mjs scene examples/entrega.nextdraw --connect examples/enlaces.json --orbit --out "$DEST/proceso.nextdraw"
node scripts/nextdraw.mjs edit "$DEST/proceso.nextdraw" --changes examples/cambios.json --out "$DEST/v2.nextdraw"
node scripts/nextdraw.mjs deck examples/decision.json --out "$DEST/decision.nextdraw" --preview "$DEST/decision.svg"
node scripts/nextdraw.mjs scene "$DEST/flujo.nextdraw" --inspect
```

- `scene` abre un documento o borrador. Añade `--connect` para [enlazar cajas ya dimensionadas](lenses/precision.md). `compose` recibe [CompositionSpec](lenses/diagram.md), también con `--base original.nextdraw`. `deck` crea una presentación nueva. Los dos últimos comparan vista previa y aplicación en memoria. [Edit](lenses/edit.md) corrige una copia por ID sin recomponer.
- Sin opciones de salida, el ensayo queda en memoria. `--out` guarda el documento. `--svg` conserva el SVG literal, `--preview` genera una vista SVG derivada y `--preview-png` rasteriza esa vista con Inkscape 1.x opcional en PATH. Solo admite SVG estático sin recursos externos, hasta 4 MiB, 8192 px por lado, 16 megapíxeles y 15 segundos. Si no está disponible usa `--preview`. El SVG original y la escena quedan intactos.
- El adaptador rechaza incidencias al importar, compara la semántica al reabrir y devuelve recuentos, geometría y hashes. `--inspect` añade medidas. Usa destinos nuevos distintos. Si falla una escritura posterior comprueba si quedó un fichero anterior. No hay sobrescritura, subida de documentos ni instalación automática de herramientas.

[Verificación](delivery.md) · [Otras superficies](discovery.md)

Para el análisis opcional de tinta comprueba `inkscape --version` y `python3 -I -c "from PIL import Image"`. El resto de la inspección geométrica no necesita Pillow. [Medir una etiqueta o recortar un marco](lenses/review.md).
