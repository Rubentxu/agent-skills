# Rubentxu / agent-skill

Colección modular de **skills para agentes de IA**, mantenidas por separado e instalables individualmente desde un único repositorio.

> Cada skill es autocontenida: sus instrucciones, referencias, ejemplos, scripts y pruebas viven en `skills/<nombre>/`. Ninguna depende de archivos de otra skill.

## Navegar por preguntas

Lee la entrada de la skill activa. Aplica sus restricciones y elige la pregunta que corresponde al dato que falta. Si la evidencia ya permite actuar, continúa. Tras cada resultado revisa qué queda pendiente. Los enlaces orientan la lectura. Los permisos, el estado observado y las capacidades anunciadas por el producto determinan las acciones posibles.

En una copia del catálogo puedes filtrar los enlaces sin cargar el contenido de las guías en la conversación.

```sh
python3 scripts/skill_routes.py technical-task-design --query tipos
python3 scripts/skill_routes.py technical-task-design --seen references/code.md --limit 2
python3 scripts/skill_routes.py nextdraw-authoring --query diagrama
```

El selector opcional devuelve hasta tres enlaces locales por defecto. Busca palabras completas en títulos y rutas, sin distinguir acentos. Con consulta también examina los índices `when-*.md` enlazados en la entrada. Si devuelve una lista vacía, reformula la consulta o usa el selector específico de la skill. No ejecuta operaciones ni mantiene estado. La instalación individual funciona sin este script.

Para mantener el catálogo, conserva en la entrada el caso habitual, las restricciones críticas y el criterio de salida. Enlaza directamente las decisiones frecuentes y separa los casos especiales por pregunta. Prueba tanto el acierto como el rechazo de una ruta y mide el texto acumulado para resolverla. [Medición por skill y límites](docs/skill-navigation-study.md).

## Catálogo

