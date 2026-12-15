---
name: cognicode-diagrams
description: "Investiga la arquitectura implementada con CogniCode CLI/MCP mediante preguntas, pruebas de capacidades por lenguaje y evidencia estructurada; produce Mermaid, Structurizr, LikeC4 y atlas en workspace externo."
---

# CogniCode Diagrams — decisiones verificables

**Regla principal:** investigar exclusivamente mediante capacidades **estructuradas** de CogniCode CLI/MCP orientadas a símbolos, relaciones y contexto de código. **No sustituir** una capacidad pertinente por búsquedas textuales o lecturas completas por comodidad. **No usar documentación** del repositorio como evidencia arquitectónica, aunque CogniCode la encuentre. El diagrama refleja **código implementado**, no README, ADR, propuestas ni roadmaps.

## Límites obligatorios

- Ni agente ni **SUBAGENTES** pueden leer, listar, buscar o ejecutar directamente archivos del checkout (código, configuración, manifiestos, tests, ADR, documentación) con shell, Git, editor, GitHub, otro indexador o un agente explorador. Solo **CogniCode CLI/MCP** investiga la implementación.
- **PROYECTORES** Mermaid, Kroki, Structurizr, LikeC4 y Markmap consumen únicamente artefactos derivados bajo `~/.cognicode-diagrams/`. Nunca montan o investigan el repositorio.
- `read_file(raw)` y `search_content` **no pueden reconstruir arquitectura** cuando falle el análisis estructurado. La búsqueda textual solo localiza candidatos que requieren confirmación estructurada; solicitar código **por símbolo** cuando sea posible. **Esta skill no permite modos alternativos de lectura del checkout**, aunque el agente o usuario propongan un atajo. Solo CogniCode accede al código objetivo. Para otro tipo de operación se sale expresamente de esta skill; jamás se mezcla con su investigación ni se usa como evidencia.
- Sin CogniCode: `BLOCKED`; sin evidencia suficiente: `PARTIAL/UNKNOWN`. No suplir con lectura directa, documentos ni inferencias convertidas en hechos. No modificar CogniCode.

## Protocolo de decisión, obligatorio antes de modelar

1. **Pregunta concreta** con símbolo o ámbito, lenguaje y plano: ¿entrada ejecutable, responsabilidad, colaborador, interacción, almacenamiento o frontera?
2. **Descubrimiento real**: ayuda/capabilities si el CLI instalado las admite o MCP `initialize` + `tools/list` paginado y schemas. **Anunciada ≠ funcional**. Leer obligatoriamente metadatos `requires_graph`, `requires_persistence`, `stability`, prerequisites y limitations por tool.
3. **Preflight por lenguaje y sesión**, antes de prometer C4: contrastar registro de la versión instalada; comprobar identidad del proceso MCP y base del grafo. Si `tools/list` no trae la capacidad necesaria, reiniciar con `--profile full` antes de declarar ausencia. `No graph available` = precondición no satisfecha, **no** lenguaje/tool unsupported. [Procedimiento](references/session-preflight.md).
4. **Comprobación por lenguaje sobre símbolo real**: índice, identidad, ubicación, contexto, relación pertinente y cobertura/limitaciones. Guardar `probes[lenguaje]` por cada capacidad: un éxito de Rust no certifica Kotlin. El fallo del grafo general no significa «Kotlin incompatible».
5. **Elección de una capacidad pertinente** según [research-protocol.md](references/research-protocol.md), sin invocarlas todas. Preferir respuestas estructuradas; usar lo ya obtenido si basta.
6. **Evidencia y cobertura antes de dibujar**: cada elemento/arista vincula pregunta, consulta-respuesta CogniCode, símbolos, relación, plano y limitaciones. Comprobar con CogniCode los **archivos omitidos** y su relevancia para la vista; si son esenciales o desconocidos, `PARTIAL/UNKNOWN`. El agente interpreta pero no eleva inferencias a hechos.
7. **Fin acotado**: si no hay progreso, probar otra capacidad estructurada relevante o cerrar pregunta `PARTIAL/UNKNOWN`. Más detalle = nueva pregunta y consultas concretas; jamás bucles sin valor.

