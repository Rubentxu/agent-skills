# ¿Cómo comprobar grafo, símbolo y evidencia antes de modelar?

Ejecuta los comandos desde la raíz de la skill salvo indicación distinta.

## Límites obligatorios

- Ni agente ni **SUBAGENTES** pueden leer, listar, buscar o ejecutar directamente archivos del checkout (código, configuración, manifiestos, tests, ADR, documentación) con shell, Git, editor, GitHub, otro indexador o un agente explorador. Solo **CogniCode CLI/MCP** investiga la implementación.
- **PROYECTORES** Mermaid, Kroki, Structurizr, LikeC4 y Markmap consumen únicamente artefactos derivados bajo `~/.cognicode-diagrams/`. Nunca montan o investigan el repositorio.
- `read_file(raw)` y `search_content` **no pueden reconstruir arquitectura** cuando falle el análisis estructurado. La búsqueda textual solo localiza candidatos que requieren confirmación estructurada; solicitar código **por símbolo** cuando sea posible. **Esta skill no permite modos alternativos de lectura del checkout**, aunque el agente o usuario propongan un atajo. Solo CogniCode accede al código objetivo. Para otro tipo de operación se sale expresamente de esta skill; jamás se mezcla con su investigación ni se usa como evidencia.
- Sin CogniCode: `BLOCKED`; sin evidencia suficiente: `PARTIAL/UNKNOWN`. No suplir con lectura directa, documentos ni inferencias convertidas en hechos. No modificar CogniCode.

## Protocolo de decisión, obligatorio antes de modelar

1. **Pregunta concreta** con símbolo o ámbito, lenguaje y plano: ¿entrada ejecutable, responsabilidad, colaborador, interacción, almacenamiento o frontera?
2. **Descubrimiento real**: ayuda/capabilities si el CLI instalado las admite o MCP `initialize` + `tools/list` paginado y schemas. **Anunciada ≠ funcional**. Leer obligatoriamente metadatos `requires_graph`, `requires_persistence`, `stability`, prerequisites y limitations por tool.
3. **Preflight por lenguaje y sesión**, antes de prometer C4: contrastar registro de la versión instalada; comprobar identidad del proceso MCP y base del grafo. Si `tools/list` no trae la capacidad necesaria, reiniciar con `--profile full` antes de declarar ausencia. `No graph available` = precondición no satisfecha, **no** lenguaje/tool unsupported. [Procedimiento](session-preflight.md).
4. **Comprobación por lenguaje sobre símbolo real**: índice, identidad, ubicación, contexto, relación pertinente y cobertura/limitaciones. Guardar `probes[lenguaje]` por cada capacidad: un éxito de Rust no certifica Kotlin. El fallo del grafo general no significa «Kotlin incompatible».
5. **Elección de una capacidad pertinente** según [research-protocol.md](research-protocol.md), sin invocarlas todas. Preferir respuestas estructuradas; usar lo ya obtenido si basta.
6. **Evidencia y cobertura antes de dibujar**: cada elemento/arista vincula pregunta, consulta-respuesta CogniCode, símbolos, relación, plano y limitaciones. Comprobar con CogniCode los **archivos omitidos** y su relevancia para la vista; si son esenciales o desconocidos, `PARTIAL/UNKNOWN`. El agente interpreta pero no eleva inferencias a hechos.
7. **Fin acotado**: si no hay progreso, probar otra capacidad estructurada relevante o cerrar pregunta `PARTIAL/UNKNOWN`. Más detalle = nueva pregunta y consultas concretas; jamás bucles sin valor.

`scripts/affordances.py` aplica las decisiones puras de `scripts/research_protocol.py`: un `graph_ready`/`claim_coverage=verified` declarado **no** permite saltarse el registro verificable de la pregunta. El helper no ejecuta CogniCode ni certifica autenticidad de sus respuestas.
