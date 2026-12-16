// Edición local sobre una sesión privada ya cargada. Si falla, descartar la sesión.
import { isDeepStrictEqual as equal } from 'node:util';

const check = (ok, message) => { if (!ok) throw Error(message); };
const byId = items => new Map(items.map(item => [item.id, item]));
const diff = (a, b) => [...new Set([...Object.keys(a), ...Object.keys(b)])]
  .filter(key => !equal(a[key], b[key]));

function snapshot(session) {
  const {elements, ...envelope} = JSON.parse(session.toJson());
  const semantic = byId(JSON.parse(session.semanticSnapshot()).elements);
  const scene = byId(elements);
  check(scene.size === elements.length, 'IDs repetidos en la escena');
  return {scene, semantic, envelope};
}

export function edit(session, operations) {
  check(Array.isArray(operations) && operations.length, 'Se espera una lista de cambios');
  const before = snapshot(session);
  const targets = new Map(), related = new Set();
  function editable(id) {
    const element = before.scene.get(id);
    check(element && !element.isDeleted, 'ID desconocido o eliminado: ' + id);
    check(!session.isLocked(id) && !(element.frameId && session.isLocked(element.frameId)),
      'Elemento o marco bloqueado: ' + id);
    check(before.semantic.get(id)?.capabilities.editable, 'Elemento no editable: ' + id);
    return element;
  }

  // Validar el lote completo antes de llamar a ningún método de escritura.
  for (const op of operations) {
    check(op && typeof op.id === 'string' && op.id.trim() && Object.keys(op).length === 2 &&
      (Object.hasOwn(op, 'text') || Object.hasOwn(op, 'move')),
      'Cada cambio requiere id y un único campo text o move');
    const {id, text, move} = op;
    check(!targets.has(id), 'ID repetido en los cambios: ' + id);
    const e = editable(id);
    if (Object.hasOwn(op, 'text')) {
      check(e.type === 'text' && typeof text === 'string', 'Se requiere un texto y su ID: ' + id);
      if (e.containerId) {
        const owner = editable(e.containerId);
        check(owner.boundElements?.some(b => b.type === 'text' && b.id === id),
          'Vínculo de texto incompleto: ' + id);
        related.add(owner.id);
      }
    } else {
      check(Array.isArray(move) && move.length === 2 && move.every(Number.isFinite),
        'Se espera move con [dx,dy] finitos: ' + id);
      check(!e.groupIds?.length && !['frame', 'magicframe'].includes(e.type),
        'No se desplazan marcos ni piezas de grupos: ' + id);
      check(!e.containerId && !e.startBinding && !e.endBinding,
        'Mueve el contenedor o el nodo de anclaje: ' + id);
    }
    targets.set(id, op);
  }
  // El motor puede recolocar una etiqueta y recalcular una flecha sin reescribirla.
  for (const id of [...targets.keys(), ...related]) {
    for (const ref of before.scene.get(id).boundElements ?? []) related.add(ref.id);
  }
  for (const {id, text, move} of targets.values()) {
    if (move) session.translate(id, ...move);
    else session.setText(id, text);
  }

  const after = snapshot(session);
  check(equal(before.envelope, after.envelope) &&
    equal([...before.scene.keys()], [...after.scene.keys()]), 'Cambió el documento o el orden de capas');
  const changed = [], indirect = [];
  for (const [id, e] of before.scene) {
    const result = after.scene.get(id);
    const op = targets.get(id);
    if (op?.move) {
      check(result.x === e.x + op.move[0] && result.y === e.y + op.move[1],
        'El desplazamiento no coincide: ' + id);
    } else if (op) {
      // El texto visible puede tener saltos introducidos por el ajuste al contenedor.
      check(session.textOf(id) === op.text, 'El texto no coincide: ' + id);
    }
    const fields = diff(e, result);
    const semantic = diff(before.semantic.get(id) ?? {}, after.semantic.get(id) ?? {});
    if (!fields.length && !semantic.length) continue;
    check(op || related.has(id), 'Cambio ajeno a la operación: ' + id);
    editable(id);
    const allowed = ['version', 'x', 'y', 'width', 'height'];
    if (op && !op.move) allowed.push('text', 'originalText');
    check(fields.every(key => allowed.includes(key)) &&
      semantic.every(key => ['bounds', 'heads', 'label'].includes(key)),
      'Cambio inesperado de propiedades o vínculos: ' + id);
    if (op) changed.push(id);
    else indirect.push({id, fields: fields.concat(semantic.map(key => 'semantic.' + key))});
  }
  return {changed, indirect};
}
