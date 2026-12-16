// Adaptador opcional para la vista de NextDraw, no para SVG de propósito general.
import {spawnSync} from 'node:child_process';
import {devNull} from 'node:os';

const shapes = new Set('rect polygon path line polyline ellipse circle text tspan g'.split(' '));
const attrs = new Set(('version width height viewBox x y x1 y1 x2 y2 rx ry cx cy r d points ' +
  'transform fill fill-opacity fill-rule opacity stroke stroke-width stroke-linecap stroke-linejoin ' +
  'stroke-dasharray stroke-dashoffset stroke-opacity paint-order font-family font-size font-weight ' +
  'font-style text-anchor direction dx dy').split(' '));

const entities = {amp:'&',lt:'<',gt:'>',quot:'"',apos:"'"};
export function childId(part) {
  return part.fields['data-id']?.replace(/&(amp|lt|gt|quot|apos);/g, (_,k) => entities[k]);
}

function check(ok, reason = 'Se requiere una vista SVG estática de NextDraw sin recursos ni estilos externos.') {
  if (!ok) throw Error(reason);
}

function dimensions(root) {
  const size = [root.width, root.height].map(s => {
    check(/^\d+(?:\.\d+)?(?:px)?$/.test(s), 'La vista SVG necesita ancho y alto en píxeles.');
    return parseFloat(s);
  });
  check(size.every(Number.isFinite) && Math.min(...size) > 0, 'Medidas de vista no válidas.');
  const box = root.viewBox === undefined ? [0,0,...size] : root.viewBox.trim().split(/[ ,]+/).map(Number);
  check(box.length === 4 && box.every(x => Math.abs(x) <= 1e8) && box[2] >= .001 && box[3] >= .001,
    'El viewBox de la vista no admite estas medidas.');
  return {size, box};
}

function rasterSize(size) {
  const [w,h] = size.map(Math.ceil);
  check(Math.min(...size) >= 1 && Math.max(w,h) <= 8192 && w*h <= 16_000_000,
    'Vista PNG demasiado pequeña o grande. Usa de 1 a 8192 px por lado y hasta 16 megapíxeles.');
  return size.map(Math.round);
}

// Solo el vocabulario de la vista. Se consume toda la entrada antes de abrir el visor.
// No se admiten DTD, instrucciones, CSS, enlaces, imágenes, referencias ni SVG anidados.
export function readStaticView(source, split = false) {
  check(typeof source === 'string' && Buffer.byteLength(source) <= 4 * 1024 * 1024,
    'La vista SVG debe ser texto de hasta 4 MiB.');
  const svg = source.replace(/^\s*<\?xml version="1.0" encoding="UTF-8"\?>/, '');
  check(!svg.includes('\0'));
  const stack = [], children = [];
  let root, child, pos = 0, count = 0;
  const token = /([^<]+)|<(\/)?([a-z]{1,8})([^<>]*)>/y;
  const attr = /\s+([\w-]+)\s*=\s*(?:"([^"<>]*)"|'([^'<>]*)')/y;
  while (pos < svg.length) {
    token.lastIndex = pos;
    const match = token.exec(svg);
    check(match);
    pos = token.lastIndex;
    const [,text,close,name,body] = match;
    if (text) {
      check(!text.trim() || (['text','tspan'].includes(stack.at(-1)) && text.length <= 16384));
      continue;
    }
    if (close) {
      check(!body.trim() && stack.pop() === name);
      if (split && stack.length === 1) {
        child.svg = svg.slice(child.start, pos);
        children.push(child);
      }
      continue;
    }
    check(++count <= 20000 && stack.length < 32 && (!root ? name === 'svg' : stack.length && shapes.has(name)));
    const fields = Object.create(null);
    let at = 0;
    for (;;) {
      attr.lastIndex = at;
      const item = attr.exec(body);
      if (!item) break;
      at = attr.lastIndex;
      const key = item[1], value = item[2] ?? item[3];
      check(!(key in fields));
      if (key === 'xmlns') check(name === 'svg' && value === 'http://www.w3.org/2000/svg');
      else if (key !== 'data-id') {
        check(attrs.has(key) && /^[\w\s.,#%()+-]*$/.test(value) && !/url\s*\(/i.test(value));
      }
      fields[key] = value;
    }
    const tail = body.slice(at).trim();
    check(!tail || tail === '/');
    if (!root) root = fields;
    else if (split && stack.length === 1) {
      child = {name, fields, start:pos - match[0].length, svg:match[0]};
      if (tail) children.push(child);
    } else if (split) {
      check(!('data-id' in fields), 'Vista con identificadores anidados. Usa la vista completa.');
    }
    if (!tail) stack.push(name);
  }
  check(root && !stack.length);
  return {input:svg, children, ...dimensions(root)};
}

function render(svg, format) {
  const {input, size} = readStaticView(svg);
  const [width,height] = rasterSize(size);
  const result = spawnSync('inkscape', ['--pipe','--export-type=' + format,'--export-area-page','--export-filename=-'], {
    input, timeout:15000, killSignal:'SIGKILL', maxBuffer:72*1024*1024, windowsHide:true,
    env:{...process.env, INKSCAPE_PROFILE_DIR:devNull, XDG_CONFIG_HOME:devNull, XDG_CACHE_HOME:devNull}
  });
  check(result.error?.code !== 'ENOENT', 'Para --preview-png, --png y --pdf necesitas Inkscape 1.x en PATH. También puedes usar --preview vista.svg.');
  check(result.error?.code !== 'ETIMEDOUT', 'La vista ' + format.toUpperCase() + ' superó 15 segundos. Prueba con menos elementos.');
  const bytes = result.stdout;
  if (format === 'pdf') {
    check(result.status === 0 && bytes?.subarray(0,5).toString() === '%PDF-' &&
      bytes.subarray(-32).toString().trimEnd().endsWith('%%EOF'), 'Inkscape no devolvió el PDF previsto.');
    return bytes;
  }
  check(result.status === 0 && bytes?.length >= 45 &&
    bytes.subarray(0,8).toString('hex') === '89504e470d0a1a0a' && bytes.toString('ascii',12,16) === 'IHDR' &&
    bytes.readUInt32BE(16) === width && bytes.readUInt32BE(20) === height &&
    bytes.subarray(-12).toString('hex') === '0000000049454e44ae426082',
    'Inkscape no devolvió la vista PNG prevista. Comprueba Inkscape 1.x o usa --preview vista.svg.');
  return bytes;
}

export const png = svg => render(svg, 'png');
export const pdf = svg => render(svg, 'pdf');
