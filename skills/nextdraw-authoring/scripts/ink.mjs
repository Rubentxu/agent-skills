// Mide una sola capa de texto de la vista, a 1 px por unidad de escena.
// El área de la muestra se amplía antes de rasterizar para no esconder desbordes.
import {flat} from './review.mjs';
import {spawnSync} from 'node:child_process';
import {childId, png, readStaticView} from './png.mjs';

function alphaBounds(bytes) {
  const script = [
    'import io,json,sys',
    'from PIL import Image',
    'with Image.open(io.BytesIO(sys.stdin.buffer.read()), formats=["PNG"]) as image:',
    '    print(json.dumps(image.getchannel("A").getbbox()))'
  ].join('\n');
  const result = spawnSync('python3', ['-I', '-c', script], {
    input:bytes, encoding:'utf8', timeout:10000, maxBuffer:4096, windowsHide:true
  });
  if (result.status !== 0)
    throw Error('Para --ink-in comprueba Python 3 con Pillow disponible en modo aislado (python3 -I).');
  return JSON.parse(result.stdout);
}

function margin(b, x, y, right, bottom) {
  const margins = {left:x-b.x, top:y-b.y, right:b.x+b.width-right, bottom:b.y+b.height-bottom};
  return {margins, fit:Object.values(margins).some(v => v < 0) ? 'outside' : 'inside'};
}

export function measureInk(svg, elements, textId, boxId) {
  const text = elements.find(e => e.id === textId), box = elements.find(e => e.id === boxId);
  if (text?.kind !== 'text' || !['rectangle', 'frame'].includes(box?.kind))
    throw Error('--ink-in requiere --inspect-id de texto y un rectángulo o marco existente.');
  const t = text.bounds, b = box.bounds;
  if (!flat(t) || !flat(b) || (text.frame ?? null) !== (box.kind === 'frame' ? box.id : box.frame ?? null))
    throw Error('--ink-in requiere cajas sin giro, de tamaño positivo y en el mismo marco.');
  const {children} = readStaticView(svg, true);
  const rows = [];
  let x0=t.x, y0=t.y, x1=t.x+t.width, y1=t.y+t.height, pad=32;
  for (const part of children) {
    if (part.name !== 'text' || childId(part) !== textId) continue;
    if (/<tspan\b/.test(part.svg)) throw Error('--ink-in requiere una vista SVG plana.');
    const {transform} = part.fields;
    const x = Number(part.fields.x), y = Number(part.fields.y), size = Number(part.fields['font-size']);
    if ((transform && !/^rotate\(0(?:\.0+)?(?:,[^()]*)?\)$/.test(transform)) ||
        ![x,y,size].every(Number.isFinite) || size <= 0)
      throw Error('--ink-in requiere líneas SVG sin giro y con posición y tamaño explícitos.');
    x0=Math.min(x0,x); y0=Math.min(y0,y);
    x1=Math.max(x1,x); y1=Math.max(y1,y);
    pad=Math.max(pad,Math.ceil(size*2));
    rows.push(part.svg);
  }
  const base = {source:'preview-svg/inkscape', textId, boxId, lines:rows.length};
  const unknown = reason => ({...base, fit:'unknown', reason});
  if (!rows.length) return unknown('missing-text');
  const x = Math.floor(x0)-pad, y = Math.floor(y0)-pad;
  const w = Math.ceil(x1)+pad-x, h = Math.ceil(y1)+pad-y;
  const sample = '<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+
    '" viewBox="'+[x,y,w,h].join(' ')+'">'+rows.join('\n')+'</svg>';
  const extent = alphaBounds(png(sample));
  if (!extent) return unknown('no-ink');
  const [l,u,r,d] = extent;
  if (l === 0 || u === 0 || r === w || d === h) return unknown('sample-edge');
  const bounds = {x:x+l, y:y+u, width:r-l, height:d-u};
  return {...base, bounds, ...margin(b,x+l,y+u,x+r,y+d), selectionFit:margin(t,x+l,y+u,x+r,y+d).fit};
}
