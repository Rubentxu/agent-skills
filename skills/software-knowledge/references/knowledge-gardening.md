# Knowledge Gardening: mantenimiento por cambios relevantes

Activar ante cambio de instrucciones, renombre de módulo, contrato afectado, error recurrente de descubrimiento o reorganización. No ejecutar auditoría global por cada tarea ni impedir entrega independiente.

- Instruction diff: comparar políticas observadas antes/después mediante instruction_audit compare. Identificar altas/bajas, cambios de ámbito, regla o referencia; el agente decide equivalencia, relajación/refuerzo y conflicto con autoridad. Revisar destinos y precedencia real.
- Routing drift: comprobar referencias y caminos de descubrimiento con inventario autorizado; ausencia en cobertura parcial es UNKNOWN. Sondas representativas antes/después.
- Knowledge/authority drift: architecture-review con changedPaths y evidencias autorizadas, diff entre snapshots del mismo proyecto; un hash distinto requiere revisión, no prueba de obsolescencia. No inferir propiedad por directorio.
- Duplicados y huérfanos: reconcile/map-candidates, síntesis por agente con fuentes; no inventar aristas ni fusionar por similitud sola.
- Incidente: distinguir regla inexistente, no descubierta, ambigua, ignorada, tarea deficiente o capacidad insuficiente. Corregir el problema más local; no inflar AGENTS.md automáticamente. Preferir enforcement técnico existente cuando proceda.
- Aprendizaje negativo: checkpoint/reconcile con evidencia, alcance y aplicabilidad; STORE/REFINE/LINK/CONFLICT/SUPERSEDE/SKIP. Steward autorizado decide escritura, Backlog/Home es autoridad; no crear ledger de deuda ni tareas por cada observación.
- Evaluar utilidad con protocolo operativo existente. No añadir suites de regresión de producto ni un daemon.

Si el cambio no requiere mantenimiento, SKIP. Si una fuente no está disponible, declarar PARTIAL y continuar trabajo independiente. Las correcciones de políticas requieren autorización y conservación descritas en instruction-architecture.
