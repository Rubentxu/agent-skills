// Primero las cajas definitivas, luego los enlaces. Usa el contrato propio de connectElements.
export function connect(session, requests) {
  if (!Array.isArray(requests) || !requests.length) throw Error('--connect espera una lista de conexiones');
  const index = new Map(JSON.parse(session.semanticSnapshot()).elements.map(e => [e.id, e]));
  const arrows = [];
  for (const [i, edge] of requests.entries()) {
    const {sourceId, targetId, id} = edge ?? {};
    const path = 'connect['+i+'] '+id+' ('+sourceId+' → '+targetId+')';
    try {
      if (!id || index.has(id) || arrows.includes(id)) throw Error('ID vacío o repetido');
      if (sourceId === targetId) throw Error('Se requieren dos figuras distintas');
      for (const key of [sourceId,targetId]) {
        const node = index.get(key);
        if (!node?.capabilities.editable || node.locked || index.get(node.frame)?.locked)
          throw Error('ID ausente o bloqueado: '+key);
      }
      const result = JSON.parse(session.connectElements(JSON.stringify(edge)));
      if (result.id !== id) throw Error('ID inesperado');
      arrows.push(id);
    } catch (error) {
      throw Error(path+' · '+error.message);
    }
  }
  return {arrows};
}
