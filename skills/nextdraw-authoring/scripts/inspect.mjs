// Medidas del modelo reabierto. No inferir píxeles, glifos ni causas de un aviso.
import { decorations, edgeFocus, flat } from './review.mjs';
const pair = (a, b) => JSON.stringify([a, b].sort());
const lines = text => typeof text === 'string' ? text.split(/\r\n?|\n/).length : null;

function contact(a, b) {
  if (a?.kind !== 'rectangle' || b?.kind !== 'rectangle' || !flat(a.bounds) || !flat(b.bounds))
    return false;
  const u = a.bounds, v = b.bounds;
  const dx = Math.min(u.x + u.width, v.x + v.width) - Math.max(u.x, v.x);
  const dy = Math.min(u.y + u.height, v.y + v.height) - Math.max(u.y, v.y);
  return (dx === 0 && dy > 0) || (dy === 0 && dx > 0);
}

function summarize(review, index, pairs, config) {
  const classify = config === undefined ? null : decorations(config, index);
  const decorative = {backgrounds:0, contained:0};
  const allowed = new Set();
  for (const raw of pairs) {
    let ids;
    try { ids = JSON.parse(raw); } catch { /* explicar el formato abajo */ }
    if (!Array.isArray(ids) || ids.length !== 2 || ids[0] === ids[1] ||
        !ids.every(id => typeof id === 'string' && id && index.has(id)))
      throw Error('--allow-overlap requiere dos IDs distintos existentes, p. ej. ["banda","caja"]');
    allowed.add(pair(...ids));
  }
  const {findings, capped, unsupported} = review;
  let contacts = 0, intentional = 0;
  const pending = findings.filter(({kind, subject, related}) => {
    if (kind !== 'overlap') return true;
    if (contact(index.get(subject), index.get(related))) contacts++;
    else if (allowed.has(pair(subject, related))) intentional++;
    else {
      const reason = classify?.(subject,related);
      if (!reason) return true;
      decorative[reason]++;
      intentional++;
    }
    return false;
  });
  const geometry = {count:findings.length, capped, sample:findings.slice(0,3),
    actionable:pending.length, contacts, intentional};
  if (classify) geometry.decorations = decorative;
  const focus = edgeFocus(pending,index);
  if (focus) geometry.focus = focus;
  if (unsupported) geometry.unsupported = unsupported;
  if (contacts || intentional) geometry.actionableSample = pending.slice(0,3);
  return geometry;
}

function fit(text, owner) {
  if (owner?.kind !== 'rectangle' || owner.bindings?.boundText !== text.id ||
      !flat(owner.bounds) || !flat(text.bounds)) return null;
  const t = text.bounds, b = owner.bounds;
  return t.x >= b.x && t.y >= b.y && t.x + t.width <= b.x + b.width &&
    t.y + t.height <= b.y + b.height ? 'inside' : 'outside';
}

export function inspect(elements, data, review, options) {
  const pairs = options['allow-overlap'] ?? [];
  if ((pairs.length || options.decorations !== undefined) && !review) throw Error('Se requiere wasm.reviewGeometry');
  if (!review && !options.inspect && !options['inspect-id']) return {};
  const index = new Map(elements.map(e => [e.id, e]));
  if (index.size !== elements.length) throw Error('IDs repetidos al inspeccionar la escena');
  const result = {};
  if (review) result.geometry = summarize(review, index, pairs, options.decorations);
  const focus = options['inspect-id'];
  if (!options.inspect && !focus) return result;
  const include = new Set(focus);
  for (const id of focus ?? []) {
    const item = index.get(id);
    if (!item) throw Error('ID ausente para --inspect-id: ' + id);
    if (item.bindings?.boundText) include.add(item.bindings.boundText);
  }

  // semanticSnapshot conserva la etiqueta original. Los saltos del ajuste están en text.
  const active = JSON.parse(data).elements.filter(e => !e.isDeleted);
  const native = new Map(active.map(e => [e.id, e]));
  if (native.size !== active.length) throw Error('IDs repetidos en los datos nativos');
  result.layout = elements.filter(e => !focus || include.has(e.id)).map(e => {
    const row = {id:e.id, kind:e.kind, bounds:e.bounds};
    if (e.frame) row.frame = e.frame;
    if (e.kind === 'arrow') row.ends = [e.bindings?.start ?? null, e.bindings?.end ?? null];
    if (e.locked) row.locked = true;
    if (e.kind !== 'text') return row;
    const t = native.get(e.id);
    if (t?.type !== 'text') throw Error('Texto sin datos nativos: ' + e.id);
    return {...row, owner:t.containerId ?? null, fontSize:t.fontSize, fontFamily:t.fontFamily,
      lines:lines(t.text), originalLines:lines(t.originalText),
      boxFit:fit(e, index.get(t.containerId))};
  });
  if (focus && !options['ink-in']) {
    const text = result.layout.find(row => row.kind === 'text' && row.owner === null);
    if (text) result.textFocus = {review:'free-text', id:text.id, ...(text.frame && {frame:text.frame})};
  }
  return result;
}
