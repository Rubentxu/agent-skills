// Vista derivada para inspección, independiente de la salida literal de exportSvg.
export function preview(svg, elements) {
  const index = new Map(elements.map(e => [e.id, e]));
  const labels = new Set(elements.filter(e => e.kind === 'arrow').map(e => e.bindings.boundText));
  return svg.replace(/<(?:text|polygon|path|rect|ellipse|circle)\s[^>]*>/g, original => {
    const tag = original.replace(', Segoe UI Emoji"', '"').replace(' fill="transparent"', ' fill="none"');
    if (!tag.startsWith('<text ') || !tag.includes(' text-anchor="middle"')) return tag;
    const id = tag.match(/ data-id="([^"]+)"/)?.[1];
    const box = index.get(id)?.bounds;
    if (!box || box.angle !== 0) return tag;
    const x = Number(tag.match(/ x="([^"]+)"/)?.[1]);
    // Algunas versiones emiten el borde izquierdo junto con el ancla central.
    if (Math.abs(x - box.x) > 0.001 || !Number.isFinite(x)) return tag;
    const centered = tag.replace(/ x="[^"]+"/, ' x="' + (box.x + box.width / 2) + '"');
    return labels.has(id)
      ? centered.replace('<text ', '<text paint-order="stroke" stroke="white" stroke-width="5" ')
      : centered;
  });
}
