# Composición con el ecosistema

Descubrir por nombre/descripción en el host, no importar módulos ni enlazar rutas entre skills. La instalación de esta skill es independiente. Las skills nuevas de contexto y asesoría se usan solo si están disponibles y operativas; ninguna sustituye contratos existentes.

| Necesidad | Proveedor candidato |
| --- | --- |
| Tarea, AC/DoD y aceptación | backlog-agile-workflow |
| Coordinación, handoff, continuidad | delegated-task-loop / supervised-task-loop |
| Contexto de código y relaciones | cognicode / cognicode-diagrams |
| Contratos, decisiones y memoria | software-knowledge |
| Diseño funcional y abstracciones | pure-functional-design |
| Drift, calidad, duplicación y responsabilidades | guard-engineering / code-quality-evidence-review |
| Usabilidad observada, descubrimiento y fricción en una tarea de interfaz | ux-research si el host la ofrece y la pregunta exige evaluar el recorrido |
| Verificación y ejecución | delivery-first-testing / pipelinek-local-ci si es el runner |
| Revisión independiente / diff | goldfish-review / agentchanges-review según autoridad |
| Falsos éxitos y recuperación | retrospective-cycle-audit |
| Distribución y credenciales | distribution-first-release / agent-secretless según destino |
| Vocabulario de autorización | gate-vocabulary-reachability |
| Tecnología desconocida / contexto costoso | mosat-technology-learning / agent-context-audit |
| Producto educativo y juegos HTML | playful-learning-design / learning-game-html |

No llamar al supervisor ni al tracker como paso interno obligatorio: sus contratos ya gobiernan. El router sugiere especialistas por pregunta, no administra coordinación. No generar roles nuevos por cada proveedor; el worker puede seguir una referencia cuando está autorizado. Goldfish requiere independencia real; el implementador no se atribuye esa revisión. CogniCode-only de diagramas prohíbe fallback de lectura durante esa investigación; Guard es operación advisory separada y nunca fuente de aristas. Conservar evidencia y referencias en los registros vigentes; no exportar código ni datos privados.

## Disponibilidad y adopción

Descubrir las capacidades reales en el host, no solo el nombre de la skill. Al iniciar un objetivo, si el usuario pide habilitar CogniCode/Guard o existe una necesidad técnica material, reutilizar el inventario del supervisor o localizar los proveedores por nombre. Si falta la skill, indicar su instalación selectiva desde Rubentxu/agent-skills (solo con autorización); si falta el binario/registro MCP, pedir a la skill correspondiente su lente bootstrap-and-discovery. No copiar comandos ni validadores de otra skill. La instalación o modificación del host es una operación separada, autorizada y reconciliada con su propietario; en concurrencia, el supervisor coordina un único actor de setup, los workers reutilizan su resultado. No ejecutar preflights repetidos ni bloquear una tarea ordinaria por ausencia, fallo o rechazo. No confundir instalación con capacidad comprobada. Guard sigue advisory, CogniCode-only mantiene su contrato estricto cuando se elige esa investigación.
