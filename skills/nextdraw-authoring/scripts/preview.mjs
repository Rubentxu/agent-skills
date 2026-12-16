// Vista derivada para inspección, independiente de la salida literal de exportSvg.
export function preview(svg, elements, stats = {}) {
  stats.freeBaselines = 0;
  const index = new Map(elements.map(e => [e.id, e]));
  const labels = new Set(elements.filter(e => e.kind === 'arrow').map(e => e.bindings?.boundText));
  const linked = new Set(elements.flatMap(e => [e.bindings?.boundText, ...Object.values(e.bindings?.endLabels ?? {})]));
  const nodes = new Set(elements.filter(e => ['rectangle','ellipse','diamond'].includes(e.kind))
    .map(e => e.bindings?.boundText).filter(Boolean));
  const rows = new Map();
  for (const [,id] of svg.matchAll(/<text\s[^>]*?\bdata-id="([^"]+)"/g)) rows.set(id, (rows.get(id) ?? 0) + 1);
  return svg.replace(/<(?:text|polygon|path|rect|ellipse|circle)\s[^>]*>/g, original => {
    const tag = original.replace(', Segoe UI Emoji"', '"').replace(' fill="transparent"', ' fill="none"');
    if (!tag.startsWith('<text ')) return tag;
    const id = tag.match(/ data-id="([^"]+)"/)?.[1];
    const item = index.get(id), box = item?.bounds;
    if (!box || box.angle !== 0 || !Number.isFinite(box.x)) return tag;
    const x = Number(tag.match(/ x="([^"]+)"/)?.[1]);
    if (Math.abs(x - box.x) > 0.001 || !Number.isFinite(x)) return tag;
    const y = Number(tag.match(/ y="([^"]+)"/)?.[1]);
    const size = Number(tag.match(/ font-size="([^"]+)"/)?.[1]);
    // En el exportador 0.21, y puede ser el borde superior en vez de la línea base.
    // Aproximación observada para Liberation Sans, una sola fila libre y ancla en el borde izquierdo.
    const anchor = tag.match(/ text-anchor="(start|middle|end)"/)?.[1];
    const ratio = box.height / size;
    if (size > 0 && item.kind === 'text' && rows.get(id) === 1 && !linked.has(id) &&
        typeof item.label?.text === 'string' && !/[\r\n]/.test(item.label.text) &&
        anchor && box.width > 0 && Number.isFinite(box.width) && tag.includes(' direction="ltr"') &&
        (!tag.includes(' transform=') || / transform="rotate\(0[,)]/.test(tag)) &&
        tag.includes(' font-family="Liberation Sans, sans-serif"') &&
        ratio >= 1.1999 && ratio <= 1.3601 && Math.abs(y - box.y) < .001) {
      stats.freeBaselines++;
      const left = box.x + box.width * {start:0,middle:.5,end:1}[anchor];
      return tag.replace(/ x="[^"]+"/, ' x="' + left + '"')
        .replace(/ y="[^"]+"/, ' y="' + (y + .92 * size) + '"');
    }
    if (!tag.includes(' text-anchor="middle"')) return tag;
    // Algunas versiones emiten el borde izquierdo junto con el ancla central.
    const centered = tag.replace(/ x="[^"]+"/, ' x="' + (box.x + box.width / 2) + '"');
    // 0.21 sitúa algunas líneas únicas en centro - 0,4 em. SVG usa línea base.
    // Aproximar el centro óptico solo al detectar esa firma en una figura ligada.
    const middle = box.y + box.height / 2;
    if (nodes.has(id) && size > 0 && Math.abs(box.height - 1.25 * size) < 0.001 &&
        Math.abs(y - (middle - 0.4 * size)) < 0.001) {
      return centered.replace(/ y="[^"]+"/, ' y="' + (middle + 0.35 * size) + '"');
    }
    return labels.has(id)
      ? centered.replace('<text ', '<text paint-order="stroke" stroke="white" stroke-width="5" ')
      : centered;
  });
}
