# Kanban — transiciones reales, sin autorizaciones administrativas extra

1. Consultar estados configurados y `backlog task view <id> --json` antes de escribir, revalidando ante concurrencia real.
2. **Iniciar:** con permiso de edición, estado válido y dependencias funcionales satisfechas. No exigir cupo WIP ni un `task list` global como precondición de esta skill.
3. **WIP:** aconsejar terminar antes de abrir más. El preflight estricto de `board_crud.py` se usa **solo por petición expresa del proyecto**; su `BLOCKED` no es un bloqueo técnico de Backlog.md.
4. **Progresar:** cambiar estados y notas cuando reflejen trabajo real, sin inventar bloqueos para ajustar métricas.
5. **Finalizar:** verificar AC/DoD pertinentes con evidencia, registrar resumen breve y mover al estado final. No exigir gates de gestión ni referencias externas.
6. **Reabrir:** cuando el resultado deje de satisfacer realmente el contrato, preservando historia e inspeccionando dependencias técnicas.
7. Revisar callbacks `onStatusChange`, efectos Git y permisos según riesgos reales de cada operación; releer el estado después de mutar.

`board_crud.py` propone argumentos; sus simulaciones optativas de WIP o evidencia no sustituyen la CLI ni el juicio técnico.

En terminal, los contadores completos son necesarios, no suficientes. Contrastar alcance de entrega, AC/DoD originales y evidencia primaria vigente. Si hay discrepancia, no proponer ni ejecutar cierre; preservar trabajo parcial y consultar verificación. No archivar como completado un cierre contradicho.

## Estado de producto y estado operativo

Respetar columnas configuradas. Si el equipo quiere más visibilidad, usar etiquetas opcionales de vocabulario cerrado: workflow:fast|standard|critical|research|release|recovery; phase:refinement|planning|implementation|verification|review|integration|certification; wait:gate|resource|dependency|authority|review. Eliminar etiquetas obsoletas al cambiar fase/espera, conservar etiquetas ajenas; si no hay información, no inferirla. Una etiqueta no satisface dependencias, no otorga autoridad ni libera un claim. Usar borradores nativos para refinamiento; no exigir columnas nuevas.

AC/DoD son el contrato, plan/notes contienen enfoque y hechos materiales, references contienen punteros a candidato y evidencia, final-summary expresa valor y límites. Registrar fase, causa de espera y próxima acción cuando cambie la decisión disponible; no escribir por cada lectura o heartbeat. Los eventos existentes de coordinación gobiernan reservas y candidatos. Agrupar cambios compatibles dentro del CAS existente; si no hay coordinación global, usar CLI nativa autorizada. No modificar frontmatter manualmente. Un refiner puede proponer cambios de alcance; solo autoridad efectiva los aprueba. Una aceptación técnica delegada se contrasta y registra por quien tenga permiso; nunca Done por etiqueta.
