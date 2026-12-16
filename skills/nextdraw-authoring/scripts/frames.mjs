// Copias editables de escenas estáticas. No se rasterizan ni se reconstruyen las flechas.
import {isDeepStrictEqual} from 'node:util';

const shapes = new Set(['frame','rectangle','ellipse','diamond','text','arrow','line','freedraw']);
const validId = id => typeof id === 'string' && id.trim().length > 0;
const record = value => value && typeof value === 'object' && !Array.isArray(value);
const requireThat = (ok, message) => { if (!ok) throw Error(message); };

function inspect(scene) {
  requireThat(scene?.type === 'excalidraw' && scene.version === 2 && Array.isArray(scene.elements),
    'Se requiere una escena de NextDraw (Excalidraw v2).');
  for (const key of Object.keys(scene)) {
    if (['type','version','source','elements'].includes(key)) continue;
    const allowed = key === 'appState' ? ['viewBackgroundColor','nextdrawFillProfile'] : [];
    requireThat(['files','appState'].includes(key) && record(scene[key]) &&
      Object.keys(scene[key]).every(k => allowed.includes(k)),
    'Metadatos o recursos no compatibles con un marco estático: ' + key);
  }
  const ids = new Map(), groups = new Set();
  for (const e of scene.elements) {
    requireThat(validId(e?.id) && !ids.has(e.id), 'ID ausente o repetido: ' + e?.id);
    requireThat(shapes.has(e.type) && !e.isDeleted && e.fileId == null && e.boundElementIds == null &&
      (e.link == null || (typeof e.link === 'string' && !e.link.startsWith('#'))),
      'Elemento no compatible con una escena estática: ' + e.id);
    requireThat([e.x,e.y,e.width,e.height,e.angle ?? 0].every(Number.isFinite) &&
      e.width >= 0 && e.height >= 0, 'Geometría inválida: ' + e.id);
    if (e.type === 'frame') requireThat(!e.angle && e.frameId == null && e.width > 0 && e.height > 0,
      'Se necesita un marco sin rotación ni anidamiento: ' + e.id);
    requireThat(Array.isArray(e.groupIds ?? []) && (e.groupIds ?? []).every(validId),
      'Grupo inválido: ' + e.id);
    for (const id of e.groupIds ?? []) groups.add(id);
    ids.set(e.id,e);
  }
  return {ids, groups};
}

function checkLinks(elements) {
  const members = new Map(elements.map(e => [e.id,e]));
  for (const e of elements) {
    function linked(id, kind) {
      const target = members.get(id);
      requireThat(target && target !== e && (!kind || target.type === kind),
        'Referencia fuera del marco o inválida: ' + e.id + ' → ' + String(id));
    }
    if (e.frameId != null) linked(e.frameId,'frame');
    if (e.containerId != null) linked(e.containerId);
    for (const b of [e.startBinding,e.endBinding]) if (b != null) linked(b.elementId);
    requireThat(Array.isArray(e.boundElements ?? []), 'Vínculos inválidos: ' + e.id);
    for (const b of e.boundElements ?? []) linked(b?.id,b?.type);
  }
}

// Mover el origen de la figura basta. Sus puntos y anclajes son locales.
function move(element, dx, dy) {
  const e = structuredClone(element);
  e.x += dx;
  e.y += dy;
  requireThat(Number.isFinite(e.x) && Number.isFinite(e.y), 'Traslación fuera de rango: ' + e.id);
  return e;
}

function checkCrop(e, width, height) {
  requireThat(!e.angle, 'Recorte de un elemento girado no disponible: ' + e.id);
  const pts = e.points ?? [[0,0],[e.width,e.height]];
  const inside = p => Array.isArray(p) && Number.isFinite(p[0]) && Number.isFinite(p[1]) &&
    e.x+p[0] >= -1e-6 && e.y+p[1] >= -1e-6 && e.x+p[0] <= width+1e-6 && e.y+p[1] <= height+1e-6;
  requireThat(Array.isArray(pts) && pts.length && pts.every(inside),
    'El recorte dejaría fuera ' + e.id + '. Amplía body u omite su grupo.');
}