| Skill | Propósito | Estado |
| --- | --- | --- |
| [`saiakera-authoring`](skills/saiakera-authoring/SKILL.md) | Dirección y revisión de vídeo, animación y lecciones. Selección de herramientas por su aportación al resultado. | [Revisión del montaje](skills/saiakera-authoring/references/final-review.md) · [Casos de evaluación](skills/saiakera-authoring/tests/delivery-prompts.md) |
| [`nextdraw-authoring`](skills/nextdraw-authoring/SKILL.md) | Crea y edita dibujos, diagramas y presentaciones en NextDraw con plantillas, figuras de informe y publicación por marcos. | Disponible · [Motor local](skills/nextdraw-authoring/references/runtime.md) · [Ejemplos](skills/nextdraw-authoring/examples) |
| [`begira`](skills/begira/SKILL.md) | Observación autorizada, diagnóstico, UX y contexto cognitivo con Begira. | Disponible (piloto pendiente) · [Manual](skills/begira/references/manual.md) |
| [`ux-research`](skills/ux-research/SKILL.md) | Aprende a usar una aplicación, realiza una tarea y evalúa su experiencia de usuario con evidencia. Distingue exploración del agente, sesiones humanas y verificación asistida. | Disponible · [Instalación](skills/ux-research/references/installation.md) · [Campaña de NextDraw](skills/ux-research/references/lenses/campaign.md) · [Pruebas web en segundo plano](skills/ux-research/references/lenses/background.md) |
| [`ikasforge-course-authoring`](skills/ikasforge-course-authoring/SKILL.md) | Autoría, validación, empaquetado, distribución y evolución de cursos interactivos IkasForge mediante CLI/MCP y descubrimiento progresivo. | Disponible (piloto de agente pendiente) |
| [`evolution-review`](skills/evolution-review/SKILL.md) | Contrasta evolutivos con su intención, detecta falsos verdes y bloqueos de mejoras y verifica la coherencia de evidencias antes del cierre. |
| [`code-quality-evidence-review`](skills/code-quality-evidence-review/SKILL.md) | Auditoría transversal de calidad con evidencia verificable, hallazgos reproducibles y herramientas opcionales para 12 dimensiones. | Disponible |
| [`cognicode`](skills/cognicode/SKILL.md) | Contexto estructurado e impacto bajo demanda mediante capacidades CLI/MCP observadas. | Disponible (integración; UAT de agente pendiente) |
| [`guard-engineering`](skills/guard-engineering/SKILL.md) | Asesoría arquitectónica no bloqueante, lentes de ingeniería y medición opcional de valor/coste. | Disponible (integración; UAT de agente pendiente) |
| [`cognicode-diagrams`](skills/cognicode-diagrams/SKILL.md) | Investigación exclusivamente con CogniCode CLI/MCP, C4 y atlas HATEOAS; evolución planificada a informes agent-first, lenguaje ubicuo DDD y vistas moldables para personas y agentes. | Disponible (C4 y editorial); Report Thinking planificado |
| [`delivery-first-testing`](skills/delivery-first-testing/SKILL.md) | Orquestación de testing orientado a valor: perfiles elegibles V0–V4, preflight, presupuesto total y reserva de entrega, corte de opcionales, adaptación a recursos, reutilización de evidencia, ejecución local con corte real, preflight declarativo y optimización de gates opt-in. | Disponible (router) |
| [`pure-functional-design`](skills/pure-functional-design/SKILL.md) | Diseño y refactorización funcional en Rust/Kotlin: descubrimiento del dominio, ADTs, invariantes, separación de efectos, algoritmos y vertical slices mediante lentes bajo demanda. | Disponible (router + lentes Rust/Kotlin) |
| [`goldfish-review`](skills/goldfish-review/SKILL.md) | Revisión adversarial de diseños con agentes de contexto nuevo, contratos puros y fingerprints sin dependencia del plugin EGM. | Disponible; aislamiento condicionado al host |
| [`software-knowledge`](skills/software-knowledge/SKILL.md) | Conocimiento navegable con Zettels, búsqueda y grafo acotados, auditoría y alineamiento de AGENTS.md, routing de políticas/dominios y mantenimiento; compatible con Backlog y Markdown. | Disponible (primer incremento) |
| [`backlog-agile-workflow`](skills/backlog-agile-workflow/SKILL.md) | Gestión ágil y conversión de ROADMAP/ADR/SPEC/hitos a propuestas de tareas priorizadas, trazables y reconciliables sin duplicación. | Disponible (router y proyector) |
| [`distribution-first-release`](skills/distribution-first-release/SKILL.md) | Releases orientadas al consumidor: binarios instalables, higiene Git, source archives, SBOM/checksums, verificación de instalación y lentes HATEOAS-like. | Disponible (router + auditor) |
| [`pipelinek-local-ci`](skills/pipelinek-local-ci/SKILL.md) | Diseña/revisa/migra `pipeline.kts` y opera CI/CD local; revisión y descubrimiento de solo lectura, bootstrap autorizado y cierre específico por modo. | Disponible |
| [`agent-secretless`](skills/agent-secretless/SKILL.md) | Opera Agent Secretless Vault como control plane de credenciales: descubre capacidades por `asv agent discover --json`, ejecuta trabajo secretless y diagnostica instalación sin exponer secretos. | Disponible |
| [`mosat-technology-learning`](skills/mosat-technology-learning/SKILL.md) | Investigación y aprendizaje tecnológico con MOSAT: perspectivas disciplina/proceso/producto, 7P, fichas trazables, modelos sistémicos, validación y gaps agent-first. | Disponible |
| [`playful-learning-design`](skills/playful-learning-design/SKILL.md) | Diseña experiencias educativas gamificadas con objetivos, errores frecuentes, aprendizaje activo, motivación ética y lentes de autodescubrimiento. | Disponible (router + 8 lentes) |
| [`learning-game-html`](skills/learning-game-html/SKILL.md) | Construye y refina juegos educativos HTML visuales, interactivos, accesibles y offline, con QA de navegador, persistencia y 9 lentes. | Disponible (router + 9 lentes) |
| [`agentchanges-review`](skills/agentchanges-review/SKILL.md) | Revisa diffs entre refs con agentchanges: notas ancladas por hash de contenido, elección de kind/status, previsualización, aplicación y verificación de parches sin perder al revisor de vista. | Disponible |
| [`gate-vocabulary-reachability`](skills/gate-vocabulary-reachability/SKILL.md) | Audita que cada elemento del vocabulario de autorización declarado sea alcanzable desde el código de producción, y que los defaults sean fail-closed: enumera acciones, roles, permisos y códigos, y separa los que se construyen de los que solo existen en el mapa o en tests. | Disponible (auditor) |
| [`retrospective-cycle-audit`](skills/retrospective-cycle-audit/SKILL.md) | Investiga un ciclo ya escrito antes de continuar: reconstruye lo hecho, delimita el radio de impacto, formula hipótesis y las refuta primero, caza falsos éxitos y tests que no pueden fallar, y corrige solo lo confirmado. | Disponible |
| [`agent-context-audit`](skills/agent-context-audit/SKILL.md) | Audita carga fija, contenido bajo demanda y tamaños de fuentes por separado; compara bytes/palabras y tokens estimados sin presumir activación. | Disponible (router + medidor) |
| [`supervised-task-loop`](skills/supervised-task-loop/SKILL.md) | Bucle supervisado de sesiones de agente: una sesión por tarea con contexto en cero, handoff en el tablero como único estado entre sesiones, medición por sesión y liberación de recursos; distingue workspace agéntico, home repo y directorio del run. | Disponible (runtime + pipeline) |
| [`technical-task-design`](skills/technical-task-design/SKILL.md) | Diseña tareas técnicas portables con decisiones de implementación, anclajes, referencias visuales y comprobaciones para agentes de capacidad limitada. |
| [`software-implementation`](skills/software-implementation/SKILL.md) | Revisión preventiva antes de elegir dónde editar, quince lentes y selección automática por señales observadas. | Disponible (router; piloto de agentes pendiente) |
| [`delegated-task-loop`](skills/delegated-task-loop/SKILL.md) | Delegación nativa con ruta mínima basada en readiness observado, ayuda breve/guiada, medidor opcional y composición de Backlog, conocimiento y revisión independiente. | Disponible (observación, contratos y evaluación; canaries pendientes) |

