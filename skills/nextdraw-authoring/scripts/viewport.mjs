// Proyección de la vista estática de NextDraw. Conserva las coordenadas del documento.
import {childId, readStaticView} from './png.mjs';

function frameView(elements, id, children, paper) {
  if (typeof paper !== 'string' || !/^#(?:[\da-f]{3}|[\da-f]{6})$/i.test(paper))
    throw Error('Se requiere un color de fondo hexadecimal RGB para la vista de marco.');
  const frame = elements.find(e => e.id === id);
  if (!id || frame?.kind !== 'frame') throw Error('Se necesita el ID de un marco existente.');
  const {x,y,width,height,angle} = frame.bounds;
  if (angle !== 0 || ![x,y,width,height].every(Number.isFinite) || width < 1 || height < 1)
    throw Error('El marco debe tener medidas válidas y estar sin rotación. Usa la vista completa.');
  const members = new Set(elements.filter(e => e.frame === id).map(e => e.id));
  const seen = new Set(), body = [];
  // El exportador emite un fondo blanco, títulos de marco sin ID y varios trazos por objeto.
  // Pertenencia explícita, incluso cuando dos marcos ocupan las mismas coordenadas.
  for (const part of children) {
    const key = childId(part);
    if (members.has(key)) {
      body.push(part.svg);
      seen.add(key);
    }
  }
  if (!members.size || seen.size !== members.size)
    throw Error('Marco vacío o con elementos que no se pueden aislar. Usa la vista completa.');
  const background = '<rect x="'+x+'" y="'+y+'" width="'+width+'" height="'+height+'" fill="'+paper+'"/>';
  return {size:[width,height], box:[x,y,width,height], body:[background,...body]};
}

export function viewport(svg, elements, {frame, maxWidth, paper='#ffffff'} = {}) {
  if (frame === undefined && maxWidth === undefined) return svg;
  if (maxWidth !== undefined && (!/^[1-9]\d{0,3}$/.test(String(maxWidth)) || Number(maxWidth) > 8192))
    throw Error('El ancho máximo de la vista debe ser un entero entre 1 y 8192 px.');
  const {size, box, children} = readStaticView(svg, true);
  const view = frame === undefined
    ? {size, box, body:children.map(child => child.svg)}
    : frameView(elements, frame, children, paper);
  const [w,h] = view.size, width = Math.min(w, maxWidth ?? w), height = h*(width/w);
  if (height < 1) throw Error('La vista tendría menos de un píxel de alto. Aumenta el ancho máximo.');
  return '<svg xmlns="http://www.w3.org/2000/svg" width="'+width+'" height="'+height+
    '" viewBox="'+view.box.join(' ')+'">\n'+view.body.join('\n')+'\n</svg>';
}