`scripts/affordances.py` aplica las decisiones puras de `scripts/research_protocol.py`: un `graph_ready`/`claim_coverage=verified` declarado **no** permite saltarse el registro verificable de la pregunta. El helper no ejecuta CogniCode ni certifica autenticidad de sus respuestas.

## Navegación y salidas

- Investigación: [preflight de sesión](references/session-preflight.md) → [protocolo](references/research-protocol.md) → [consulta](references/scan.md) → [trazabilidad](references/evidence.md) → [lente C4](references/lenses/c4.md) → formato elegido.
- [Registro de lentes](references/lens-registry.json): `c4` está `ready`; `class`, `use-case` y `vertical-slice` siguen `planned`. [Extensión](references/extend-lenses.md).
- [Workspace externo](references/workspace.md), [validación](references/validate.md), [proyectores](references/projectors.md), [navegación](references/navigation.md) y [bootstrap autorizado](references/bootstrap.md). Traducción/preview/atlas **no** verifican arquitectura.
- [Contrato vinculante](references/investigation-contract.md); [evaluaciones](tests/skill-evals.md) y [tests](tests/test_research_protocol.py).

`VERIFIED` solo en el alcance realmente comprobado; de lo contrario `PARTIAL`, `BLOCKED`, `FAILED` o `UNSUPPORTED`. Las pruebas puras no equivalen a UAT con un agente real y CogniCode conectado.

## Autodescubrimiento editorial sobre evidencia CogniCode

El router existente `scripts/affordances.py` admite `intent=editorial` y descubre el siguiente enlace: `inspect-editorial-evidence` → `render-editorial` → `link-editorial-atlas` → `build-atlas` → `open-editorial` → `finish`. El agente observa el estado después de cada paso; no inventa disponibilidad, versiones, claims o consultas. `scripts/editorial.py --check` comprueba la vista y el ledger externo sin escribir. `--link-atlas` enlaza las salidas al informe derivado existente; `atlas.py sync` sigue siendo el único integrador del atlas. La certificación de presentación **no** acredita frescura/alcance del código.

El router semántico admite `topology`, `dependencies` (IN/OUT **solo del subgrafo seleccionado**) y `traceability` (claim visible), `--focus` por símbolo y perfiles externos. `pattern=auto` elige según el tipo de pregunta, pero **no** descubre componentes ni ejecuta herramientas por sí solo. Para `change_impact`, `dependency_structure` y `traceable_decomposition`, el agente descubre capacidades estructuradas pertinentes en **su CogniCode instalado**, las sondea por lenguaje y consulta solo si faltan hechos. [Protocolo y patrones](references/editorial.md).

## Report Thinking y lenguaje moldable — Term Card + Symbol Passport (READY)

**MVP implementado:** `intent=report` en el router HATEOAS actual y [report_thinking.py](scripts/report_thinking.py) producen dos proyecciones desde **el mismo ledger CogniCode**: JSON pequeño para agentes y Markdown en lenguaje sencillo para humanos. `--kind term-card --context <context_id> --term <term_id>` recupera un término de `evidence/terms.json` (en HOME), y `--kind symbol-passport --symbol <symbol_id>` exige una entidad realmente corroborada por una query estructurada CogniCode. El estado `candidate` jamás equivale a `accepted`: este último requiere `curator` humano. Dos contextos DDD que compartan término no se fusionan. Si hay ambigüedad, mostrar ID técnico y contextos posibles, no escoger al azar.

