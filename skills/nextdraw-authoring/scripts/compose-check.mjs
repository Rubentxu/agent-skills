// CompositionSpec de NextDraw 0.21 (compose.rs y semantic_create.rs).
// El motor sigue resolviendo posiciones, medidas, grupos, IDs de la base y permisos.
const shapes = ['rectangle', 'ellipse', 'diamond'];
const styleKeys = ['strokeColor', 'backgroundColor', 'fillStyle', 'strokeStyle', 'strokeWidth', 'opacity', 'roughness'];
const ensure = (ok, message) => { if (!ok) throw Error(message); };
const object = value => value && typeof value === 'object' && !Array.isArray(value);
// str::trim() usa White_Space de Unicode. JS trim() difiere en U+0085 y U+FEFF.
function trim(value) {
  let start = 0, end = value.length;
  while (start < end && /\p{White_Space}/u.test(value[start])) start++;
  while (end > start && /\p{White_Space}/u.test(value[end-1])) end--;
  return value.slice(start, end);
}
const brief = value => JSON.stringify(value ?? null).slice(0, 68);
const at = (item, index, edge) => edge
  ? 'connections[' + index + '] id=' + brief(item?.id)
  : 'nodes[' + index + '] key=' + brief(item?.key) + ' id=' + brief(item?.id);

function word(value, path, max, required = true) {
  ensure(typeof value === 'string' && !/\p{Surrogate}/u.test(value), path + ' requiere texto Unicode válido');
  const text = trim(value);
  const size = [...text].length;
  ensure(!required || size, path + ' vacío');
  ensure(size <= max, path + ' mide ' + size + ' puntos de código Unicode, máximo ' + max + ' tras quitar espacios exteriores');
  return text;
}

function checkStyle(style, path, warnings) {
  if (style == null) return;
  ensure(object(style), path + ' requiere un objeto');
  for (const [field, value] of Object.entries(style)) {
    const name = path + '.' + field;
    ensure(styleKeys.includes(field), name + ' no se admite. Campos disponibles: ' + styleKeys.join(', ') + '. Para tipografía usa scene con type=text');
    if (value == null) continue;
    if (field.endsWith('Color')) ensure(typeof value === 'string', name + ' requiere texto');
    if (field === 'fillStyle' || field === 'strokeStyle') {
      const options = field === 'fillStyle' ? ['solid','hachure','cross-hatch','zigzag','dots','grid'] : ['solid','dashed','dotted'];
      ensure(options.includes(value), name + ' admite ' + options.join(', '));
    }
    if (field === 'roughness') {
      ensure(Number.isInteger(value) && value >= 0 && value <= 255, name + ' requiere un entero de 0 a 255');
      if (value > 2) warnings.push(name + ' fuera del intervalo habitual de 0 a 2');
    }
    if (field === 'opacity' || field === 'strokeWidth') ensure(Number.isFinite(value), name + ' requiere un número finito');
    if (field === 'opacity' && (value < 0 || value > 100)) warnings.push(name + ' fuera de 0 a 100');
    if (field === 'strokeWidth' && value <= 0) warnings.push(name + ' no positivo, revisa el trazo');
  }
}

