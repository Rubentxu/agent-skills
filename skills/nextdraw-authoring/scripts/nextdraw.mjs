// Adaptador local de NextDraw. Sesiones privadas y destinos nuevos.
import { readFileSync, writeFileSync, lstatSync } from 'node:fs';
import { resolve } from 'node:path';
import { parseArgs, isDeepStrictEqual } from 'node:util';
import { createHash } from 'node:crypto';
import { runtime } from './runtime.mjs';
import { preview } from './preview.mjs';
import { viewport } from './viewport.mjs';
import { measureInk } from './ink.mjs';
import { png } from './png.mjs';
import { edit } from './edit.mjs';
import { connect } from './connect.mjs';
import { inspect } from './inspect.mjs';
import { preflight, checkComposition, explainCompose } from './compose-check.mjs';

const usage = 'node scripts/nextdraw.mjs [--runtime DIR] setup | probe | (scene DOC [--connect ENLACES.json] | compose SPEC [--base DOC] [--resize JSON] | deck SPEC | edit DOC --changes CAMBIOS.json) [--orbit] [--inspect | --inspect-id ID] [--allow-overlap JSON] [--decorations FILE.json] [--ink-in BOX_ID] [--out NUEVO.nextdraw] [--svg ORIGINAL.svg] [--preview VISTA.svg] [--preview-png VISTA.png] [--frame ID] [--max-width PX]';
const sha = data => createHash('sha256').update(data).digest('hex');
const read = file => readFileSync(file, 'utf8');
const ensure = (ok, message) => { if (!ok) throw Error(message); };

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

function checkAdjustments(v, answer, elements, reopened, warnings) {
  if (v.orbit) {
    const byId = new Map(JSON.parse(reopened.toJson()).elements.map(e => [e.id, e]));
    for (const id of answer.arrows) {
      const arrow = byId.get(id);
      for (const end of ['startBinding','endBinding']) {
        ensure(arrow?.[end]?.mode === 'orbit', 'Revisar --orbit en ' + id + ' ' + end);
      }
    }
  }
  if (v.resize) {
    const bounds = new Map(elements.map(e => [e.id, e.bounds]));
    for (const raw of v.resize) {
      const [id, , , width, height] = JSON.parse(raw);
      const b = bounds.get(id);
      if (b && (b.width !== width || b.height !== height)) {
        warnings.push(id + ' mide ' + b.width + ' × ' + b.height + ' tras --resize. Revisa --inspect-id ' + id);
      }
    }
  }
}

function checkProduct(mode, spec, answer, elements) {
  const byId = new Map(elements.map(e => [e.id, e]));
  ensure(elements.length > 0 && byId.size === elements.length, 'Escena vacía o con IDs repetidos');
  if (mode !== 'deck') return;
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
}

function argumentsForRun() {
  const string = {type:'string'}, flag = {type:'boolean'}, list = {...string,multiple:true};
  const { positionals, values:v } = parseArgs({allowPositionals:true, options:{
    resize:list, orbit:flag, preview:string, out:string, svg:string, base:string, help:flag,
    frame:string, 'max-width':string, 'ink-in':string, decorations:string,
    inspect:flag, 'inspect-id':list, 'allow-overlap':list, 'preview-png':string, changes:string, runtime:string, connect:string
  }});
  const [mode, input] = positionals;
  if (v.help) return {mode:'help'};
  ensure(Object.values(v).every(Boolean), 'Falta el valor de una opción');
  if (['setup','probe'].includes(mode)) {
    ensure(positionals.length === 1 && Object.keys(v).every(k => k === 'runtime'), usage);
  } else {
    ensure(['scene','compose','deck','edit'].includes(mode) && positionals.length === 2, usage);
    ensure(!(v.base || v.resize) || mode === 'compose', '--base y --resize solo para compose');
    ensure(!v.connect || mode === 'scene', '--connect solo para scene');
    ensure(!v.orbit || mode === 'compose' || v.connect, '--orbit requiere compose o scene --connect');
    ensure(!(v.inspect && v['inspect-id']), 'Usa --inspect o --inspect-id ID');
    ensure(!!v.changes === (mode === 'edit'), 'Usa edit DOC --changes CAMBIOS.json');
    ensure(!(v.frame || v['max-width']) || v.preview || v['preview-png'],
      '--frame y --max-width requieren --preview o --preview-png. --svg conserva el original.');
    ensure(!v['ink-in'] || v['inspect-id']?.length === 1,
      '--ink-in requiere un solo --inspect-id de texto');
    const destinations = new Set();
    for (const [file, ext] of [[v.out,'.nextdraw'], [v.svg,'.svg'], [v.preview,'.svg'], [v['preview-png'],'.png']]) {
      if (file === undefined) continue;
      ensure(file.endsWith(ext) && !destinations.has(resolve(file)) && !lstatSync(file, {throwIfNoEntry:false}),
        'Se necesita una ruta nueva y distinta con extensión ' + ext);
      destinations.add(resolve(file));
    }
  }
  return {mode, input, v};
}