**Workflow:** investigación CogniCode ya existente → `scripts/report_thinking.py --check` → render JSON/Markdown → `scripts/atlas.py sync` → `finish`. Ningún proyector lee código/config/documentos, usa `grep`, ni deduce semántica desde el repositorio. Un `query_id` solo no corrobora identidad: debe identificar símbolo o arista y sus extremos. Las etiquetas humanas no cambian el ID técnico ni convierten intención curada en implementación. [Guía operativa y límites](references/report-thinking.md).

**M3 implementado:** [navegación moldable](references/moldable-navigation.md) con `intent=moldable`, `scripts/moldable_views.py --symbol <symbol_id> [--context <id>]`, salidas HTML/JSON en HOME y enlaces desde el atlas. Selecciona **solo** pasaportes, fichas DDD y diagramas C4 editoriales que ya existen, tienen la identidad acreditada y están vinculados mediante claims CogniCode. `--check` no escribe. También disponible: los nodos del SVG/HTML C4 editorial muestran un nombre DDD aceptado (o candidato rotulado) mediante `editorial.py --context <id>` y enlazan de vuelta a páginas moldables existentes y actuales. El `symbol_id` técnico permanece en metadatos, tooltip y tabla. Sin contexto, un homónimo ambiguo conserva su identificador técnico. No se inventan relaciones, análisis de impacto ni rutas alternativas de lectura.

