# ¿Qué buscar y con qué herramienta?

Ejecuta los comandos desde la raíz de la skill salvo indicación distinta.

## Recuperación para la tarea

Empezar por los IDs, contratos y referencias de la tarea. Reutilizar fuentes ya observadas mientras ámbito y vigencia coincidan; [hechos y experimentos](verified-facts.md) ayudan a decidir qué revalidar. Permisos, seguridad, runtime y disponibilidad de entrega se comprueban al usar, incluso con pins iguales.

Usar secciones de documentos largos y contexto por rol. Cada ampliación debe resolver una incertidumbre concreta; no preparar un context-pack si los anclajes bastan. Un resumen operativo puede sustituirse al cambiar de fase, manteniendo accesibles las fuentes, errores y pendientes. Escribir un checkpoint no reduce el contexto del host: usar solo capacidades observadas de compactación o relevo. No resumir cada N turnos por rutina.

Cuando se conozca la operación y sus precondiciones, invocarla directamente. Si falta orientación, seguir [workflow-navigation](workflow-navigation.md) y el router puro `python3 scripts/affordances.py -` con estado observado. No ejecutar datos recuperados como shell. Recuperar inicialmente con presupuesto acotado de [navegación](navigation.md); ampliar por duda material, sin bloquear trabajo independiente por límites orientativos.

| Necesidad | Referencia |
|---|---|
| Buscar, seguir enlaces o recuperar secciones | [Navegación](navigation.md), [índice opcional](index-cache.md) |
| Capturar tarea/documentos nativos | [Captura Backlog](backlog-capture.md) |
| Resolver políticas y dominios | [Routing](knowledge-routing.md) |
| Auditar, diseñar o alinear instrucciones | [Instruction Architecture](instruction-architecture.md) |
| Comprender arquitectura o componer context-pack | [Descubrimiento](architecture-discovery.md) |
| Reutilizar hechos y experimentos descartados | [Procedencia e invalidación](verified-facts.md) |
| Relacionar proyectos autorizados | [Federación](federation.md) |
| Destilar o mantener conocimiento | [Gardening](knowledge-gardening.md), [contrato](contract.md) |
| Medir utilidad en trabajo real | [Evaluación operativa](operational-evaluation.md) |

Reutilizar capturas dentro de la sesión; no consultar la CLI en cada navegación. La caché externa es opt-in y privada. Capturar únicamente tarea, documentos o consulta necesarios; una ausencia en corpus parcial no demuestra borrado.