Consulta el README de [la skill genérica de calidad](skills/code-quality-evidence-review/README.md) y la [skill CogniCode](skills/cognicode-diagrams/README.md). **La skill antigua `cognicode-quality-investigator` ha sido retirada**; no usar sus instrucciones, rutas ni fallback de lectura directa. Las herramientas de terceros descritas en sus anexos **no se instalan automáticamente**.

## Instrucciones y telemetría proporcionadas al trabajo

Las entradas principales conservan objetivo, autoridad, invariantes y cierre; las recetas se
leen según la decisión pendiente. La ayuda breve o guiada cambia la explicación, no los
permisos, los criterios de aceptación ni las revisiones exigidas. Una tarea suficientemente
preparada puede completar el preflight en el mismo implementador antes de escribir.

Los medidores distinguen consumo acumulado, contexto por petición, caché, tiempo global y
tiempos concurrentes. Los datos no observados siguen siendo desconocidos. La nueva métrica
de supervisor requiere un esquema de uso declarado; `context_tokens_max` es un alias
nullable de entrada observada, con [compatibilidad documentada](skills/supervised-task-loop/references/03-measurement.md).

La comparación estática de entradas usa palabras y bytes, no solo líneas. Una reducción de
texto no acredita por sí sola mejora de productividad: los pilotos opcionales reutilizan
evidencia y presupuestos existentes, sin añadir un gate de entrega.

## Instalación

Las skills de inteligencia de código incluyen onboarding opcional de sus motores: [CogniCode](skills/cognicode/references/bootstrap-and-discovery.md) y [Guard](skills/guard-engineering/references/bootstrap-and-discovery.md). Instalar una skill no instala binarios ni configura MCP automáticamente. Reutilizar el gestor y cliente existentes, verificar versión/plataforma/funcionamiento y activar solo con autorización. Guard permanece no bloqueante.