**M4 disponible:** [Change Impact Brief](references/change-impact.md) para preparar un cambio concreto (`intent=report`, `report.kind=change-impact`) con evidencia CogniCode, flechas estructurales entrantes/salientes, **usos localizados acreditados (que no son aristas)**, los hechos de impacto que declara el motor, posibles consumidores marcados como **HIPÓTESIS**, las afirmaciones que no se pudieron corroborar y los límites de las consultas que lo sostienen, dudas y preguntas enfocadas. Genera JSON para agentes y Markdown para novatos; puede enlazarse desde la ficha moldable y el atlas. Nunca certifica impacto runtime ni concede permiso de edición. **M5 disponible:** [Context Capsules](references/context-capsules.md) generan handoff JSON + Markdown para un agente receptor desde un M4 reproyectado con evidencias CogniCode. Incluyen contexto DDD, relaciones limitadas, claims/queries, hipótesis, preguntas pendientes y contrato `PAUSED_NO_FALLBACK`; **el receptor debe revalidar con CogniCode, nunca leer archivos directamente**. `intent=handoff` usa el router actual. **M6 disponible:** `context_capsule.py --next [--research-snapshot <archivo-HOME>]` reutiliza el protocolo `research_protocol.decide` para seleccionar **una única pregunta/capacidad** del CogniCode instalado, con sondeos por lenguaje y sin lectores de archivos. La cápsula debe coincidir con el ledger, y ningún estado observado se convierte en prueba de runtime por sí solo. [Uso y límites](references/context-capsules.md#m6--siguiente-pregunta-del-agente-receptor-disponible). Las búsquedas moldables automáticas generales y narrativas guiadas siguen planificadas. Los nodos sin ficha vigente no son enlaces. [Roadmap](references/moldable-knowledge.md).

## Proyección editorial opcional — criterios de diagram-design

Para explicar una topología C4 ya investigada con claridad visual, seleccionar **primero el significado**, después la representación. C4 técnico sigue siendo la autoridad de modelo; una vista editorial HTML/SVG es **otra proyección del mismo ledger**, no una nueva fuente de verdad. **No copiar 45 tipos, no releer checkout ni usar Mermaid como evidencia.**

- Publicar la vista como dato, no solo como imagen: escribir la selección en `lenses/c4/reports/<vista>.atlas.json` (afirmaciones, pregunta `C1|C2|C3`, clase C4 de cada elemento y, optativo, `exclude_test_origin` para publicar lo test como hueco con motivo en vez de dibujarlo) y derivarla con `python3 scripts/c4_view.py --repo <raíz explícita> --view <vista> --emit`, que deja `lenses/c4/views/<vista>.json` con elementos, relaciones, huecos, base y sumas. [La vista derivada](references/lenses/c4.md#la-vista-derivada-que-es-dato).
- Ejecutar `python3 scripts/editorial.py --repo <raíz explícita> --view <id>` **solo** para una vista C4 de implementación con entidades y `graph_edge` acreditadas por queries existentes; ninguna `reference_link` se eleva a arista.
- Generar la página de explicación guiada con `python3 scripts/explanation.py --workspace <ws> --out <ws>/navigation/explicacion.html` (CGH-286): guía de lentes, contenedores con papel como lectura, cadenas C3, C1 honesto y lo no sabido, desde el ledger y las notas opcionales.
- La proyección limita 2–9 nodos, 12 aristas y 5 conexiones por nodo; no omite elementos para caber, sino que rechaza selecciones demasiado grandes. `PARTIAL/UNKNOWN` se muestra si la cobertura no es completa.
- Añadir ambos resultados `*.editorial.svg` y `*.editorial.html` al `*.atlas.json` existente; sincronizar Markmap. El HTML se sirve aislado por CSP, no ejecuta JS ni requiere contenedor. Los perfiles opcionales `--profile` se leen exclusivamente de `~/.cognicode-diagrams/profiles/`, con contrastes verificados; la elección de tema no cambia la evidencia.
- Para dependencias, secuencias o UML cuyas lentes siguen `planned`, no prometer soporte. Si una tabla responde igual de bien, no dibujar.

[Router, contrato, límites y uso](references/editorial.md). La salida editorial no convierte `RENDERED` en `IMPLEMENTATION_GROUNDED`.

## Atlas incremental y visual thinking (obligatorio)

- **Durante** la investigación, registrar cada consulta y cada afirmación con el registro en cuanto se observa —el payload son los hechos, la forma la sella el script y el identificador no se elige a mano—: `python3 scripts/record.py query --repo <raiz> --payload <fichero|->` y `python3 scripts/record.py claim --repo <raiz> --payload <fichero|->`. La afirmación se registra después de las consultas que cita; cada registro deja publicado el veredicto derivado. Sincronizar el atlas **tras cada observación útil**, antes de crear diagramas: `python3 scripts/atlas.py sync --repo <raiz>`.
- **Antes de publicar el ledger**, comprobarlo: `python3 scripts/evidence.py --repo <raiz> --check` dice, afirmación por afirmación, **qué sostiene la evidencia y qué falta**, y falla cuando una afirmación dice `OBSERVED_CODE` y ninguna consulta la corrobora. Con `--emit` deja el veredicto derivado junto al ledger, para que se publique con la afirmación y no solo la afirmación. Lo que el writer escribió (`provenance`) y lo que las consultas corroboran son dos hechos distintos, y los dos se publican. [Contrato de evidencia](references/evidence.md#la-forma-que-es-una-sola).
- **Cada vista nueva** vincula `claim_ids` con sus fuentes y renders reales en `lenses/<lens>/reports/<vista>.atlas.json`; sincronizar de nuevo. Reutilizar todos los recursos generados sin duplicar ni reinterpretar conocimiento.
- En Agent Teams un integrador único consolida el ledger y actualiza el atlas mientras otros agentes investigan/renderizan vistas independientes. No hay escrituras simultáneas al mismo ledger ni una base de datos añadida.
- Renderizar HTML Markmap al revisar visualmente o al cerrar un bloque, **no en cada consulta**. El atlas ofrece navegación `símbolo → claim → evidencia → proyecciones`; no sustituye el grafo CogniCode ni certifica frescura del código. Una selección que no pasa la validación de manifiesto no se enlaza y no bloquea el resto: `atlas sync` la reporta en `view_errors` (vista y claim) y publica el resto; la selección conserva sus huecos en la vista derivada de C4. [Contrato operativo](references/knowledge-atlas.md).

## Procedencia visual, taxonomía y vistas honestas

La skill clasifica **solo conceptos respaldados** mediante `claim.category`: `system`, `module`, `surface`, `external`, `store`, `signal`, `coverage`, `glossary` o `symbol`. Estas categorías son opt-in, **no** nuevas consultas obligatorias ni inferencias a partir de archivos/renderers. Para cada entidad se conserva `claim_id`, `query_ids`, `plane=static|runtime|deployment` y `coverage=complete|partial|unknown`; una observación que ninguna consulta corrobora se publica como **observada y sin corroborar**, que no es lo mismo que decir que no se observó.

La rama `intent` solo acepta `CODE_DOC` (docstring/KDoc extraído mediante CogniCode) o `CURATED_INTENT` (usuario/curador identificado). `DOC_INTENT` por lectura directa de documentación del checkout no se permite. La intención no justifica una vista `plane=implementation`; para vista curada usar `plane=intent`. El HTML de Markmap o un diagrama LikeC4 válido tampoco certifican arquitectura.

Las propiedades de relación `kind`, `technology`, `endpoint` y `order` se añaden solo desde resultados CogniCode, no por nombres de símbolos. Una composición declarada (`Mono.when`, `then`) podrá explicarse como **orden declarado en código**, no como comportamiento runtime observado. `find_usages` sigue siendo `reference_link`, no arista de grafo.

[Contrato y ejemplo LikeC4](references/visual-evidence.md). El agente incorpora automáticamente al atlas cada nueva consulta/vista **con valor**, pero no vuelve a escanear para completar ramas ni crea vistas redundantes.

## Antibloqueos operativos

- Escalera: **símbolo → referencia → grafo en el mismo proceso (si es necesario) → contexto por símbolo → PARTIAL**. No ejecutar `build_graph` por rutina.
- Una referencia de `find_usages` es `reference_link` con `query_id + index + path:line`, **no** una `graph_edge` con `relation_id` inventado. [Contrato](references/evidence-reference-links.md).
- Límite de vista: **15 nodos**; más requiere división por componente/bounded context, no texto pequeño. [C4](references/lenses/c4.md).
- Si el LikeC4 DSL falla por kinds, declarar los kinds base usados y validar en la versión local. [Guía](references/formats/likec4-kinds.md).

## Convivencia opcional con Groma.md y Backlog.md

Groma.md presenta C4/OKF, owners de ficheros, relaciones, arquitectura curada y tareas Backlog sobre el mapa. CogniCode observa y grafica **solo** según las capacidades concretas de cada lenguaje. No introducir un segundo C4 que compita con Groma ni declarar grafo donde no existe. Ante discrepancias, inspeccionar código y contratos antes de decidir la autoridad de cada responsabilidad. Si `backlog-agile-workflow` está instalada, delegar allí la reconciliación de tareas y vínculos; documentación OKF privada y ZIP de gestión permanecen fuera del Git del consumidor.


## Procedencia inter-agente y Ghost Context

Las context capsules pueden portar IDs de decisiones/tareas y pins de origen como metadatos externos, no como evidencia de implementación. No habilitan leer código fuera de CogniCode ni evitan revalidar symbol_id. Sin mensaje original verificable, mantener UNVERIFIED; nunca inferir decisiones humanas del atlas.

Si `backlog-agile-workflow` está disponible, enlazar IDs de tarea/decisión y su origen. Si no, conservar la incertidumbre sin crear otra autoridad.

## Composición con las skills de contexto y asesoría

Descubrir cognicode por nombre para orientación técnica cuando sea compatible con este contrato. Guard-engineering puede informar en una operación separada, no bloqueante, de alineamiento y candidatos de calidad. Ninguna alerta Guard se admite como consulta, claim, arista o evidencia arquitectónica en el ledger; no usar Guard ni otro lector para suplir capacidades CogniCode. Proyectar evolución solo con observaciones CogniCode compatibles, conservando límites de cobertura.
