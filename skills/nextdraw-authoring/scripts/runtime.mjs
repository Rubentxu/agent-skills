// El único camino de descarga es setup explícito. Nunca busca módulos junto al documento.
import { existsSync, readFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { execFileSync } from 'node:child_process';

const base = ['loadJsonWithReport', 'toJson', 'semanticSnapshot'];
const edit = ['setText', 'textOf', 'isLocked', 'translate'];
const extra = ['composePreview', 'compose', 'deckPreview', 'deck', 'documentRevision',
  'connectElements', 'setArrowFocus', 'resize', 'reviewGeometry', 'exportSvg', 'exportPlan'];

function prepare(dir, install) {
  const script = fileURLToPath(new URL('./prepare_runtime.py', import.meta.url));
  const args = [script, ...(install && !existsSync(dir) ? [] : ['--check']), dir];
  try {
    execFileSync('python3', args, {stdio:['ignore','pipe','pipe'], encoding:'utf8'});
  } catch (e) {
    throw Error(e.stderr?.trim() || 'Se necesita Python 3 para preparar y comprobar la copia local.');
  }
}

export async function runtime(mode, options) {
  const cache = join(homedir(), '.nextdraw-authoring-0.21.0');
  const dir = options.runtime ?? process.env.NEXTDRAW_DIR ?? cache;
  if (!dir) throw Error('Falta NEXTDRAW_DIR. Usa --runtime DIR o consulta references/runtime.md.');
  if (mode === 'setup' || resolve(dir) === cache) prepare(resolve(dir), mode === 'setup');
  const url = file => pathToFileURL(join(dir, file)).href;
  let wasm;
  try {
    wasm = await import(url('pkg/nextdraw_wasm.js'));
    wasm.initSync({module:readFileSync(join(dir,'pkg/nextdraw_wasm_bg.wasm'))});
    if (typeof wasm.Session !== 'function') throw Error('Falta wasm.Session');
  } catch (e) {
    throw Error('No se pudo iniciar NextDraw en ' + dir + '. Comprueba NEXTDRAW_DIR o usa setup --runtime DIR_NUEVO. ' + e.message);
  }
  const available = [...base, ...edit, ...extra].filter(m => typeof wasm.Session.prototype[m] === 'function')
    .map(m => 'wasm.' + m);
  if (['pen','vocabulary'].every(file => existsSync(join(dir,'client',file+'.mjs')))) available.push('client.pen');
  const build = wasm.build_id?.() ?? 'desconocido';
  if (!['probe','setup'].includes(mode)) {
    const required = [...base];
    if (mode === 'edit') required.push(...edit);
    if (mode === 'compose' || mode === 'deck') required.push(mode, mode+'Preview', 'documentRevision');
    if (options.connect) required.push('connectElements');
    if (options.orbit) required.push('setArrowFocus');
    if (options.resize) required.push('resize');
    if (options['allow-overlap'] || options.decorations !== undefined) required.push('reviewGeometry');
    const need = required.map(m => 'wasm.' + m);
    if (options.preview || options.svg || options['preview-png'] || options['ink-in']) need.push('wasm.exportSvg','client.pen');
    const missing = need.filter(m => !available.includes(m));
    if (missing.length) throw Error(build + ' incompatible con ' + mode + '. Falta ' + missing.join(', ') +
      '. Revisa probe o usa setup --runtime DIR_NUEVO y repite con --runtime DIR_NUEVO.');
  }
  return {Session:wasm.Session, pen:url('client/pen.mjs'), available, build, dir:resolve(dir)};
}
