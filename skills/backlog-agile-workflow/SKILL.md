---
name: backlog-agile-workflow
description: "Gestiona tareas, decisiones y entregas con Backlog.md: captura, priorización, ejecución, cierre, coordinación entre agentes y recuperación de bloqueos. Usa la tarea y su aceptación para elegir el trabajo y evita seguimiento paralelo."
---

# Backlog Agile Workflow

Usa CLI/MCP del Backlog del Home Repo observado. Conserva IDs e historial. Evita editar Markdown gestionado, crear otro tablero, instalar, configurar, borrar o archivar automáticamente. Antes de efectos comprueba autoridad, autoCommit, remoteOperations, hooks y onStatusChange. Ante escrituras compartidas aplica coordinación y publicación.

En concurrencia exige claim común y fencing vigente. Un timeout conserva reservas. Para tareas técnicas usa technical-task-design. En evolutivos contrasta alcance original e importado con evolution-review. Cierra solo con AC/DoD y evidencia vigente del destino. NOT_RUN o contradicción mantienen pendiente la obligación.

Consulta solo lo que falte.

- [¿Dónde está la autoridad?](references/lenses/discovery.md)
- [¿Qué falta concretar?](references/lenses/refinement.md)
- [¿Hay otro escritor?](references/lenses/multi-agent-coordination.md)
- [¿Se puede cerrar?](references/lenses/verification.md)
- [¿Cómo validar efectos, evolución y cierre externo?](references/when-contrato.md)
- [¿Qué operación corresponde al estado del tablero?](references/when-operaciones.md)
