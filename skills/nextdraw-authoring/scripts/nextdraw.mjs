// Adaptador local del paquete web de NextDraw. Sin navegador, descargas ni dependencias.
// Sólo abre sesiones privadas en memoria. Cada destino explícito ha de ser nuevo.
import { preview } from './preview.mjs';
import { readFileSync, writeFileSync, lstatSync, existsSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { parseArgs, isDeepStrictEqual } from 'node:util';
import { createHash } from 'node:crypto';

const usage = 'NEXTDRAW_DIR=/ruta/web node scripts/nextdraw.mjs probe | (scene|compose|deck) ENTRADA [--base DOC] [--out NUEVO.nextdraw] [--svg ORIGINAL.svg] [--preview VISTA.svg] [--orbit] [--resize JSON]';
const sha = data => createHash('sha256').update(data).digest('hex');
const read = file => readFileSync(file, 'utf8');
const ensure = (ok, message) => { if (!ok) throw Error(message); };

async function runtime(dir) {
  ensure(dir, 'Falta NEXTDRAW_DIR. Consulta references/runtime.md.');
  const url = file => pathToFileURL(join(dir, file)).href;
  const wasm = await import(url('pkg/nextdraw_wasm.js'));
  wasm.initSync({module: readFileSync(join(dir, 'pkg/nextdraw_wasm_bg.wasm'))});
  const pen = join(dir, 'client/pen.mjs');
  const methods = ['loadJsonWithReport', 'toJson', 'semanticSnapshot', 'composePreview',
    'compose', 'setArrowFocus', 'resize', 'documentRevision', 'deckPreview', 'deck', 'reviewGeometry', 'exportSvg', 'exportPlan'];
  const available = methods.filter(m => typeof wasm.Session.prototype[m] === 'function')
    .map(m => 'wasm.' + m);
  if (existsSync(pen) && existsSync(join(dir, 'client/vocabulary.mjs'))) available.push('client.pen');
  return {Session: wasm.Session, pen: url('client/pen.mjs'), available, build: wasm.build_id?.()};
}

function load(session, data) {
  const report = JSON.parse(session.loadJsonWithReport(data));
  ensure(report.outcomes?.length === 0, 'Revisar importación antes de guardar: ' +
    JSON.stringify(report.outcomes?.slice(0, 3)));
}

function apply(session, mode, text) {
  const run = name => {
    const result = JSON.parse(session[name](text));
    ensure(result.status !== 'refused', result.reason + ' ' + JSON.stringify(result.detail));
    return result;
  };
  const revision = session.documentRevision();
  const plan = run(mode + 'Preview');
  ensure(session.documentRevision() === revision, 'La vista previa cambió la revisión');
  const result = run(mode); // Sesión desechable. Nunca toca el fichero de entrada.
  const key = mode === 'deck' ? 'slides' : 'nodes';
  ensure(result[key]?.length && isDeepStrictEqual(plan[key], result[key]),
    'El resultado difiere del plan');
  return result;
}

function resize(session, answer, boxes) {
  ensure(!answer.replayed, 'No redimensionar una repetición');
  const ids = new Set(answer.nodes.map(node => node.id));
  for (const raw of boxes) {
    const box = JSON.parse(raw);
    ensure(Array.isArray(box) && box.length === 5 && ids.has(box[0]) &&
      box.slice(1).every(Number.isFinite) && box[3] > 0 && box[4] > 0,
      'Se espera [id de nodo nuevo,x,y,ancho,alto]');
    session.resize(...box);
  }
}

function orbit(session, answer) {
  // Conserva los dos destinos. Sólo ajusta las flechas de la nueva operación.
  ensure(!answer.replayed, 'No cambiar anclajes en una repetición');
  const ids = new Set(answer.arrows);
  for (const e of JSON.parse(session.semanticSnapshot()).elements) {
    if (!ids.has(e.id)) continue;
    for (const end of ['start','end']) session.setArrowFocus(e.id, end, 0, 8, 'orbit', e.bindings[end]);
  }
}

function checkProduct(mode, spec, answer, elements) {
  const byId = new Map(elements.map(e => [e.id, e]));
  ensure(elements.length > 0 && byId.size === elements.length, 'Escena vacía o con IDs repetidos');
  if (mode === 'scene') return;
  if (mode === 'deck') {
    ensure(answer.schema === 'nd/deck/v1' &&
      isDeepStrictEqual(answer.slides.map(s => s.key), spec.slides.map(s => s.key)),
      'El orden de diapositivas ha cambiado');
    const order = elements.filter(e => e.kind === 'frame').map(e => e.id);
    ensure(isDeepStrictEqual(order, answer.slides.map(s => s.frameId)), 'Revisar el orden de los marcos');
    for (const slide of answer.slides) {
      const ids = [slide.titleId, slide.subtitleId, slide.figureId,
        ...slide.options.flatMap(o => [o.cardId, o.labelId])].filter(Boolean);
      ensure(ids.every(id => byId.get(id)?.frame === slide.frameId), 'Marco incompleto: ' + slide.key);
    }
    return;
  }
  const sameText = (element, label) => !label ||
    element?.label?.text?.replace(/\s/g, '') === label.replace(/\s/g, '');
  const ids = new Map(answer.nodes.map(n => [n.key, n.id]));
  for (const node of spec.nodes) {
    const element = byId.get(ids.get(node.key));
    ensure(element?.kind === (node.kind ?? 'rectangle') && sameText(element, node.label),
      'Revisar nodo o etiqueta: ' + node.key);
  }
  for (const [i, edge] of (spec.connections ?? []).entries()) {
    const arrow = byId.get(answer.arrows[i]);
    ensure(arrow?.kind === 'arrow' && sameText(arrow, edge.label) && arrow.bindings.start === (edge.sourceId ?? ids.get(edge.sourceKey))
      && arrow.bindings.end === (edge.targetId ?? ids.get(edge.targetKey)), 'Revisar conexión ' + i);
  }
}

async function main() {
  const { positionals, values } = parseArgs({allowPositionals:true, options:{
    resize:{type:'string',multiple:true}, orbit:{type:'boolean'}, preview:{type:'string'}, out:{type:'string'}, svg:{type:'string'}, base:{type:'string'}, help:{type:'boolean'}
  }});
  if (values.help) return {usage};
  const [mode, input] = positionals;
  if (mode === 'probe') {
    ensure(positionals.length === 1 && !Object.keys(values).length, usage);
    const {available, build} = await runtime(process.env.NEXTDRAW_DIR);
    return {schema_version:1, build, available};
  }
  ensure(['scene','compose','deck'].includes(mode) && positionals.length === 2, usage);
  ensure(values.base === undefined || (mode === 'compose' && values.base), '--base solo para compose');
  ensure(!(values.orbit || values.resize) || mode === 'compose', '--orbit y --resize solo para compose');
  ensure(!values.preview || !values.svg || resolve(values.svg) !== resolve(values.preview),
    'Usa destinos distintos para el SVG original y la vista');
  for (const [file, ext] of [[values.out,'.nextdraw'], [values.svg,'.svg'],[values.preview,'.svg']]) {
    if (file === undefined) continue;
    ensure(file.endsWith(ext) && !lstatSync(file, {throwIfNoEntry:false}),
      'Se necesita una ruta nueva con extensión ' + ext);
  }
  const {Session, pen, build} = await runtime(process.env.NEXTDRAW_DIR);
  const text = read(input);
  const base = values.base ? read(values.base) : '{"type":"excalidraw","version":2,"elements":[]}';
  const work = new Session(), reopened = new Session();
  try {
    load(work, mode === 'scene' ? text : base);
    const answer = mode === 'scene' ? null : apply(work, mode, text);
    if (values.resize) resize(work, answer, values.resize);
    if (values.orbit) orbit(work, answer);
    const data = work.toJson();
    load(reopened, data);
    const elements = JSON.parse(reopened.semanticSnapshot()).elements;
    ensure(isDeepStrictEqual(JSON.parse(work.semanticSnapshot()).elements, elements),
      'La reapertura cambió la escena');
    checkProduct(mode, JSON.parse(text), answer, elements);
    const kinds = {};
    for (const e of elements) kinds[e.kind] = (kinds[e.kind] ?? 0) + 1;
    const review = reopened.reviewGeometry && JSON.parse(reopened.reviewGeometry('{}'));
    const result = {build, mode, reopened:true, kinds, geometry:review && {
      count:review.findings.length, capped:review.capped, sample:review.findings.slice(0,3)
    }, files:[]};
    const outputs = [];
    if (values.out) outputs.push([values.out, data]);
    if (values.svg || values.preview) {
      const {penJson} = await import(pen);
      const svg = reopened.exportSvg(penJson(), null, '#ffffff', null);
      ensure(svg.includes('<svg') && svg.includes('</svg>'), 'SVG vacío');
      if (values.svg) outputs.push([values.svg, svg]);
      if (values.preview) outputs.push([values.preview, preview(svg, elements)]);
    }
    for (const [file, bytes] of outputs) {
      writeFileSync(file, bytes, {flag:'wx'});
      result.files.push({path:resolve(file), sha256:sha(bytes)});
    }
    return result;
  } finally { work.free(); reopened.free(); }
}
main().then(result => console.log(JSON.stringify(result))).catch(error => {
  console.error(JSON.stringify({error:error.message ?? String(error)}));
  process.exitCode = 1;
});
