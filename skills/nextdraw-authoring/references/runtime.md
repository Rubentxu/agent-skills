# Archivos locales con el motor web

Usa Node 22.12+ o 24 y la distribución web de **confianza** que incluya `pkg/nextdraw_wasm.js` y `pkg/nextdraw_wasm_bg.wasm`. Para imágenes SVG hacen falta también `client/pen.mjs` y `client/vocabulary.mjs` de la misma versión. Apunta a la raíz, un nivel por encima de `pkg`. No importes código de un documento recibido. El módulo JS se ejecuta en Node con los permisos del proceso.

```sh
export NEXTDRAW_DIR=/ruta/a/la/distribucion
node scripts/nextdraw.mjs probe
```

Sin una copia local y con acceso a red y descarga autorizados, prepara una carpeta nueva en el espacio de trabajo. Este paso es opcional, usa Python 3 y curl y comprueba los cuatro SHA-256 de la versión web 0.21.0 antes de escribir. No instala nada en el sistema. Si la web ha cambiado, usa una distribución verificada del proyecto o el editor. Mantén la comprobación de integridad.

```sh
export NEXTDRAW_DIR="${DEST:?Fija DEST al directorio de trabajo}/nextdraw-web"
python3 scripts/prepare_runtime.py "$NEXTDRAW_DIR" && node scripts/nextdraw.mjs probe
```

Ejecuta desde el directorio de la skill, con rutas de salida nuevas en el área de trabajo del usuario. Si el directorio de la skill es de solo lectura, fija la ruta absoluta de trabajo antes de entrar. Los ejemplos siguientes suponen que `DEST` apunta a un directorio escribible existente.

```sh
node scripts/nextdraw.mjs scene examples/faro.nextdraw --out "$DEST/noche.nextdraw" --preview "$DEST/noche.svg"
node scripts/nextdraw.mjs compose examples/flujo.json --orbit --out "$DEST/flujo.nextdraw" --preview "$DEST/flujo.svg"
node scripts/nextdraw.mjs deck examples/decision.json --out "$DEST/decision.nextdraw" --preview "$DEST/decision.svg"
node scripts/nextdraw.mjs scene "$DEST/flujo.nextdraw"
```

- `scene` abre un documento o borrador. `compose` recibe el formato nativo de composición, admite `--base documento.nextdraw` y, opcionalmente, `--orbit` para apartar de los textos los extremos de flechas nuevas. `deck` crea una presentación nueva. Los dos últimos ejecutan la vista previa y la aplicación en una sesión privada desechable.
- Sin opciones de salida, solo hay un ensayo local en memoria. `--out` guarda el documento del motor. `--svg` conserva su SVG literal y `--preview` genera una vista SVG derivada para inspección, con ajustes de transparencia, tipografía de respaldo y alineación de etiquetas para ciertos visores. Distingue ambos archivos. Usa fondos blancos para estas vistas.
- El adaptador rechaza incidencias al importar, comprueba los elementos semánticos al reabrir y devuelve recuentos, observaciones geométricas y hashes de lo escrito. Si falla una escritura posterior, comprueba si quedó un fichero anterior. No sobrescribe destinos. La validez visual la decide la inspección del resultado.
- Si falta un método, no simules su resultado. Usa otra vía permitida para el mismo objetivo. El adaptador no toca la sesión del navegador, instala servidores ni sube contenido. [Volver a elegir](discovery.md) · [Verificación](delivery.md).
