# Evidencias exclusivamente de CogniCode

**Fuente arquitectónica única: respuestas de CogniCode CLI/MCP sobre código implementado.** No citar como prueba README/ADR/roadmaps/tests/manifiestos, ni aunque CogniCode los localice; no abrir por shell/GitHub/ruta. Los diagramas del usuario son `CURATED` para traducción, nunca prueba de implementación.

## Utilización inmediata de las evidencias

Tras registrar cada observación útil, sincronizar el [atlas incremental](knowledge-atlas.md). Solo `claim_ids` respaldados por CogniCode se enlazan a renders y vistas; una imagen no añade prueba arquitectónica. Guardar fuentes en workspace externo, nunca en checkout.

## Ledger derivado mínimo

Conservar en `~/.cognicode-diagrams/workspaces/<id>/evidence/` un `queries.json` y `claims.json` (o informe equivalente), con metadatos mínimos:

- `query_id`, interfaz `cli|mcp`, versión y operación **descubierta**, `mode`, argumentos/scope, `symbol_ids` resueltos, resultado observado, error, cobertura y omisiones.
- `basis`: cadena de identidad del productor (versión y sha) **tal como la comunicó CogniCode** al recoger cada respuesta; se copia, nunca se inventa ni se lee del checkout. Es el campo que leen las proyecciones para publicar `evidence.basis.identity`: si todas las consultas que sostienen un informe declaran la misma cadena, el estado es `reported_unverified`; si ninguna la declara, `unknown`; si difieren, `conflict`. La revisión concreta que se estaba mirando se declara aparte, en `repository_revision`. No consultar Git por separado.
- `claim_id`, tipo `entity|relation`, `symbol_id` o arista, referencia archivo:línea **devuelta por CogniCode** y `query_ids` concretos.
- `plane` = `static|runtime|deployment`; `provenance` = `OBSERVED_CODE|INFERRED|UNKNOWN`; limitación explícita y cobertura del claim.
- `next_question` si falta un extremo, precisión, storage, protocolo o distinción entre biblioteca/proceso.

### La forma, que es una sola

Los nombres de campo de arriba están escritos como los entiende el motor, no como los entiende el contrato. El contrato tiene una forma única, y el ledger debe usarla:

- El ledger **declara la versión del contrato que sigue** (`schema_version`). Declararla es una promesa: la versión dice qué forma es la que se ha escrito, y quien lo comprueba la verifica. Bajo la **versión 2** la forma es una sola y se cumple entera: una grafía antigua o un campo requerido ausente son un material que miente sobre lo que declara, y se lee como ilegible. La **versión 1** es legado: se lee con sus grafías antiguas y el desvío se informa, para no perder lo escrito antes de que la forma se fijara. Un ledger que declara otra versión es un ledger de otro contrato, y este no lo puede leer. Un ledger que no declara ninguna tampoco cumple la promesa: se puede leer, pero quien lo lea tiene que saber que no se sabe qué forma sigue.
- Una **consulta** declara `query_id`, `mode` (`structured|symbol_context`), `status` (`ok|partial`), `source` (`cognicode`), `observation_plane` (`static`), `basis` cuando CogniCode comunicó su identidad, `symbol_ids` con los símbolos que la respuesta resolvió, `relation_ids` cuando la respuesta trajo relaciones, y `reference_hits` con las filas de uso cuando la respuesta fue de usos.
- Una **afirmación** declara `claim_id`, `kind` (`entity|relation`), `provenance` (`OBSERVED_CODE|INFERRED|UNKNOWN|CODE_DOC|CURATED_INTENT`), `plane`, `coverage` (`complete|partial|unknown`) y `query_ids`. Si es una entidad, declara `symbol_id`; si es una relación, declara `relation_source` (`graph_edge|reference_link`), sus dos extremos y, según la procedencia, `relation_id` o `reference`.

### El registro, que es el único escritor

Bajo la versión 2 nadie escribe el ledger a mano: el agente trae los **hechos** de una observación y la forma la decide el registro, que es quien sella el identificador, la versión y los nombres del contrato.

```text
python3 scripts/record.py query --repo <raíz> --payload <fichero|->
python3 scripts/record.py claim  --repo <raíz> --payload <fichero|->
```

