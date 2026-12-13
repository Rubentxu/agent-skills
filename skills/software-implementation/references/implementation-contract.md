# Contrato de implementación

Entrada mínima: objetivo observable, criterios originales, revisión/candidato y ámbito, instrucciones aplicables, autoridad efectiva, presupuesto, destino y garantías asignadas. Reutilizar el contrato del host, no crear un segundo handoff. Un digest no concede permisos. En concurrencia, comprobar claim y generación mediante proveedor; no liberar por timeout ni escribir sobre trabajo ajeno. Diferenciar permisos de lectura, escritura, ejecución, red y publicación.

| Decisión | Autoridad |
| --- | --- |
| Objetivo, aceptación, prioridad y destino | Usuario/proyecto; Backlog si aplica |
| Coordinación, reservas, independencia de revisión | Supervisor/host si existe |
| Solución interna y detalle reversible | Implementador dentro del alcance |
| Evidencia de comportamiento | Código, comprobación y consumidor pertinentes |
| Guard y análisis estático | Asesoría; no veredicto de aceptación |
| Conocimiento durable | Proveedor autorizado; no memoria paralela |

Salida: reutilizar el formato de resultado existente. Devolver capacidad demostrada, revisión recuperable, criterios con evidencia y estado, limitaciones, operaciones pendientes, siguiente acción y aprendizaje candidato solo si aporta valor. Worker nunca cambia tablero ni publica por defecto; no declara Done. Autónomo no presume permisos ni aprobación independiente. NOT_RUN, PARTIAL y PENDING mantienen su significado. No exigir un documento adicional si el host ya tiene este registro.
