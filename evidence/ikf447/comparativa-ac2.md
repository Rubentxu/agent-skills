# IKF-447 — Comparativa AC2: MCP directo vs CLI/SDK vs Code Mode

Misma revisión de producto (`0237c8e1`) y mismos fixtures por ruta (copias
desechables con XDG propio; proyecto Director recreado por ruta desde la
misma fuente de 100 fotogramas). Tres repeticiones por ruta comparable.
Datos crudos: `datos/results-comparativa.json`; script: `datos/benchmark447.py`
(+ `datos/sdk-bench.mjs` para la ruta SDK). Tokens: **NOT_RUN** — ni el
harness de esta sesión ni las respuestas MCP/CLI/SDK/Code Mode exponen
tokens por llamada; no se estima con `bytes/4` (ese método, usado en
IKF-311, es una estimación declarada en su día, no una medición de token).

## Definiciones de medida (exactas, por ruta)

- **CLI:** subproceso por operación. Bytes = stdout+stderr. Fría = rep. 1;
  «caliente» = reps. 2–3 tras caché del SO (la CLI no tiene proceso
  persistente: la asimetría con MCP/Code Mode queda declarada, no oculta).
- **MCP directo:** servidor `ikasforge mcp` por stdio, un arranque por ruta.
  Bytes = líneas JSON-RPC request+response. Fría = spawn+initialize+llamada
  en la rep. 1; caliente = llamada en servidor ya vivo.
- **SDK:** `IkfAgentClient` generado (`sdk/agent.ts` compilado con el `tsc`
  fijado del repo del producto a un temporal) con `invokeFn` real sobre el
  mismo servidor MCP por stdio. Se dan bytes en la frontera del SDK
  (serializado entrada+salida tipada) y del wire MCP debajo.
- **Code Mode:** `codemode_execute` vía MCP con `--codemode`: script TS/JS
  ejecutado por Node fijado dentro de sesión Podman real
  (`ikf308-agent-*`). Se dan bytes externos (MCP) y, aparte, la suma interna
  req+resp del broker que devuelve el registro de ejecución. No se suman
  ambas capas en una sola cifra.

Operaciones: (a) consulta simple = descubrimiento de operaciones con
intención «inspect» — CLI/MCP/SDK con `scope=agent, q=inspect`; Code Mode
con `ikf.invoke('discovery.read', {scope:'agent', q:'inspect'})`.
**Restricción encontrada:** el broker devuelve su proyección del alcance del
token (23 operaciones `director.*`+`discovery.read`) e ignora el filtro `q`
(H-447-07): la intención es comparable, el payload no es idéntico, y por
eso su celda interna no compite en igualdad con las demás.
(b) Lote dependiente = `director inspect` → `director propose setCamera`
`save:true` usando como `expect_sha` la `revisionSha` observada al
inspeccionar. En Code Mode es una receta de 1 ronda del harness con 2
llamadas internas al broker; en las demás rutas, 2 llamadas explícitas.

## (a) Consulta simple — descubrimiento `q=inspect`

| Ruta | Rep (fría/caliente) | Segundos | Llamadas | Bytes | Reintentos | Interv. humana |
|---|---|---|---|---|---|---|
| CLI | 1 fría / 2–3 cal. | 0,0153 / 0,0167 / 0,0154 (mediana 0,0154) | 1 por rep (proceso) | 13.556 (stdout+stderr) | 0 | 0 |
| MCP directo | 1 fría / 2–3 cal. | 0,0723* / 0,0010 / 0,0009 | 1 por rep | 11.457 (wire JSON-RPC) | 0 | 0 |
| SDK sobre MCP | 1 fría / 2–3 cal. | 0,0021 / 0,0013 / 0,0013 | 1 por rep | 11.160 frontera / 11.413 wire | 0 | 0 |
| Code Mode | 1 fría / 2–3 cal. | 0,7518 / 0,4353 / 0,4481 (mediana 0,4481) | 1 ronda harness, 1 al broker | 1.462 externos / 51.171 internos† | 0 (`attempts=1`) | 0 |

\* La rep. fría MCP incluye spawn+`initialize`. †payload distinto (H-447-07).
Tokens en las cuatro rutas: NOT_RUN (no expuesto).

## (b) Lote dependiente — inspect → propose setCamera (save)

| Ruta | Rep | Segundos | Llamadas | Bytes | Reintentos | Interv. humana | Propuesta guardada |
|---|---|---|---|---|---|---|---|
| CLI | 1 fría / 2 / 3 | 0,0358 / 0,0342 / 0,0362 (mediana 0,0358) | 2 procesos/rep | 13.688 | 0 | 0 | 3 `prp-*` distintos (duplica al repetir) |
| MCP directo | 1 / 2 / 3 | 0,0043 / 0,0024 / 0,0023 (mediana 0,0024) | 2/rep | 11.902 / 11.902 / 11.904 | 0 | 0 | 3 `prp-*` distintos: `9422f16b…`, `524e8a42…`, `948d30f5…` |
| SDK sobre MCP | 1 / 2 / 3 | 0,0055 / 0,0033 / 0,0033 | 2/rep | 11.331 frontera / 11.843–11.845 wire | 0 | 0 | 3 `prp-*` distintos (duplica, igual que su transporte MCP) |
| Code Mode | 1 fría / 2 / 3 | 0,4350 / 0,3996 / 0,4391 (mediana 0,4350) | 1 ronda harness, 2 al broker | 2.108 externos / 20.907–21.012 internos | 0 (`attempts=1`) | 0 | **La misma** `prp-234b8bb9…` en las 3 reps (deduplicación del broker) |

En todas las rutas, `revisionSha` de partida idéntica
(`770d8bf13a2cb4ab7972b1b0603a8d7a4c601cce593d696e8e25119a11905235` en el
fixture de 100 fotogramas) y la revisión editorial del proyecto permanece
en 0: proponer nunca aplica, en ninguna superficie.

## Lectura honesta

- Para el lote dependiente, MCP directo (y el SDK sobre MCP) es ~180× más
  rápido que Code Mode en caliente y transfiere menos bytes externos; Code
  Mode compra 1 sola ronda del harness y reintentos sin duplicar
  (misma `prp-*` en 3 ejecuciones). Esto reproduce, con fixture y script
  propios de este piloto, la lectura ya medida en IKF-311; no se presenta
  como cifra nueva del producto en general.
- La CLI paga el arranque de proceso por operación (~36 ms el lote) pero es
  la única ruta sin servidor que la opere; su inspect devuelve la vista
  completa, de ahí sus bytes.
- La consulta simple en Code Mode devuelve poco al harness (1.462 bytes
  externos: el script reduce la respuesta a un conteo) a costa de 51.171
  bytes internos por el payload sin filtrar del broker. Comparar solo la
  capa externa sin declarar la interna sería maquillar el coste.
- Intervención humana: 0 en las 12 ejecuciones por ruta y tarea; ningún
  prompt, aprobación ni firma fue necesario ni se realizó.