- El payload es un objeto JSON con los campos de la observación, **sin** `query_id`/`claim_id` ni `schema_version`: eso lo sella el registro, y un payload que lo trae se rechaza. Una grafía antigua (`id`, `status`, `symbol_ids` en una afirmación) también se rechaza: la forma tiene una sola autoridad.
- Una afirmación solo se registra si las consultas que cita existen ya en el ledger: se registra primero la consulta y después la afirmación que la cita.
- Cada registro **publica el veredicto derivado** (`evidence/corroboration.json`) junto al material: no existe un ledger publicado sin su veredicto.
- El material legado se **renueva** al registrarse encima: las grafías antiguas se renombran, la migración se informa, y cuando una entrada no se puede renovar sin pérdida el registro se niega y dice cuál — porque un ledger que renovado a medias sería un ledger que miente sobre lo que contiene.

Una consulta puede declarar además estos campos opcionales, y entonces toda proyección que la cite tiene que tenerlos en cuenta:

- `limitations`: lo que la respuesta **no** cubre. Un informe que calla el límite de su consulta exagera lo que sabe; por eso el límite viaja con la consulta hasta el lector.
- `symbol_locations`: dónde resolvió cada símbolo. Es lo que permite separar dos símbolos homónimos que comparten nombre: el nombre no basta, la posición sí.
- `impact`: lo que el motor declara del impacto de cambiar un símbolo (`risk_level`, `direct_dependents`, `total_impacted_symbols`, `impacted_files_count`, `affected_symbols`, `affected_files`). Es un **hecho sobre el análisis del motor**, y es transitivo: no es una arista, ni un fallo, ni una dependencia en ejecución.
- `basis`: la identidad del motor tal como la comunicó CogniCode en esa respuesta, copiada por quien recogió la evidencia (por ejemplo `"basis": "cognicode-cli 0.101.25 sha=abc"` en el ejemplo canónico de más abajo). No es la revisión del código: eso es `repository_revision`. Una consulta sin `basis` sigue siendo válida; simplemente no aporta identidad, y una proyección sostenida solo por consultas así publica `identity: null` y `status: "unknown"`, que es declarar que no se sabe, no un defecto a rellenar.
- `repository_revision`: la revisión del repositorio que se estaba mirando cuando se hizo esa consulta. La declara quien recogió la evidencia —el operador o el agente que corrió las consultas—; la skill no la produce, no la deduce, no la pide al checkout y no la resuelve con Git. Es opcional: una consulta que no la declara sigue siendo una consulta válida, y entonces el informe no dice nada sobre la revisión.

### La base del informe: lo que se sabe y lo que no

El informe declara su base en `evidence.basis` y describe únicamente lo que la evidencia le da:

```json
{"identity": "cognicode-cli 0.101.21 sha=... source=...", "status": "reported_unverified", "revision": "rev-abc123"}
```

- `identity`: la identidad del motor, tal como la declaran las consultas que sostienen el informe.
- `status`: `reported_unverified` cuando esas consultas declaran la misma identidad, `unknown` cuando ninguna la declara y `conflict` cuando declaran identidades distintas. Un conflicto no se resuelve eligiendo una.
- `revision` (opcional): la revisión del repositorio que declaran las consultas que sostienen el informe. Se publica **solo cuando todas ellas declaran la misma**. Si las que la declaran no coinciden entre sí, o si alguna no la declara, la clave **no aparece**: la base se queda con `identity` y `status`, y su ausencia significa que no se sabe, no que el análisis sea el del código que hay ahora. La revisión viaja desde la evidencia hasta el informe; nunca se adivina ni se lee del repositorio.

Nadie tiene que suponerla: quien recibe el informe puede compararla con la revisión que observa del repositorio, y si la base no la declara, sabe que no puede saberlo.

Este es el ejemplo canónico. Las pruebas lo ejecutan: si el ejemplo y el contrato dejan de coincidir, la suite falla.

