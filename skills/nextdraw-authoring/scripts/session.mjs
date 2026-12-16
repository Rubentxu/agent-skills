// Ciclo compartido por el editor local y la publicación de marcos.
import {isDeepStrictEqual} from 'node:util';

const ensure = (ok, message) => { if (!ok) throw Error(message); };

export function load(session, data) {
  const report = JSON.parse(session.loadJsonWithReport(data));
  ensure(report.outcomes?.length === 0, 'Revisar importación antes de guardar: ' +
    JSON.stringify(report.outcomes?.slice(0, 3)));
}

export function orbit(session, answer) {
  // Conserva los dos destinos. Sólo ajusta las flechas de la nueva operación.
  ensure(!answer.replayed, 'No cambiar anclajes en una repetición');
  const ids = new Set(answer.arrows);
  for (const e of JSON.parse(session.semanticSnapshot()).elements) {
    if (!ids.has(e.id)) continue;
    for (const end of ['start','end']) session.setArrowFocus(e.id, end, 0, 8, 'orbit', e.bindings[end]);
  }
}

export function checkAdjustments(v, answer, elements, reopened, warnings) {
  if (v.orbit) {
    const byId = new Map(JSON.parse(reopened.toJson()).elements.map(e => [e.id, e]));
    for (const id of answer.arrows) {
      const arrow = byId.get(id);
      for (const end of ['startBinding','endBinding']) {
        ensure(arrow?.[end]?.mode === 'orbit', 'Revisar --orbit en ' + id + ' ' + end);
      }
    }
  }
  if (v.resize) {
    const bounds = new Map(elements.map(e => [e.id, e.bounds]));
    for (const raw of v.resize) {
      const [id, , , width, height] = JSON.parse(raw);
      const b = bounds.get(id);
      if (b && (b.width !== width || b.height !== height)) {
        warnings.push(id + ' mide ' + b.width + ' × ' + b.height + ' tras --resize. Revisa --inspect-id ' + id);
      }
    }
  }
}

export function reopen(work, reopened) {
  const data = work.toJson();
  load(reopened, data);
  const elements = JSON.parse(reopened.semanticSnapshot()).elements;
  ensure(isDeepStrictEqual(JSON.parse(work.semanticSnapshot()).elements, elements),
    'La reapertura cambió la escena');
  return {data,elements};
}