```bash
# Consultar skills descubiertas en el repositorio público
npx skills add Rubentxu/agent-skill --list

# Instalar solo la skill de calidad en OpenCode, en el proyecto actual
npx skills add Rubentxu/agent-skill --skill code-quality-evidence-review --agent opencode

# Dibujos, diagramas y presentaciones editables en NextDraw
npx skills add Rubentxu/agent-skills --skill nextdraw-authoring

# Observación y diagnóstico con Begira
npx skills add Rubentxu/agent-skills --skill begira

# Evaluación de uso y recorridos en aplicaciones reales
npx skills add Rubentxu/agent-skills --skill ux-research

# Guía del implementador (instalación independiente)
npx skills add Rubentxu/agent-skills --skill software-implementation --agent opencode

# Contexto e informes de ingeniería (no instala los motores ni activa gates)
npx skills add Rubentxu/agent-skills --skill cognicode --skill guard-engineering --agent opencode

# Crear diagramas C4 con CogniCode CLI/MCP (futuras lentes extensibles)
npx skills add Rubentxu/agent-skill --skill cognicode-diagrams --agent opencode

# Orquestar tests rápidos, UAT efímeros y regresiones mínimas
npx skills add Rubentxu/agent-skill --skill delivery-first-testing --agent opencode

# Diseñar y refactorizar Rust/Kotlin con programación funcional pura
npx skills add Rubentxu/agent-skill --skill pure-functional-design --agent opencode

# Revisión de diseños con Goldfish nativo
npx skills add Rubentxu/agent-skills --skill goldfish-review --agent opencode

# Gestionar flujo ágil local-first con Backlog.md CLI
npx skills add Rubentxu/agent-skill --skill backlog-agile-workflow --agent opencode

# Auditar/presentar releases sin subir fuentes ni morralla
npx skills add Rubentxu/agent-skill --skill distribution-first-release --agent opencode

# Crear/operar CI local con PipelineK
npx skills add Rubentxu/agent-skill --skill pipelinek-local-ci --agent opencode

# Usar Agent Secretless Vault como control plane de credenciales
npx skills add Rubentxu/agent-skill --skill agent-secretless --agent opencode

# Aprender o caracterizar una tecnología con MOSAT
npx skills add Rubentxu/agent-skill --skill mosat-technology-learning --agent opencode

# Revisar diffs con notas ancladas y parches verificados
npx skills add Rubentxu/agent-skill --skill agentchanges-review --agent opencode

# Diseñar experiencias de aprendizaje gamificadas
npx skills add Rubentxu/agent-skill --skill playful-learning-design --agent opencode

# Construir juegos educativos HTML interactivos, visuales y offline
npx skills add Rubentxu/agent-skill --skill learning-game-html --agent opencode

# Auditar que el vocabulario de autorización sea alcanzable de verdad
npx skills add Rubentxu/agent-skill --skill gate-vocabulary-reachability --agent opencode

# Reconstruir y refutar un ciclo ya escrito antes de continuar
npx skills add Rubentxu/agent-skill --skill retrospective-cycle-audit --agent opencode

# O instalar la skill genérica globalmente en OpenCode
npx skills add Rubentxu/agent-skill --skill code-quality-evidence-review --agent opencode --global
```

