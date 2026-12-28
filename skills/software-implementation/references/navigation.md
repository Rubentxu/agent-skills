# Navegación HATEOAS-like

Si la acción está clara, se puede omitir el router y realizar directamente la revisión preventiva antes de elegir dónde editar. Si hay una pregunta material, pasar una observación efímera al helper local `python3 scripts/affordances.py -`. Lee exclusivamente catálogos de la skill, no ejecuta herramientas ni inspecciona el proyecto. El host atribuye las observaciones; el helper no las certifica ni concede permisos.

Entrada schema_version 1: intent (feature, bug, refactor, contract, design, review, delivery); mode (worker, autonomous); authority (confirmed, unknown, conflict); budget (available, exhausted, unknown); operation (clear, adoptable, unresolved); context (sufficient, missing, stale, unknown); change (not-started, in-progress, candidate, unknown); verification (pending, sufficient, insufficient, unknown). need opcional: ID de una lente para la pregunta actual. available_skills: nombres observados por el host, no asumir instalación. signals: señales concretas del catálogo; no son pruebas ni permisos.

Prioridad: resolver autoridad → checkpoint si presupuesto agotado → adoptar/reconciliar operaciones → aclarar presupuesto → resolver contexto → recuperar candidato → verificar/entregar si candidato → lente focal si hay pregunta → para cambios de código, decisión de ubicación → implementación. Review/design no autorizan edición. Se devuelve una decisión advisory, _links con una o varias referencias locales read-lens y cero o más consider-skill pertinentes. El implementador aplica las referencias locales preventivas seleccionadas. Ningún enlace ejecuta comandos ni proveedores. Seleccionar solo el proveedor que resuelve la duda; reobservar después, no ejecutar todos ni leer el catálogo entero. Una skill opcional ausente no implica bloqueo. Si need deja de ser material, retirarla de la observación.

Usa la señal `usability-research` solo cuando el objetivo incluye evaluar cómo se utiliza una interfaz. Con `need: quality-intelligence` o al verificar un candidato, el router puede sugerir `ux-research` si figura en `available_skills`. Un cambio de CSS por sí solo no activa un estudio.

[Catálogo de lentes](lens-registry.json) · [catálogo de skills](skill-registry.json) · [ejemplo rápido](../examples/fast-path.json) · [pregunta arquitectónica](../examples/architectural-question.json).

## Decisión de ubicación

Para feature, bug, refactor y contract, el campo opcional `placement` omitido equivale a `pending`. El router devuelve `resolve-need` y la [revisión preventiva](lenses/preventive-review.md). El llamador aplica las preguntas al código real. Si profundiza mediante `need`, retira el campo una vez resuelta la duda. Al volver indica `reuse` (reutilizar), `extend` (ampliar aquí), `prepare` (refactorización preparatoria) o `separate` (segregar). Reserva `out-of-scope` para un cambio imprescindible fuera de autoridad. Una oportunidad opcional no detiene la tarea.

Los clientes anteriores que reenvíen el mismo estado sin decisión repetirán la consulta. Véase [ejemplo tras revisión](../examples/after-review.json). No persistir una decisión para otra tarea. Invalidarla si cambia el alcance, el responsable, el contrato o la evidencia pertinente. El script recomienda rutas sobre datos declarados. No inspecciona el código ni certifica que se realizó la revisión.

## Activación local

En una edición con placement pendiente, omite need o usa preventive-review. El selector conserva la revisión general y agrega una sola lectura local por lente según [las señales observadas](lenses/preventive-review.md#activación-por-señales), con matched_signals ordenadas. Una consulta explícita a otra lente resuelve solo esa duda. Retira need y vuelve a la revisión antes de decidir. Tras decidir, informa placement y reutiliza el resultado. Una orden de lectura, un candidato listo o una autoridad insuficiente no inician esta ruta. Véase [ejemplo](../examples/preventive-signals.json).
