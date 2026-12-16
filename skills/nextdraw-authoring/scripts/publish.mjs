// Publicación local de un documento estático o una plantilla. Una sesión por pieza.
import {mkdirSync, readFileSync, rmSync, statSync} from 'node:fs';
import {resolve, join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {isDeepStrictEqual} from 'node:util';
import {runtime} from './runtime.mjs';
import {load, reopen, orbit, checkAdjustments} from './session.mjs';
import {extractFrame, assembleFrames, verifyCopy} from './frames.mjs';
import {connect} from './connect.mjs';
import {checkComposition} from './compose-check.mjs';
import {inspect} from './inspect.mjs';
import {preview} from './preview.mjs';
import {viewport} from './viewport.mjs';
import {emphasize, outputs} from './publication-files.mjs';

const ensure = (ok,reason) => { if (!ok) throw Error(reason); };
const record = value => value && typeof value === 'object' && !Array.isArray(value);
const frameOf = scene => scene.elements.find(e => e.type === 'frame');
function read(file,max) {
  const stat = statSync(file);
  ensure(stat.isFile() && stat.size <= max*1024*1024, 'Se requiere un archivo de hasta '+max+' MiB.');
  return readFileSync(file,'utf8');
}

function prepare(input,v) {
  if (input.endsWith('.json')) {
    ensure(!v.regions,'--regions solo se aplica a un .nextdraw');
    const script = fileURLToPath(new URL('./layout.py',import.meta.url));
    const args = ['-I',script,resolve(input)];
    if (v['font-dir']) args.push('--font-dir',resolve(v['font-dir']));
    const result = spawnSync('python3',args,{encoding:'utf8',timeout:30000,maxBuffer:32*1024*1024});
    ensure(result.status === 0,result.stderr?.trim() || 'Revisa Python 3, Pillow y el tamaño de la plantilla.');
    return JSON.parse(result.stdout).slides;
  }
  ensure(input.endsWith('.nextdraw') && !v['font-dir'],'Usa una plantilla .json o un .nextdraw sin --font-dir.');
  const doc = JSON.parse(read(input,32));
  const regions = v.regions ? JSON.parse(read(v.regions,2)) : {};
  ensure(Array.isArray(doc?.elements) && record(regions),'Documento o mapa de regiones incorrecto.');
  const ids = doc.elements.filter(e => e.type === 'frame').map(e => e.id);
  ensure(ids.length && ids.length <= 64 && doc.elements.every(e => e.type === 'frame' || ids.includes(e.frameId)),
    'Se requieren de 1 a 64 marcos y todos los objetos dentro de un marco. Para uno solo usa extract.');
  ensure(Object.keys(regions).every(k => ids.includes(k)),'--regions contiene un ID de marco desconocido.');
  return ids.map(id => {
    const settings = Object.hasOwn(regions,id) ? regions[id] : {};
    ensure(record(settings) && Object.keys(settings).every(k => ['body','omitGroups','backgroundId','bold'].includes(k)),
      'Opciones de marco desconocidas en '+id);
    ensure(!('omitGroups' in settings) || Array.isArray(settings.body),'omitGroups necesita body en '+id);
    return {scene:extractFrame(doc,id),connections:[],...settings};
  });
}

function processScene(Session, scene, connections, use) {
  const work = new Session(), reopened = new Session();
  try {
    load(work,JSON.stringify(scene));
    const answer = connections.length && connect(work,connections);
    if (answer) orbit(work,answer);
    const {elements,data} = reopen(work,reopened);
    if (answer) {
      checkComposition({nodes:[],connections},{...answer,nodes:[]},elements);
      checkAdjustments({orbit:true},answer,elements,reopened,[]);
    }
    const saved = verifyCopy(scene,data,connections);
    return use({saved,data,elements,session:reopened});
  } finally { work.free(); reopened.free(); }
}

export async function publish(input,v) {
  const plans = prepare(input,v);
  const links = plans.some(p => p.connections.length);
  const {Session,pen,build} = await runtime('publish',{runtime:v.runtime,connect:links,orbit:links,preview:true,decorations:true});
  const {penJson} = await import(pen);
  const manifest = {schema:'nextdraw-authoring/publish/1',build,slides:[]};
  const files = outputs(v,manifest);
  const total = {frames:plans.length,figures:0,elements:0,arrows:0,freeBaselines:0,bold:0,reused:0};
  const geometry = {count:0,intentional:0,contacts:0,actionable:0,capped:false,unsupported:0};
  const scenes = [], regions = Object.create(null);
  mkdirSync(v.dest,{mode:0o700}); // Exclusivo, sin adoptar ni limpiar una carpeta existente.
  try {
    mkdirSync(join(v.dest,'slides'));
    for (const [i,plan] of plans.entries()) {
      const {scene,backgroundId,body,omitGroups=[],bold=[]} = plan;
      const frame = frameOf(scene), id = frame.id;
      const row = {frame:id};
      try {
        ensure(Array.isArray(bold) && new Set(bold).size === bold.length &&
          bold.every(key => scene.elements.some(e => e.id === key && e.type === 'text')),
          'bold requiere una lista de IDs de texto distintos del marco.');
        const render = (kind,{session,data,elements,saved}) => {
          const stats = {}, members = new Set(elements.map(e => e.id));
          const weights = bold.filter(key => members.has(key));
          const svg = session.exportSvg(penJson(),null,'#ffffff',null);
          const view = preview(viewport(svg,elements,{frame:id,paper:saved.appState?.viewBackgroundColor}),elements,stats);
          const result = files.emit(i,kind,id,data,emphasize(view,weights));
          total.reused += result.reused.length;
          row[kind] = {...result,viewOnly:{...stats,bold:weights}};
        };
        processScene(Session,scene,plan.connections,product => {
          const {saved,session,data,elements} = product;
          ensure(elements.every(e => e.id === id || e.frame === id),'Hay elementos sin marco.');
          if (backgroundId !== undefined) ensure(saved.elements.find(e => e.frameId === id)?.id === backgroundId,
            'El fondo declarado debe estar detrás de todo el contenido del marco.');
          const review = JSON.parse(session.reviewGeometry('{}'));
          const opts = backgroundId === undefined ? {} : {decorations:{backgrounds:[backgroundId]}};
          row.geometry = inspect(elements,data,review,opts).geometry;
          for (const k of ['count','intentional','contacts','actionable']) geometry[k] += row.geometry[k];
          geometry.capped ||= !!row.geometry.capped;
          geometry.unsupported += row.geometry.unsupported ?? 0;
          render('slides',product);
          scenes.push(saved);
          total.elements += elements.length;
          total.arrows += elements.filter(e => e.kind === 'arrow').length;
          total.freeBaselines += row.slides.viewOnly.freeBaselines;
          total.bold += bold.length;
        });
        ensure(Array.isArray(omitGroups), 'Se espera una lista de grupos.');
        const crop = body !== undefined && (!isDeepStrictEqual(body,[0,0,frame.width,frame.height]) || omitGroups.length);
        regions[id] = {backgroundId,bold,...(crop && {body,omitGroups})};
        if (crop) {
          ensure(Array.isArray(body), 'Se espera una región body.');
          const figure = extractFrame(scenes.at(-1),id,{body,omitGroups,backgroundId});
          if (!total.figures) mkdirSync(join(v.dest,'figures'));
          total.figures++;
          processScene(Session,figure,[],product => render('figures',product));
        }
        manifest.slides.push(row);
      } catch (e) { throw Error('Marco '+id+' · '+(e.message ?? e)); }
    }
    processScene(Session,assembleFrames(scenes),[],({data}) => {
      manifest.deckSha256 = files.save('deck.nextdraw',data);
    });
    manifest.regionsSha256 = files.save('regions.json',JSON.stringify(regions,null,2)+'\n');
    manifest.summary = {...total,geometry};
    files.finish();
    return {mode:'publish',build,reopened:true,...manifest.summary,manifest:resolve(v.dest,'manifest.json')};
  } catch (error) {
    rmSync(v.dest,{recursive:true,force:true});
    throw error;
  }
}
