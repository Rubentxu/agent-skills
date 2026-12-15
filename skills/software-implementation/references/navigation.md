# Navegación HATEOAS-like

Si la acción está clara, omitir el router. Si hay una pregunta material, pasar una observación efímera al helper local `python3 scripts/affordances.py -`. Lee exclusivamente catálogos de la skill, no ejecuta herramientas ni inspecciona el proyecto. El host atribuye las observaciones; el helper no las certifica ni concede permisos.

Entrada schema_version 1: intent (feature, bug, refactor, contract, design, review, delivery); mode (worker, autonomous); authority (confirmed, unknown, conflict); budget (available, exhausted, unknown); operation (clear, adoptable, unresolved); context (sufficient, missing, stale, unknown); change (not-started, in-progress, candidate, unknown); verification (pending, sufficient, insufficient, unknown). need opcional: ID de una lente para la pregunta actual. available_skills: nombres observados por el host, no asumir instalación. signals: señales concretas del catálogo; no son pruebas ni permisos.

Prioridad: resolver autoridad → checkpoint si presupuesto agotado → adoptar/reconciliar operaciones → aclarar presupuesto → resolver contexto → recuperar candidato → verificar/entregar si candidato → lente focal si hay pregunta → ruta directa. Review/design no autorizan edición. Se devuelve una decisión advisory, _links con una referencia local read-lens y cero o más consider-skill pertinentes. Los enlaces no son comandos ni se siguen automáticamente. Seleccionar solo el proveedor que resuelve la duda; reobservar después, no ejecutar todos ni leer el catálogo entero. Una skill opcional ausente no implica bloqueo. Si need deja de ser material, retirarla de la observación.

Usa la señal `usability-research` solo cuando el objetivo incluye evaluar cómo se utiliza una interfaz. Con `need: quality-intelligence` o al verificar un candidato, el router puede sugerir `ux-research` si figura en `available_skills`. Un cambio de CSS por sí solo no activa un estudio.

[Catálogo de lentes](lens-registry.json) · [catálogo de skills](skill-registry.json) · [ejemplo rápido](../examples/fast-path.json) · [pregunta arquitectónica](../examples/architectural-question.json).
