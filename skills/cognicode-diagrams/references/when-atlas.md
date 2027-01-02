# ¿Cómo registrar, sincronizar y validar cada afirmación?

Ejecuta los comandos desde la raíz de la skill salvo indicación distinta.

## Atlas incremental y visual thinking (obligatorio)

- **Durante** la investigación, registrar cada consulta y cada afirmación con el registro en cuanto se observa —el payload son los hechos, la forma la sella el script y el identificador no se elige a mano—: `python3 scripts/record.py query --repo <raiz> --payload <fichero|->` y `python3 scripts/record.py claim --repo <raiz> --payload <fichero|->`. La afirmación se registra después de las consultas que cita; cada registro deja publicado el veredicto derivado. Sincronizar el atlas **tras cada observación útil**, antes de crear diagramas: `python3 scripts/atlas.py sync --repo <raiz>`.
- **Antes de publicar el ledger**, comprobarlo: `python3 scripts/evidence.py --repo <raiz> --check` dice, afirmación por afirmación, **qué sostiene la evidencia y qué falta**, y falla cuando una afirmación dice `OBSERVED_CODE` y ninguna consulta la corrobora. Con `--emit` deja el veredicto derivado junto al ledger, para que se publique con la afirmación y no solo la afirmación. Lo que el writer escribió (`provenance`) y lo que las consultas corroboran son dos hechos distintos, y los dos se publican. [Contrato de evidencia](evidence.md#la-forma-que-es-una-sola).
- **Cada vista nueva** vincula `claim_ids` con sus fuentes y renders reales en `lenses/<lens>/reports/<vista>.atlas.json`; sincronizar de nuevo. Reutilizar todos los recursos generados sin duplicar ni reinterpretar conocimiento.
- En Agent Teams un integrador único consolida el ledger y actualiza el atlas mientras otros agentes investigan/renderizan vistas independientes. No hay escrituras simultáneas al mismo ledger ni una base de datos añadida.
- Renderizar HTML Markmap al revisar visualmente o al cerrar un bloque, **no en cada consulta**. El atlas ofrece navegación `símbolo → claim → evidencia → proyecciones`; no sustituye el grafo CogniCode ni certifica frescura del código. Una selección que no pasa la validación de manifiesto no se enlaza y no bloquea el resto: `atlas sync` la reporta en `view_errors` (vista y claim) y publica el resto; la selección conserva sus huecos en la vista derivada de C4. [Contrato operativo](knowledge-atlas.md).

## Procedencia visual, taxonomía y vistas honestas

La skill clasifica **solo conceptos respaldados** mediante `claim.category`: `system`, `module`, `surface`, `external`, `store`, `signal`, `coverage`, `glossary` o `symbol`. Estas categorías son opt-in, **no** nuevas consultas obligatorias ni inferencias a partir de archivos/renderers. Para cada entidad se conserva `claim_id`, `query_ids`, `plane=static|runtime|deployment` y `coverage=complete|partial|unknown`; una observación que ninguna consulta corrobora se publica como **observada y sin corroborar**, que no es lo mismo que decir que no se observó.

La rama `intent` solo acepta `CODE_DOC` (docstring/KDoc extraído mediante CogniCode) o `CURATED_INTENT` (usuario/curador identificado). `DOC_INTENT` por lectura directa de documentación del checkout no se permite. La intención no justifica una vista `plane=implementation`; para vista curada usar `plane=intent`. El HTML de Markmap o un diagrama LikeC4 válido tampoco certifican arquitectura.

Las propiedades de relación `kind`, `technology`, `endpoint` y `order` se añaden solo desde resultados CogniCode, no por nombres de símbolos. Una composición declarada (`Mono.when`, `then`) podrá explicarse como **orden declarado en código**, no como comportamiento runtime observado. `find_usages` sigue siendo `reference_link`, no arista de grafo.

[Contrato y ejemplo LikeC4](visual-evidence.md). El agente incorpora automáticamente al atlas cada nueva consulta/vista **con valor**, pero no vuelve a escanear para completar ramas ni crea vistas redundantes.