async function save(session, pen, elements, data, v) {
  const outputs = [], files = [], receipt = {files};
  if (v.out) outputs.push([v.out, data]);
  if (v.svg || v.preview || v['preview-png'] || v['ink-in']) {
    const {penJson} = await import(pen);
    const svg = session.exportSvg(penJson(), null, '#ffffff', null);
    ensure(svg.includes('<svg') && svg.includes('</svg>'), 'SVG vacío');
    if (v.svg) outputs.push([v.svg, svg]);
    if (v.preview || v['preview-png'] || v['ink-in']) {
      const stats = {};
      const area = viewport(svg, elements, {frame:v.frame, maxWidth:v['max-width']});
      const view = preview(area, elements, stats);
      if (stats.freeBaselines) receipt.previewAdjustments = stats;
      if (v['ink-in']) {
        const [id] = v['inspect-id'];
        if (v.frame) ensure(elements.find(e => e.id === id)?.frame === v.frame,
          'El texto medido debe pertenecer al marco solicitado.');
        // El viewBox preserva coordenadas de escena. La muestra mantiene escala 1.
        receipt.ink = measureInk(view, elements, id, v['ink-in']);
      }
      if (v.preview) outputs.push([v.preview, view]);
      if (v['preview-png']) {
        try { outputs.push([v['preview-png'], png(view)]); }
        catch (error) {
          if (error.message.includes('megapíxeles')) {
            error.review = 'oversize-preview';
            error.message += ' Prueba --max-width 1200 o --frame ID.';
          }
          throw error;
        }
      }
    }
  }
  for (const [file, bytes] of outputs) {
    writeFileSync(file, bytes, {flag:'wx'});
    files.push({path:resolve(file), sha256:sha(bytes)});
  }
  return receipt;
}

async function main() {
  const {mode, input, v} = argumentsForRun();
  if (mode === 'help') return {usage};
  if (mode === 'probe' || mode === 'setup') {
    const {available, build, dir} = await runtime(mode, v);
    return {schema_version:1, build, available, ...(mode === 'setup' && {dir})};
  }
  const text = read(input);
  const spec = ['compose','deck'].includes(mode) ? JSON.parse(text) : null;
  const warnings = mode === 'compose' ? preflight(spec) : [];
  const connections = v.connect && JSON.parse(read(v.connect));
  const changes = v.changes && JSON.parse(read(v.changes));
  const {Session, pen, build} = await runtime(mode, v);
  const base = v.base ? read(v.base) : '{"type":"excalidraw","version":2,"elements":[]}';
  const work = new Session(), reopened = new Session();
  try {
    load(work, ['compose','deck'].includes(mode) ? base : text);
    let answer;
    if (mode === 'edit') answer = edit(work, changes);
    else if (v.connect) answer = connect(work, connections);
    else if (mode === 'deck') answer = apply(work, mode, text);
    else if (mode === 'compose') {
      try { answer = apply(work, mode, text); }
      catch (error) { throw explainCompose(error, spec, work); }
    }
    if (v.resize) resize(work, answer, v.resize);
    if (v.orbit) orbit(work, answer);
    const data = work.toJson();
    load(reopened, data);
    const elements = JSON.parse(reopened.semanticSnapshot()).elements;
    ensure(isDeepStrictEqual(JSON.parse(work.semanticSnapshot()).elements, elements),
      'La reapertura cambió la escena');
    checkProduct(mode, spec, answer, elements);
    if (mode === 'compose') warnings.push(...checkComposition(spec, answer, elements));
    if (v.connect) checkComposition({nodes:[], connections}, {...answer, nodes:[]}, elements);
    checkAdjustments(v, answer, elements, reopened, warnings);
    const kinds = {};
    for (const e of elements) kinds[e.kind] = (kinds[e.kind] ?? 0) + 1;
    const review = reopened.reviewGeometry && JSON.parse(reopened.reviewGeometry('{}'));
    const options = v.decorations ? {...v, decorations:JSON.parse(read(v.decorations))} : v;
    const result = {build, mode, reopened:true, kinds, ...inspect(elements, data, review, options)};
    if (mode === 'edit') result.edit = answer;
    if (warnings.length) result.warnings = warnings;
    Object.assign(result, await save(reopened, pen, elements, data, v));
    return result;
  } finally { work.free(); reopened.free(); }
}
main().then(result => console.log(JSON.stringify(result))).catch(error => {
  console.error(JSON.stringify({error:error.message ?? String(error),review:error.review}));
  process.exitCode = 1;
});