La instalación presupone que el repositorio ya se ha publicado en GitHub y que se utiliza una versión compatible del CLI `skills`. Si la forma de instalación del agente cambia, consulta la documentación oficial del agente y de [skills.sh](https://skills.sh/).

Para instalar la skill de conocimiento de forma independiente:

```bash
npx skills add Rubentxu/agent-skills --skill software-knowledge
```

Para crear y distribuir cursos IkasForge:

```bash
npx skills add Rubentxu/agent-skills --skill ikasforge-course-authoring
```

La skill no instala el Core ni configura MCP. Consulta su [guía](skills/ikasforge-course-authoring/README.md).

## Estructura y convenciones

```text
agent-skill/
├── README.md                         # Catálogo e instalación
├── CONTRIBUTING.md                   # Convenciones y proceso de cambios
├── .github/workflows/validate.yml    # Validación de la colección
├── scripts/validate_skills.py         # Validador de manifiestos y rutas
└── skills/
    ├── code-quality-evidence-review/
        ├── SKILL.md                   # Punto de entrada de la skill
        ├── README.md                  # Manual independiente
        ├── references/                # Playbooks y anexos bajo demanda
        ├── assets/                    # Plantillas
        ├── examples/                  # Ejemplos sintéticos
        ├── scripts/                   # Utilidades opcionales
        └── tests/                     # Pruebas y evaluaciones
    ├── pipelinek-local-ci/
    │   ├── SKILL.md                   # CI local agent-first con PipelineK
    │   ├── README.md
    │   ├── references/                # Bootstrap, decision tree, Jenkins mapping, authoring y diagnóstico
    │   ├── examples/                  # Starters reales Gradle/Maven/Node/Rust/Python/Go/Jenkins-familiar
    │   └── tests/                     # Evaluaciones manuales de activación
    ├── gate-vocabulary-reachability/
    │   ├── SKILL.md                   # Auditoría del vocabulario de autorización
    │   ├── README.md
    │   ├── references/                # Árbol de decisión, extracción, alcance y defaults fail-closed
    │   ├── scripts/                   # Auditor de alcanzabilidad
    │   ├── worked-example.md          # Caso trabajado
    │   └── tests/                     # Pruebas y evaluaciones de activación
    ├── retrospective-cycle-audit/
    │   ├── SKILL.md                   # Auditoría retrospectiva de un ciclo ya escrito
    │   ├── README.md
    │   ├── references/                # Reconstrucción, falsación, falsos éxitos y cierre
    │   ├── worked-example.md          # Caso trabajado
    │   └── tests/                     # Evaluaciones manuales de activación
    └── agent-context-audit/
        ├── SKILL.md                   # Auditoría del presupuesto de contexto del harness
        ├── README.md
        ├── references/                # Diagnóstico, inventario, recetas y rúbrica
        ├── scripts/                   # Medidor de carga estática (sólo lectura)
        └── tests/                     # Pruebas del medidor y evaluaciones de activación
```

Una nueva skill se añade exclusivamente como `skills/<slug>/`, con `SKILL.md` y front matter `name` (igual al slug) y `description` no vacíos. No muevas referencias a una carpeta compartida salvo que exista una razón de producto justificada: las skills deben poder distribuirse de forma independiente. Utiliza referencias **relativas al directorio de la propia skill**.

`goldfish-review` es instalable de forma independiente. `backlog-agile-workflow` solo recomienda su uso si está disponible; el aislamiento conversacional requiere agentes nativos nuevos en el host. No instala EGM oficial.

## Publicación

Consulta [PUBLISHING.md](PUBLISHING.md) para publicar actualizaciones en el repositorio público existente. La publicación en skills.sh depende de que la skill sea descubierta por el instalador; no se considera completada por la mera creación del repositorio.

## Autoría en NextDraw

Pide «Dibuja en NextDraw el proceso de entrega con una rama de error y dame el editable» o «Explica en tres diapositivas de NextDraw por qué necesitamos una cola». Para diagramas con títulos, cuerpos y medidas exactas usa [maquetación y conexiones por ID](skills/nextdraw-authoring/references/lenses/precision.md). Para localizar cruces, medir tinta o generar miniaturas consulta la [revisión por ID y marco](skills/nextdraw-authoring/references/lenses/review.md). La [guía del motor local](skills/nextdraw-authoring/references/runtime.md) cubre el ajuste puntual de copias y las vistas SVG o PNG sin servidor MCP. Instalar la skill no descarga NextDraw. Para evaluar la experiencia de la aplicación usa el recorrido de UX.

Para reutilizar el mismo diagrama en la presentación y el informe, adapta el [guion de tarjetas, filas y tablas](skills/nextdraw-authoring/references/lenses/layout.md). La [publicación por marcos](skills/nextdraw-authoring/references/lenses/publish.md) conserva editables y produce figuras, PNG y un PDF por lotes.

## Prueba de experiencia de usuario

Con [ux-research](skills/ux-research/README.md) instalada y acceso interactivo al producto, prueba a pedirle al agente «Aprende a utilizar NextDraw, crea una animación y dime qué mejorarías de su experiencia de usuario». El primer intento usa las señales visibles de la aplicación. La comprobación posterior distingue la reproducción, el archivo recuperable y las mejoras propuestas. Para pruebas con servicios locales, consulta los [adaptadores opcionales](skills/ux-research/references/lenses/adapters.md). Para una evaluación completa en Linux pide «Prepara y prueba NextDraw en segundo plano». Para explorar una distribución web sin ocupar el escritorio, usa el [laboratorio con Podman, Qwen y Dexter opcional](skills/ux-research/references/lenses/background.md).

## Verificaciones locales

```bash
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -p 'test_*.py'
python3 -m unittest discover -s skills/goldfish-review/tests -p 'test_*.py'
python3 -m unittest discover -s skills/code-quality-evidence-review/tests -p 'test_*.py'
python3 -m unittest discover -s skills/cognicode-diagrams/tests -p 'test_*.py'
python3 -m unittest discover -s skills/guard-engineering/tests -p 'test_*.py'
python3 -m unittest discover -s skills/nextdraw-authoring/tests -p 'test_*.py'
python3 -m unittest discover -s skills/ux-research/tests -p 'test_*.py'
python3 -m unittest discover -s skills/software-implementation/tests -p 'test_*.py'
python3 -m unittest discover -s skills/delivery-first-testing/tests -p 'test_*.py'
python3 -m unittest discover -s skills/pure-functional-design/tests -p 'test_*.py'
python3 -m unittest discover -s skills/distribution-first-release/tests -p 'test_*.py'
python3 -m unittest discover -s skills/playful-learning-design/tests -p 'test_*.py'
python3 -m unittest discover -s skills/learning-game-html/tests -p 'test_*.py'
python3 -m unittest discover -s skills/gate-vocabulary-reachability/tests -p 'test_*.py'
python3 -m unittest discover -s skills/agent-context-audit/tests -p 'test_*.py'
```

El workflow de GitHub Actions ejecuta estas comprobaciones para cada PR y push. Los tests de una skill nueva deben registrarse en CI cuando se añada. El validador rechaza además una skill que traiga scripts sin pruebas: una utilidad sin test es una afirmación que nadie comprueba.

## Licencia

Antes de habilitar contribuciones externas o redistribución bajo términos de código abierto, el propietario debe seleccionar y añadir una licencia explícita. La visibilidad pública del repositorio por sí sola no define permisos de reutilización. Las herramientas enlazadas tienen licencias independientes.

## Plugin Claude Code opcional: contexto Backlog.md + Groma.md

`plugins/backlog-context` usa hooks Claude Code para consultar propietarios arquitectónicos de archivos leídos mediante `groma view` y sugerir reconciliación de archivos modificados con Backlog, sin escribir tareas ni arrancar servidores. Requiere Node >=22 y configuración voluntaria del plugin (`claude plugin marketplace add Rubentxu/agent-skills` y `claude plugin install backlog-context@rubentxu-agent-skills`); no sustituye la [skill portable](skills/backlog-agile-workflow/SKILL.md). Ver [guía de instalación y límites](plugins/backlog-context/README.md).

## Saiakera authoring

Install selectively: `npx skills add Rubentxu/agent-skills --skill saiakera-authoring`. For an existing cut, start with [final review](skills/saiakera-authoring/references/final-review.md). For a missing capability, check [runtime dependencies](skills/saiakera-authoring/references/runtime-dependencies.md). Installation of the runtime is separate.