export function extractFrame(scene, frameId, {omitGroups=[], body=null, backgroundId=null}={}) {
  const {ids} = inspect(scene), frame = ids.get(frameId);
  requireThat(frame?.type === 'frame', 'No existe el marco: ' + frameId);
  requireThat(Array.isArray(omitGroups) && omitGroups.every(validId), 'Lista omitGroups inválida.');
  const crop = body ?? [0,0,frame.width,frame.height];
  requireThat(Array.isArray(crop) && crop.length === 4 && crop.every(Number.isFinite),
    'body debe contener [izquierda, arriba, derecha, abajo].');
  const [left,top,right,bottom] = crop, width = right-left, height = bottom-top;
  requireThat(left >= 0 && top >= 0 && right <= frame.width && bottom <= frame.height && width > 0 && height > 0,
    'El área body debe quedar dentro del marco ' + frameId);
  const omit = new Set(omitGroups), children = scene.elements.filter(e => e.frameId === frameId);
  const groups = new Set(children.flatMap(e => e.groupIds ?? []));
  for (const id of omit) requireThat(groups.has(id), 'Grupo ausente del marco: ' + id);
  const selected = scene.elements.filter(e =>
    e === frame || (e.frameId === frameId && !e.groupIds?.some(id => omit.has(id))));
  requireThat(selected.length > 1, 'Marco vacío: ' + frameId);
  checkLinks(selected);
  const retainedGroups = new Set(selected.flatMap(e => e.groupIds ?? []));
  const retained = new Set(selected);
  for (const e of scene.elements) if (!retained.has(e)) {
    for (const id of e.groupIds ?? [])
      requireThat(!retainedGroups.has(id), 'El recorte dividiría el grupo: ' + id);
  }
  if (backgroundId != null) {
    const bg = ids.get(backgroundId);
    requireThat(bg?.type === 'rectangle' && selected.includes(bg) && !bg.angle &&
      bg.x <= frame.x+left && bg.y <= frame.y+top &&
      bg.x+bg.width >= frame.x+right && bg.y+bg.height >= frame.y+bottom,
    'El fondo debe ser un rectángulo del marco que cubra el área: ' + backgroundId);
  }
  const elements = selected.map(e => {
    const copy = move(e,-frame.x-left,-frame.y-top);
    if (e === frame || e.id === backgroundId) Object.assign(copy,{x:0,y:0,width,height});
    else if (body != null) checkCrop(copy,width,height);
    return copy;
  });
  return {...structuredClone({...scene,elements:[]}),elements};
}

export function assembleFrames(scenes, {columns=4,gap=130}={}) {
  requireThat(Array.isArray(scenes) && scenes.length > 0, 'Se necesita al menos una escena.');
  requireThat(Number.isSafeInteger(columns) && columns > 0 && Number.isFinite(gap) && gap >= 0,
    'columns debe ser entero positivo y gap no puede ser negativo.');
  const used = new Set(), groups = new Set(), elements = [];
  let x = 0, y = 0, rowHeight = 0;
  for (const [i,scene] of scenes.entries()) {
    const info = inspect(scene), frames = scene.elements.filter(e => e.type === 'frame');
    requireThat(frames.length === 1 && scene.elements.length > 1 && scene.elements.every(e =>
      e === frames[0] || e.frameId === frames[0].id), 'Se necesita un solo marco con todos sus miembros en la escena ' + (i+1));
    requireThat(isDeepStrictEqual(scene.appState ?? {},scenes[0].appState ?? {}),
      'Los marcos tienen fondos o perfiles de relleno incompatibles.');
    checkLinks(scene.elements);
    for (const id of info.groups) {
      requireThat(!groups.has(id), 'Grupo repetido entre marcos: ' + id);
      groups.add(id);
    }
    const frame = frames[0];
    if (i && i % columns === 0) { x = 0; y += rowHeight+gap; rowHeight = 0; }
    for (const e of scene.elements) {
      requireThat(!used.has(e.id), 'ID repetido entre marcos: ' + e.id);
      used.add(e.id);
      const copy = move(e,x-frame.x,y-frame.y);
      // Los índices fraccionarios son locales al documento original. Manda el orden de pintado.
      delete copy.index;
      elements.push(copy);
    }
    rowHeight = Math.max(rowHeight,frame.height);
    x += frame.width+gap;
  }
  return {...structuredClone({...scenes[0],elements:[]}),elements};
}

// Comprueba también la fidelidad respecto a la entrada. Reabrir dos veces la misma pérdida no la detecta.
export function verifyCopy(source, data, connections = []) {
  const after = JSON.parse(data), byId = new Map(after.elements.map(e => [e.id,e]));
  requireThat(byId.size === source.elements.length + connections.length, 'Cambió el número de elementos.');
  for (const e of source.elements) {
    const saved = byId.get(e.id);
    requireThat(saved?.type === e.type && (saved.frameId ?? null) === (e.frameId ?? null) &&
      isDeepStrictEqual(saved.groupIds ?? [],e.groupIds ?? []),'Cambió el tipo, grupo o marco de '+e.id);
    if (e.type === 'text') {
      for (const key of ['text','fontFamily','fontSize','fontWeight','fontStyle','textAlign','verticalAlign']) {
        requireThat(e[key] == null || saved[key] === e[key],'Cambió '+key+' de '+e.id);
      }
    }
    if (e.type === 'arrow') for (const key of ['startBinding','endBinding']) {
      requireThat(saved[key]?.elementId === e[key]?.elementId,'Cambió el destino de '+e.id);
    }
  }
  return after;
}
