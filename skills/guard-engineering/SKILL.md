---
name: guard-engineering
description: "Asesor de ingeniería no bloqueante con CogniCode Guard: observa alineamiento arquitectónico, responsabilidades, duplicación, smells, seams, connascence y evolución; facilita instalación/configuración autorizada, informa con evidencia y mide utilidad/coste sin añadir gates."
---

# Guard Engineering — Engineering Advisor

**Guard siempre es advisory en este workflow.** Nunca bloquear una tarea, merge, entrega o release por un hallazgo, severidad, error, ausencia o cobertura parcial de Guard. No activar check/policy gate, hooks de bloqueo, certificación obligatoria, promoción automática de reglas ni auto-fix. No ocultar los estados originales del analizador. Las garantías y permisos independientes que ya exige el proyecto permanecen vigentes.

## Autodescubrimiento y ruta mínima

1. Identificar proyecto, revisión/base, alcance, pregunta, autoridad e intención arquitectónica adoptada, si existe. Reutilizar observaciones compatibles; cambios triviales sin duda material no requieren escaneo.
2. Descubrir versión y catálogo real mediante guard_next_actions o el CLI next-actions y ayuda instalada. Elegir solo capacidades de observación anunciadas con permiso, precisión, precondiciones y coste compatibles. [Discovery](references/discovery.md).
3. Seleccionar una lente de ingeniería según la incertidumbre, no ejecutarlas todas. Guard produce candidatos y gaps; si no existe detector nativo, no simularlo. [Lentes](references/engineering-lenses.md).
4. Contrastar el hallazgo material mediante evidencia y, si está disponible, explain con su fingerprint. Separar hechos, inferencias, intención y cobertura. Nunca modificar código por un candidato sin autorización y comprobación técnica. [Informe](references/report.md).
5. Entregar un delta pequeño (nuevo, resuelto, existente o no comparable) y acciones opcionales. Registrar coste/valor en un checkpoint existente si hay observaciones reales; no exigir formularios. [Medición](references/measurement.md).

Ante petición de instalación/actualización o una capacidad material ausente, seguir [bootstrap-and-discovery](references/bootstrap-and-discovery.md). Elegir CLI o MCP según necesidad, reutilizar la instalación y configurar alcance mínimo. No activar gates ni hacer onboarding por tarea.

## Composición

El worker consume evidencia pertinente en su handoff o resultado; el supervisor no repite escaneos. Guard no es test runner, tracker, política de aceptación ni fuente de arquitectura alternativa para cognicode-diagrams. La skill code-quality-evidence-review puede contrastar hallazgos en una operación separada y autorizada. Backlog solo recibe propuestas accionables, deduplicadas y aceptadas por su autoridad; software-knowledge solo destila aprendizaje durable. No crear servicios, bases de datos, reglas, baselines, archivos de política ni tareas por defecto.

Si Guard falta, no es funcional o agota presupuesto: registrar NOT_RUN/PARTIAL/UNKNOWN según evidencia, y continuar el trabajo autorizado. No instalarlo automáticamente ni reducir una garantía independiente. [Evaluaciones](tests/skill-evals.md).
