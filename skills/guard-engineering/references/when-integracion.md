# ¿Cómo medir valor y combinar herramientas?

**Guard siempre es advisory en este workflow.** Nunca bloquear una tarea, merge, entrega o release por un hallazgo, severidad, error, ausencia o cobertura parcial de Guard. No activar check/policy gate, hooks de bloqueo, certificación obligatoria, promoción automática de reglas ni auto-fix. No ocultar los estados originales del analizador. Las garantías y permisos independientes que ya exige el proyecto permanecen vigentes.

Entrega un delta pequeño (nuevo, resuelto, existente o no comparable) y acciones opcionales. Registrar coste/valor en un checkpoint existente si hay observaciones reales; no exigir formularios. [Medición](measurement.md).

Ante petición de instalación/actualización o una capacidad material ausente, seguir [bootstrap-and-discovery](bootstrap-and-discovery.md). Elegir CLI o MCP según necesidad, reutilizar la instalación y configurar alcance mínimo. No activar gates ni hacer onboarding por tarea.

## Composición

El worker consume evidencia pertinente en su handoff o resultado; el supervisor no repite escaneos. Guard no es test runner, tracker, política de aceptación ni fuente de arquitectura alternativa para cognicode-diagrams. La skill code-quality-evidence-review puede contrastar hallazgos en una operación separada y autorizada. Backlog solo recibe propuestas accionables, deduplicadas y aceptadas por su autoridad; software-knowledge solo destila aprendizaje durable. No crear servicios, bases de datos, reglas, baselines, archivos de política ni tareas por defecto.

Si Guard falta, no es funcional o agota presupuesto: registrar NOT_RUN/PARTIAL/UNKNOWN según evidencia, y continuar el trabajo autorizado. No instalarlo automáticamente ni reducir una garantía independiente. [Evaluaciones](../tests/skill-evals.md).