export function preflight(spec) {
  ensure(object(spec), 'Se espera un objeto CompositionSpec');
  word(spec.operationId, 'operationId', 512);
  ensure(Array.isArray(spec.nodes) && spec.nodes.length >= 1 && spec.nodes.length <= 64, 'nodes requiere entre 1 y 64 nodos');
  const edges = spec.connections === undefined ? [] : spec.connections;
  ensure(Array.isArray(edges) && edges.length <= 128, 'connections requiere una lista de hasta 128 conexiones');
  const warnings = [], ids = new Set(), keys = new Set();
  for (const [edge, list] of [[false, spec.nodes], [true, edges]]) {
    for (const [i, item] of list.entries()) {
      const path = at(item, i, edge);
      ensure(object(item), path + ' requiere un objeto');
      ensure(typeof item.id === 'string' && item.id && !ids.has(item.id), path + ' necesita un id de texto único');
      ids.add(item.id);
      ensure(Number.isInteger(item.seed) && item.seed >= 0 && item.seed <= 0xffffffff, path + '.seed requiere un entero de 0 a 4294967295');
      if (item.label != null && !word(item.label, path + '.label', 200, false)) warnings.push(path + ' etiqueta en blanco, se omitirá');
      if (item.label && /\*[^*\n]+\*/u.test(item.label)) {
        warnings.push(path + ' los asteriscos de Markdown se mostrarán literalmente. Para jerarquía usa scene');
      }
      if (edge) {
        ensure(!('style' in item), path + ' no admite style. Usa inkOfSource para heredar el trazo del origen');
        for (const end of ['source', 'target']) {
          const key = item[end + 'Key'], id = item[end + 'Id'];
          ensure((key != null) !== (id != null), path + ' necesita solo ' + end + 'Key o ' + end + 'Id');
          if (key != null) ensure(typeof key === 'string' && keys.has(trim(key)), path + ' ' + end + 'Key=' + brief(key) + ' no figura en nodes');
          else ensure(typeof id === 'string' && id, path + ' ' + end + 'Id requiere el ID de la base');
        }
        continue;
      }
      const key = word(item.key, path + '.key', 128);
      ensure(!keys.has(key), path + ' clave repetida');
      ensure(!('type' in item || 'class' in item) && (item.kind === undefined || shapes.includes(item.kind)),
        path + ' clase no admitida. Usa kind con ' + shapes.join(', ') + '. Para texto libre usa scene con type=text');
      for (const [box, suffix] of [[item,''], [item.style,'.style']]) {
        if (object(box) && ('width' in box || 'height' in box)) {
          throw Error(path + suffix + ' no admite width ni height. Elimina esos campos y usa --resize \'[' + JSON.stringify(item.id) + ',x,y,ancho,alto]\' con medidas numéricas o scene --connect para definir tamaños antes de enlazar');
        }
      }
      checkStyle(item.style, path + '.style', warnings);
      const xy = item.x != null || item.y != null;
      ensure([xy, item.anchorKey != null, item.anchorId != null].filter(Boolean).length === 1 &&
        (!xy || (Number.isFinite(item.x) && Number.isFinite(item.y))), path + ' exige x e y finitos, anchorKey o anchorId, solo una opción');
      if (item.anchorKey != null) ensure(typeof item.anchorKey === 'string' && keys.has(trim(item.anchorKey)), path + ' anchorKey debe nombrar un nodo anterior');
      keys.add(key);
    }
  }
  return warnings.length <= 4 ? warnings : [...warnings.slice(0,4), (warnings.length-4) + ' avisos más'];
}

const box = e => !e?.bounds ? 'sin medidas' : ['x','y','width','height']
  .map(k => Number.isFinite(e.bounds[k]) ? Number(e.bounds[k].toFixed(2)) : '?').join(',');
const overlaps = (a,b) => a && b && Math.min(a.x+a.width, b.x+b.width) > Math.max(a.x,b.x)
  && Math.min(a.y+a.height, b.y+b.height) > Math.max(a.y,b.y);

