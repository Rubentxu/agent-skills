// Rutas numéricas locales. Ningún ID, nombre o ruta del manifiesto se usa como ruta de disco.
import {createHash} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {statSync, lstatSync, readFileSync, writeFileSync} from 'node:fs';
import {join, resolve} from 'node:path';
import {png, pdf, childId, readStaticView} from './png.mjs';

export const sha = bytes => createHash('sha256').update(bytes).digest('hex');

// El peso es una convención de la proyección. Nunca modifica el texto editable.
export function emphasize(svg, bold) {
  const {input,children} = readStaticView(svg,true);
  const ids = new Set(bold), seen = new Set();
  let start = 0, out = '';
  for (const part of children) {
    const id = childId(part);
    if (part.name !== 'text' || !ids.has(id)) continue;
    seen.add(id);
    const tag = part.svg.slice(0,part.svg.indexOf('>')+1);
    const next = Object.hasOwn(part.fields,'font-weight')
      ? tag.replace(/\sfont-weight=(?:"[^"]*"|'[^']*')/, ' font-weight="700"')
      : tag.replace('<text ', '<text font-weight="700" ');
    out += input.slice(start,part.start) + next;
    start = part.start+tag.length;
  }
  if (seen.size !== ids.size) throw Error('Hay IDs de bold sin texto visible en la vista.');
  // Una traslación ida y vuelta puede convertir 513.84 en 513.8400000000001.
  // Normalizar sólo coordenadas de la proyección, nunca texto, IDs ni editables.
  return (out + input.slice(start)).replace(/<[^>]*>/g, tag => tag.replace(
    / (?:x|y|points|d|transform|cx|cy|x1|y1|x2|y2)="[^"]*"/g,
    field => field.replace(/-?\d+\.\d+(?:[eE][+-]?\d+)?/g, n => String(Number(Number(n).toFixed(8))))));
}

function previousBatch(dir) {
  if (!dir) return;
  const file = join(dir,'manifest.json'), stat = lstatSync(file);
  if (!stat.isFile() || stat.size > 4*1024*1024) throw Error('Manifiesto previo no válido.');
  const result = JSON.parse(readFileSync(file,'utf8'));
  if (result.schema !== 'nextdraw-authoring/publish/1' || !Array.isArray(result.slides) ||
      result.slides.length > 64) throw Error('No se reconoce el formato de --previous.');
  return result;
}

function cached(dir, prefix, format, digest) {
  if (!digest) return;
  try {
    const file = join(dir,prefix+'.'+format);
    const stat = lstatSync(file);
    if (!stat.isFile() || stat.size > 72*1024*1024) return;
    const bytes = readFileSync(file);
    if (sha(bytes) === digest) return bytes;
  } catch { /* Una copia ausente o dañada se vuelve a generar. */ }
}

// La versión del visor no detecta una sustitución de fuentes. Sin Fontconfig
// se sigue publicando, pero no se reutilizan páginas rasterizadas ni PDF.
function fontSignature() {
  const result = spawnSync('fc-list',['-f','%{file}\n'],{encoding:'utf8',timeout:5000});
  if (result.status !== 0 || !result.stdout.trim()) return null;
  try {
    const paths = new Set(result.stdout.trimEnd().split('\n'));
    const files = [...paths].sort().map(path => {
      const {size,mtimeMs} = statSync(path);
      return [path,size,mtimeMs];
    });
    const matches = [];
    for (const style of ['Regular','Bold']) {
      const match = spawnSync('fc-match',['-s','-f','%{file}\n','Liberation Sans:style='+style],
        {timeout:3000,encoding:'utf8'});
      if (match.status !== 0 || !match.stdout.trim()) return null;
      matches.push(match.stdout);
    }
    const {FONTCONFIG_FILE,FONTCONFIG_PATH,LANG,LC_ALL} = process.env;
    return sha(JSON.stringify([files,matches,FONTCONFIG_FILE,FONTCONFIG_PATH,LANG,LC_ALL]));
  } catch { return null; }
}

export function outputs(v, manifest) {
  const prior = previousBatch(v.previous), pages = [];
  if (v.png || v.pdf) {
    const probe = spawnSync('inkscape',['--version'],{timeout:5000,encoding:'utf8'});
    if (probe.status !== 0 || !probe.stdout?.trim()) throw Error('Se requiere Inkscape 1.x para --png y --pdf.');
    manifest.fontSignature = fontSignature();
    manifest.renderer = probe.stdout.trim().slice(0,160);
  }
  const save = (name,data) => {
    writeFileSync(join(v.dest,name), data, {flag:'wx'});
    return sha(data);
  };
  const path = (kind,i) => kind+'/'+String(i+1).padStart(2,'0');
  function emit(i, kind, id, data, svg) {
    const prefix = path(kind,i);
    const hashes = {nextdraw:save(prefix+'.nextdraw',data), svg:save(prefix+'.svg',svg)};
    const row = {prefix,sha256:hashes,reused:[]};
    const j = prior?.slides.findIndex(s => s.frame === id) ?? -1;
    const previous = prior?.slides[j]?.[kind];
    const same = previous?.sha256?.svg === hashes.svg && prior.build === manifest.build &&
      prior.renderer === manifest.renderer && manifest.fontSignature && prior.fontSignature === manifest.fontSignature;
    for (const [format,draw] of [['png',png],['pdf',pdf]]) {
      if (!v[format] || (format === 'pdf' && kind !== 'slides')) continue;
      const copy = same && cached(v.previous,path(kind,j),format,previous.sha256[format]);
      if (copy) row.reused.push(format);
      const name = prefix+'.'+format;
      hashes[format] = save(name,copy || draw(svg));
      if (format === 'pdf') pages.push(resolve(v.dest,name));
    }
    return row;
  }
  function finish() {
    if (pages.length) {
      const file = resolve(v.dest,'presentation.pdf');
      const result = spawnSync('pdfunite',[...pages,file],{timeout:30000,killSignal:'SIGKILL'});
      if (result.status !== 0 || !lstatSync(file).size)
        throw Error('No se pudo unir el PDF con pdfunite (Poppler). Revisa la instalación o quita --pdf.');
      manifest.pdfSha256 = sha(readFileSync(file));
    }
    save('manifest.json', JSON.stringify(manifest,null,2)+'\n');
  }
  return {save,emit,finish};
}
