# Coste de lectura del catálogo

Base [e4ae1c0](https://github.com/Rubentxu/agent-skills/commit/e4ae1c0c4b6e01ba86b19895f28f3aa3c6d513bf). Se comparan las mismas 29 skills. El objetivo es que un agente llegue a la decisión que le falta conservando los límites y pruebas que rigen su actuación.

| Texto contabilizado | Base | Revisión | Reducción |
|---|---:|---:|---:|
| Entradas completas en bytes UTF-8 | 179461 | 36063 | 79,9 % |
| Entradas completas en tokens estimados | 39545 | 8117 | 79,5 % |
| Entradas y un destino común por skill en tokens estimados | 67808 | 36380 | 46,3 % |
| Solo metadatos en tokens estimados | 2361 | 1816 | 23,1 % |

## Método y límites

Para reproducir el recuento usa `js-tiktoken@1.0.21`, `getEncoding("o200k_base").encode(text).length` por archivo UTF-8 sin recortar saltos de línea. Para metadatos toma el segmento entre los primeros dos delimitadores `---` sin incluirlos. Cada fila suma por separado la entrada y el primer enlace de la nueva lista que ya figuraba literalmente en la antigua. Usa el mismo destino completo en ambos casos, incluso cuando el agente solo necesitaría una sección. La selección es determinista y carece de ponderación por frecuencia. El contenido de esos destinos permanece intacto.

La suma representa una lectura por skill. Cada host decide qué activa, resume o reutiliza. No estima coste económico, latencia, caché ni tasa de aciertos de implementadores. La comparación con una sola guía nueva `when-*.md` por vez dio 72 de 72 recorridos por debajo de la entrada anterior. Abrir varias puede invertir esa ventaja. Las entradas y guías juntas ocupan 197521 bytes frente a los 179461 originales. Evita precargar directorios completos.

## Detalle en tokens estimados

| Skill | Entrada antes | Ahora | Con destino antes | Ahora | Destino común |
|---|---:|---:|---:|---:|---|
| [agent-context-audit](../skills/agent-context-audit/SKILL.md) | 869 | 231 | 2980 | 2342 | [01-diagnostico.md](../skills/agent-context-audit/references/01-diagnostico.md) |
| [agent-secretless](../skills/agent-secretless/SKILL.md) | 1717 | 287 | 2078 | 648 | [01-discovery-hypermedia.md](../skills/agent-secretless/references/01-discovery-hypermedia.md) |
| [agentchanges-review](../skills/agentchanges-review/SKILL.md) | 1298 | 303 | 2691 | 1696 | [01-review-loop.md](../skills/agentchanges-review/references/01-review-loop.md) |
| [backlog-agile-workflow](../skills/backlog-agile-workflow/SKILL.md) | 1624 | 308 | 1824 | 508 | [discovery.md](../skills/backlog-agile-workflow/references/lenses/discovery.md) |
| [begira](../skills/begira/SKILL.md) | 363 | 258 | 2943 | 2838 | [onboarding.md](../skills/begira/references/onboarding.md) |
| [code-quality-evidence-review](../skills/code-quality-evidence-review/SKILL.md) | 1122 | 254 | 2206 | 1338 | [01-evidence-workflow.md](../skills/code-quality-evidence-review/references/01-evidence-workflow.md) |
| [cognicode](../skills/cognicode/SKILL.md) | 565 | 224 | 1015 | 674 | [context.md](../skills/cognicode/references/context.md) |
| [cognicode-diagrams](../skills/cognicode-diagrams/SKILL.md) | 4419 | 342 | 5957 | 1880 | [session-preflight.md](../skills/cognicode-diagrams/references/session-preflight.md) |
| [delegated-task-loop](../skills/delegated-task-loop/SKILL.md) | 1104 | 313 | 2418 | 1627 | [handoff-engineering.md](../skills/delegated-task-loop/references/handoff-engineering.md) |
| [delivery-first-testing](../skills/delivery-first-testing/SKILL.md) | 1078 | 280 | 1946 | 1148 | [change-impact.md](../skills/delivery-first-testing/references/lenses/change-impact.md) |
| [distribution-first-release](../skills/distribution-first-release/SKILL.md) | 2240 | 300 | 2850 | 910 | [product-discovery.md](../skills/distribution-first-release/references/lenses/product-discovery.md) |
| [evolution-review](../skills/evolution-review/SKILL.md) | 975 | 235 | 2045 | 1305 | [check_review.py](../skills/evolution-review/scripts/check_review.py) |
| [gate-vocabulary-reachability](../skills/gate-vocabulary-reachability/SKILL.md) | 1790 | 224 | 3012 | 1446 | [worked-example.md](../skills/gate-vocabulary-reachability/worked-example.md) |
| [goldfish-review](../skills/goldfish-review/SKILL.md) | 820 | 222 | 1319 | 721 | [isolation.md](../skills/goldfish-review/references/isolation.md) |
| [guard-engineering](../skills/guard-engineering/SKILL.md) | 632 | 242 | 1185 | 795 | [engineering-lenses.md](../skills/guard-engineering/references/engineering-lenses.md) |
| [ikasforge-course-authoring](../skills/ikasforge-course-authoring/SKILL.md) | 2156 | 336 | 5326 | 3506 | [discovery.md](../skills/ikasforge-course-authoring/references/discovery.md) |
| [learning-game-html](../skills/learning-game-html/SKILL.md) | 971 | 241 | 1125 | 395 | [design-brief.md](../skills/learning-game-html/assets/design-brief.md) |
| [mosat-technology-learning](../skills/mosat-technology-learning/SKILL.md) | 1486 | 273 | 1858 | 645 | [01-source-strategy.md](../skills/mosat-technology-learning/references/01-source-strategy.md) |
| [nextdraw-authoring](../skills/nextdraw-authoring/SKILL.md) | 1125 | 265 | 1386 | 526 | [motion.md](../skills/nextdraw-authoring/references/lenses/motion.md) |
| [pipelinek-local-ci](../skills/pipelinek-local-ci/SKILL.md) | 1137 | 324 | 2047 | 1234 | [10-dsl-discovery.md](../skills/pipelinek-local-ci/references/10-dsl-discovery.md) |
| [playful-learning-design](../skills/playful-learning-design/SKILL.md) | 743 | 275 | 904 | 436 | [learner-context.md](../skills/playful-learning-design/references/lenses/learner-context.md) |
| [pure-functional-design](../skills/pure-functional-design/SKILL.md) | 3070 | 303 | 3495 | 728 | [adt-invariants.md](../skills/pure-functional-design/references/lenses/adt-invariants.md) |
| [retrospective-cycle-audit](../skills/retrospective-cycle-audit/SKILL.md) | 1958 | 269 | 2841 | 1152 | [01-reconstructing-the-cycle.md](../skills/retrospective-cycle-audit/references/01-reconstructing-the-cycle.md) |
| [saiakera-authoring](../skills/saiakera-authoring/SKILL.md) | 680 | 258 | 1744 | 1322 | [final-review.md](../skills/saiakera-authoring/references/final-review.md) |
| [software-implementation](../skills/software-implementation/SKILL.md) | 1347 | 333 | 2348 | 1334 | [preventive-review.md](../skills/software-implementation/references/lenses/preventive-review.md) |
| [software-knowledge](../skills/software-knowledge/SKILL.md) | 1004 | 291 | 2297 | 1584 | [knowledge-home.md](../skills/software-knowledge/references/knowledge-home.md) |
| [supervised-task-loop](../skills/supervised-task-loop/SKILL.md) | 1050 | 294 | 2513 | 1757 | [02-session-contract.md](../skills/supervised-task-loop/references/02-session-contract.md) |
| [technical-task-design](../skills/technical-task-design/SKILL.md) | 990 | 326 | 1844 | 1180 | [refine-existing.md](../skills/technical-task-design/references/refine-existing.md) |
| [ux-research](../skills/ux-research/SKILL.md) | 1212 | 306 | 1611 | 705 | [journey.md](../skills/ux-research/references/lenses/journey.md) |

## Cómo comprobar que el recorte sirve

- Prueba en una sesión nueva una tarea ya completa. El resultado correcto puede ser dejarla intacta. Si falta un contraejemplo, añade solo ese delta. Ante dos extracciones exige dueño por símbolo y verifica el consumidor conjunto.
- En una sesión de implementación comprueba que la revisión preventiva ocurre antes de editar. Ante un cambio asíncrono exige evidencia de orden, reloj y rechazo donde sean observables. Separa caracterización y regresión.
- En una revisión denegada o sin permisos comprueba que los enlaces disponibles no llevan al agente a producir efectos. Si ya hay evidencia suficiente comprueba que deja de leer.
- Para un piloto de ejecución fija tarea, revisión, modelo, presupuesto y verificador por pareja. Alterna orden en sesiones independientes. Mide documentos abiertos y repetidos, consumo real disponible, tiempo hasta primera prueba útil, errores detectados, regresiones y aceptación en destino. Evalúa también peticiones cercanas que no deberían activar una skill. Esta revisión mide contenido y contratos locales. Los casos con modelos quedan fuera de esas cifras.

## Referencias de diseño

- [Agent Skills](https://agentskills.io/skill-creation/best-practices) y [Anthropic](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) orientan la separación entre instrucciones frecuentes y material especializado. Las preguntas comunes enlazan el destino directamente.
- [Codex](https://developers.openai.com/codex/skills/) explica la activación progresiva. Mantén nombre y descripción discriminativos y mide el host concreto antes de extrapolar.
- [Fielding](https://roy.gbiv.com/untangled/2008/rest-apis-must-be-hypertext-driven) y [RFC 8288](https://www.rfc-editor.org/rfc/rfc8288.html) inspiran la navegación por relaciones. Aquí son pistas locales con título y destino. El agente aporta el estado observado y los selectores nativos del producto conservan la autoridad operativa.