// La reapertura refleja también --orbit y --resize. Las cajas finales pueden diferir del plan.
export function checkComposition(spec, answer, elements) {
  const byId = new Map(elements.map(e => [e.id, e]));
  const ids = new Map(answer.nodes.map(n => [n.key, n.id]));
  const errors = [], warnings = [];
  const checkLabel = (e, item, path) => {
    const expected = trim(item.label ?? '');
    const actual = e?.label?.text ?? '';
    if (expected !== actual) errors.push(path + ' etiqueta esperada=' + brief(expected) + ' observada=' + brief(actual) + ' caja=' + box(e));
  };
  const nodes = [];
  for (const [i, n] of spec.nodes.entries()) {
    const key = trim(n.key), id = ids.get(key), e = byId.get(id), path = at(n, i, false);
    const anchor = byId.get(n.anchorId ?? ids.get(trim(n.anchorKey ?? '')));
    const kind = n.cloneAnchor && shapes.includes(anchor?.kind) ? anchor.kind : n.kind ?? 'rectangle';
    if (!e || id !== n.id || e.kind !== kind || (e.meta?.key != null && e.meta.key !== key)) {
      errors.push(path + ' esperaba ' + kind + ', obtenido id=' + brief(id) + ' key=' + brief(e?.meta?.key) + ' kind=' + brief(e?.kind));
      continue;
    }
    checkLabel(e, n, path);
    for (const prev of nodes) {
      if (warnings.length < 3 && overlaps(e.bounds, prev.bounds)) warnings.push('Posible solape de cajas ' + prev.id + ' [' + box(prev) + '] y ' + id + ' [' + box(e) + ']');
    }
    nodes.push(e);
  }
  for (const [i, edge] of (spec.connections ?? []).entries()) {
    const path = at(edge, i, true), id = answer.arrows?.[i], arrow = byId.get(id);
    if (id !== edge.id || arrow?.kind !== 'arrow') errors.push(path + ' esperaba arrow, obtenido id=' + brief(id) + ' kind=' + brief(arrow?.kind));
    checkLabel(arrow, edge, path);
    for (const [side, end] of [['start','source'], ['end','target']]) {
      const key = edge[end + 'Key'], expected = edge[end + 'Id'] ?? ids.get(trim(key ?? ''));
      const actual = arrow?.bindings?.[side];
      if (!byId.has(expected) || expected !== actual) {
        errors.push(path + ' ' + side + ' ' + end + (key == null ? 'Id' : 'Key=' + brief(key)) +
          ' esperaba id=' + brief(expected) + ' [' + box(byId.get(expected)) + '] obtuvo id=' + brief(actual) + ' [' + box(byId.get(actual)) + '] (x,y,ancho,alto)');
      }
    }
  }
  if (errors.length) throw Error([...errors.slice(0, 5), ...warnings].join(' · '));
  return []; // Los solapes sin error de conexión se resumen en geometry.
}

// Solo para rechazos imprecisos. Localiza un prefijo que reproduce el fallo,
// sin atribuir la causa al último objeto ni aplicar la operación.
export function explainCompose(error, spec, session) {
  const message = error?.message ?? String(error);
  try { preflight(spec); } catch (detail) { return detail; }
  const fallback = new Error(message);
  const missing = /^(?:unknown_id|locked|not_editable): (source|target|anchor) '(.+)' /.exec(message);
  if (missing) {
    // El motor llama "target" a ambos extremos. Consulta la petición original.
    const [, reported, id] = missing;
    const anchor = reported === 'anchor';
    const list = anchor ? spec.nodes : spec.connections ?? [];
    const i = list.findIndex(item => anchor ? item.anchorId === id : item.sourceId === id || item.targetId === id);
    if (i < 0) return fallback;
    const role = anchor ? 'anchor' : list[i].sourceId === id ? 'source' : 'target';
    const local = spec.nodes.find(n => n.id === id);
    const hint = local ? 'Para el nodo nuevo usa ' + role + 'Key=' + brief(local.key)
      : 'Comprueba ' + role + 'Id en la escena de --base';
    return Error(message + ' · ' + at(list[i], i, !anchor) + ' · ' + hint);
  }
  if (!/^(rejected\b|bad_request$|bad_request: a connection\b)/i.test(message) || !session?.composePreview) return fallback;
  const edges = spec.connections ?? [];
  if (!edges.length) return fallback;
  const fails = count => {
    try {
      const result = JSON.parse(session.composePreview(JSON.stringify({...spec, connections: edges.slice(0,count)})));
      return result.status === 'refused';
    } catch (e) { return (e.message ?? String(e)).split(':')[0] === message.split(':')[0]; }
  };
  if (fails(0)) return Error(message + ' · El ensayo sin conexiones también falla. Revisa nodos y grupo');
  let lo = 0, hi = edges.length;
  while (hi - lo > 1) {
    const mid = Math.floor((lo + hi) / 2);
    if (fails(mid)) hi = mid;
    else lo = mid;
  }
  const edge = edges[lo];
  return Error(message + ' · Revisa el prefijo hasta ' + at(edge, lo, true) + ' (' +
    brief(edge.sourceKey ?? edge.sourceId) + ' → ' + brief(edge.targetKey ?? edge.targetId) + ')');
}
