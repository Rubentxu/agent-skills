// Exenciones de maquetación explícitas. Nunca deducir intención de un color,
// del tamaño o de que dos objetos compartan un grupo.
export const flat = b => b?.angle === 0 && b.width > 0 && b.height > 0 &&
  [b.x, b.y, b.width, b.height].every(Number.isFinite);
const fits = (a,b) => flat(a) && flat(b) && a.x >= b.x && a.y >= b.y &&
  a.x + a.width <= b.x + b.width && a.y + a.height <= b.y + b.height;
const shape = node => ['rectangle','ellipse','diamond'].includes(node?.kind);
const key = (a,b) => JSON.stringify([a,b]);

export function decorations(config, index) {
  const valid = config && typeof config === 'object' && !Array.isArray(config) &&
    Object.keys(config).length && Object.keys(config).every(k => ['backgrounds','contained'].includes(k));
  if (!valid || !Array.isArray(config.backgrounds ?? []) || !Array.isArray(config.contained ?? []) ||
      config.backgrounds === null || config.contained === null)
    throw Error('--decorations espera {"backgrounds":[ID], "contained":[[detalle,tarjeta]]}');
  const backgrounds = new Set(), details = new Set();
  for (const id of config.backgrounds ?? []) {
    const bg = index.get(id), frame = index.get(bg?.frame);
    if (bg?.kind !== 'rectangle' || frame?.kind !== 'frame' ||
        !fits(bg.bounds,frame.bounds) || !fits(frame.bounds,bg.bounds) || backgrounds.has(id))
      throw Error('Se requiere un fondo único que coincida con su marco: ' + id);
    backgrounds.add(id);
  }
  for (const pair of config.contained ?? []) {
    if (!Array.isArray(pair) || pair.length !== 2) throw Error('Se espera [detalle,tarjeta]');
    const [a,b] = pair, item = index.get(a), card = index.get(b);
    if (a === b || !shape(item) || card?.kind !== 'rectangle' || item.frame !== card.frame ||
        details.has(key(a,b)) || details.has(key(b,a)))
      throw Error('Pareja decorativa no válida o repetida: ' + key(a,b));
    details.add(key(a,b));
  }
  return (a,b) => {
    for (const [child,parent] of [[a,b],[b,a]]) {
      const item = index.get(child), card = index.get(parent);
      if (!shape(item) || !card || item.frame !== card.frame || !fits(item.bounds,card.bounds)) continue;
      if (backgrounds.has(parent)) return 'backgrounds';
      if (details.has(key(child,parent))) return 'contained';
    }
    return null;
  };
}

// El motor ordena los hallazgos. Conservar su muestra y ofrecer además el
// primer cruce aun cuando haya quedado enterrado entre solapes de fondo.
export function edgeFocus(pending, index) {
  const hits = pending.filter(f => f.kind === 'edgeThroughNode');
  if (!hits.length) return;
  const {subject,related,at} = hits[0];
  const next = {review:'edgeThroughNode', count:hits.length, ids:[subject,related]};
  const a = index.get(subject), b = index.get(related), f = index.get(a?.frame);
  if (f?.kind === 'frame' && b?.frame === f.id) {
    next.frame = f.id;
    if (flat(f.bounds) && Array.isArray(at) && at.length === 2 && at.every(Number.isFinite))
      next.local = [at[0]-f.bounds.x,at[1]-f.bounds.y].map(n => Number(n.toFixed(2)));
  }
  return next;
}