```json canonical
{
  "schema_version": 2,
  "queries": [
    {"query_id": "Q-1", "mode": "structured", "status": "ok", "source": "cognicode",
     "observation_plane": "static", "symbol_ids": ["App::Entry", "App::Store"],
     "relation_ids": ["edge-1"],
     "basis": "cognicode-cli 0.101.25 sha=abc",
     "repository_revision": "rev-abc123",
     "symbol_locations": {"App::Entry": {"path": "src/entry.rs", "line": 10},
                          "App::Store": {"path": "src/store.rs", "line": 4}},
     "limitations": ["El grafo consultado cubre el ambito declarado, no el repositorio entero."]},
    {"query_id": "Q-2", "mode": "structured", "status": "ok", "source": "cognicode",
     "observation_plane": "static", "symbol_ids": ["App::Entry", "App::Store"],
     "basis": "cognicode-cli 0.101.25 sha=abc",
     "repository_revision": "rev-abc123",
     "reference_hits": [{"index": 0, "path": "src/entry.rs", "line": 42}]},
    {"query_id": "Q-3", "mode": "structured", "status": "partial", "source": "cognicode",
     "observation_plane": "static", "symbol_ids": ["App::Store"],
     "basis": "cognicode-cli 0.101.25 sha=abc",
     "repository_revision": "rev-abc123",
     "impact": {"risk_level": "HIGH", "direct_dependents": 1,
                "total_impacted_symbols": 2, "impacted_files_count": 1,
                "affected_symbols": ["App::Entry"], "affected_files": ["src/entry.rs"]},
     "limitations": ["El impacto declarado es transitivo: no distingue una llamada directa de un efecto a varios saltos."]}
  ],
  "claims": [
    {"claim_id": "C-1", "kind": "entity", "provenance": "OBSERVED_CODE", "plane": "static",
     "coverage": "complete", "symbol_id": "App::Entry", "query_ids": ["Q-1"]},
    {"claim_id": "R-1", "kind": "relation", "provenance": "OBSERVED_CODE", "plane": "static",
     "coverage": "partial", "relation_source": "graph_edge", "relation_id": "edge-1",
     "from_symbol": "App::Entry", "to_symbol": "App::Store", "query_ids": ["Q-1"]},
    {"claim_id": "R-2", "kind": "relation", "provenance": "OBSERVED_CODE", "plane": "static",
     "coverage": "partial", "relation_source": "reference_link",
     "from_symbol": "App::Entry", "to_symbol": "App::Store",
     "reference": {"query_id": "Q-2", "index": 0, "path": "src/entry.rs", "line": 42},
     "query_ids": ["Q-1", "Q-2"]}
  ]
}
```

El registro escribe el ledger; la comprobación es otro oficio. `python3 scripts/evidence.py --repo <raíz> --check` dice, afirmación por afirmación, qué sostiene la evidencia y qué falta para sostenerla más.

### Lo que se escribe y lo que se deduce

`provenance` dice **qué se observó**. Es de quien investigó, y por eso lo escribe. Si lo que se observó fue una inferencia, se escribe `INFERRED`; si no se pudo observar, `UNKNOWN`. Una inferencia nunca se etiqueta `OBSERVED_CODE`.

La **corroboración** es otra cosa, y no la escribe nadie: la deducen las consultas. Una afirmación está corroborada cuando una consulta estructurada identifica lo que la afirmación sostiene: el símbolo, o el identificador de relación que devolvió el grafo, o la fila de uso con su sitio exacto en el disco. `python3 scripts/evidence.py --repo <raíz> --check` falla cuando una afirmación dice `OBSERVED_CODE` y ninguna consulta la corrobora, y dice qué falta.

Por eso una afirmación puede estar **observada y no corroborada**: se vio algo, pero lo que se vio no se puede volver a señalar con una consulta. Eso no es lo mismo que no haberlo visto, y no se confunde.

La misma consulta CLI y MCP al mismo backend no equivale a corroboración independiente. Código mostrado por CogniCode puede respaldar una afirmación **solo en el plano que realmente demuestra**. Una inferencia debe indicarse como tal, no etiquetarse `OBSERVED_CODE`.

### El veredicto derivado, que también es contrato

La corroboración no se queda en quien la comprobó: se escribe junto al material, en `evidence/corroboration.json`, para que pueda publicarse con la afirmación y no solo la afirmación. Su forma es parte del contrato:

- `schema_version`, `generator` y `workspace`: quién lo escribió y de qué workspace.
- `status`: si este contrato ha podido leer el material (`current`) o no (`unreadable`). Un veredicto sin material legible no lleva veredictos: lleva el motivo.
- `gaps`: lo que el material no dice de sí mismo, cuando no lo dice. Vive en el veredicto porque el veredicto es lo que se publica: si la forma no es la que se prometió, el motivo tiene que viajar con lo que se publica.
- `inputs`: las sumas `sha256` de los ficheros que se leyeron (`evidence/claims.json` y `evidence/queries.json`). **El veredicto declara de qué material salió.** Quien lo lee compara esas sumas con el material que tiene delante: si no cuadran, el veredicto habla de otro material y no del que se está mirando.
- `claims`: por afirmación, `claim_id`, `kind`, `provenance`, `verdict` (`corroborated`, `observed_not_corroborated`, `not_implementation`, `not_checkable`), `verdict_label` y `missing`, que nombra lo que falta para sostenerla más.
- `counts`: cuántas afirmaciones hay de cada tipo.

Sin `inputs` el veredicto se puede leer, pero no se puede **atribuir**: quien lo lee no puede saber si habla del material que tiene delante. Un veredicto sin origen se publica como lo que es, y no como el veredicto de este material.

### Lo que no se pudo mirar no es lo mismo que lo que no se sostiene

`observed_not_corroborated` y `not_checkable` parecen lo mismo y no lo son. La primera dice: **se miró** la afirmación y ninguna consulta estructurada la sostiene; el reproche es justo y el material tiene que arreglarlo. La segunda dice: **el material no dejó mirarla** —la consulta no declara cómo se ejecutó, o a la afirmación le falta la forma que el contrato publica—; ahí no hay nada que reprocharle al material, hay un hueco que se dice con su motivo.

Decirle a un material que sus afirmaciones no están corroboradas cuando lo que pasó es que no se le pudo mirar es una acusación falsa. Por eso `not_checkable` es un veredicto aparte, con su etiqueta y con su motivo, y por eso el recuento los cuenta por separado: el que no se pudo mirar no está entre las que no se sostienen.

Cuando **todo** el material es de otra versión del contrato, el veredicto no lleva ninguno: lleva `status: unreadable` y el motivo. Un veredicto sobre una forma que nadie prometió no sería un veredicto: sería una suposición.

## Contrato de suficiencia

- Toda entidad y relación factual de un diagrama debe enlazar a claim y consulta(s). Sin ello, quitarla o representarla expresamente como hipótesis en informe, nunca como estructura implementada.
- Grafo vacío, escaneo parcial, truncado, cobertura desconocida o símbolo no resuelto ⇒ no afirmar completitud.
- Call graph solo ⇒ no inferir ejecutables, redes, protocolos, base de datos ni orden temporal.
- Solicitud de más detalle ⇒ nueva consulta CogniCode con más precisión y registro adicional; no generar contenido supuesto.
- CogniCode ausente o sin capacidad suficiente ⇒ `BLOCKED` o `PARTIAL`; se prohíbe abrir archivos objetivo por otra vía.

Para los límites de identidad y el significado de `VERIFIED`, consultar [investigation-contract.md](investigation-contract.md).


## Comprobación estructurada por pregunta

Se exige el estado `research` del [protocolo de preguntas](research-protocol.md), además de los campos clásicos del ledger. Una consulta **anunciada** no acredita funcionalidad: almacenar sondeo por capacidad y lenguaje (símbolo real, ubicación, contexto, relaciones y cobertura), y después la operación productiva que soporta el claim.

- Un `query_id` que procede de `read_file(raw)`, del checkout, de otro indexador o únicamente de `search_content` **no respalda** una entidad/arista como implementada.
- Cada arista `graph_edge` factual incluye `from_symbol`, `to_symbol` y `relation_id` observado. Una relación `reference_link` usa **query_id + índice + archivo:línea**, no relation_id; consultar [contrato de referencias](evidence-reference-links.md). Ninguna acredita comunicación runtime/despliegue por sí misma.
- El cierre `EVIDENCE_READY` demuestra consistencia de **los claims declarados** para **esa pregunta**, no cobertura completa del lenguaje, ni autenticidad de las respuestas del agente.
- Si hay nueva petición de detalle, registrar nueva pregunta, capacidad seleccionada, pruebas y consultas. Si no hay progreso, terminar `PARTIAL/UNKNOWN`, sin repetir la misma operación hasta agotar contexto.
- Cuando la consulta estructurada ya es suficiente, evitar búsquedas y lecturas extra: no aportan valor ni elevan certificación.

## Evidencia sobre ficheros omitidos

Guardar `scope.report_id`, `scope.languages`, `scope.coverage`, `scope.omissions_complete` y por cada fichero excluido la ruta **devuelta por CogniCode**, la relevancia para la pregunta y las consultas estructuradas que fundamentan esa decisión. `omitted_files=[]` solo es concluyente cuando el propio análisis informa una lista completa. La identidad de símbolo y la verificación por lenguaje son requisitos distintos de la cobertura. No atribuir a Kotlin un probe observado únicamente en Rust.

## Procedencia del mapa

El atlas usa los campos opcionales `category`, `provenance`, `plane`, `coverage` y `attributes` sin alterar la autoridad de las observaciones CogniCode. `CODE_DOC` no prueba funcionalidad; `CURATED_INTENT` requiere curador; `DOC_INTENT` no está autorizado. No añadir una arista ni runtime desde un mero render. [Reglas](visual-evidence.md).
