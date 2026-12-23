# IKF-447 — Registro de operaciones nativas y brechas reproducibles (AC3)

Revisión del producto: `0237c8e1799284f386b3e91d356ea6eb9eaabc13` (HEAD del
árbol `ikasforge` al compilar; el binario se declara a sí mismo
`version:"dev"`, `commit:"unknown"` — ver H-447-06). Revisión de la skill:
`3ae46f9ad174310e865abf50d999da18ccc8b5e0`. Hash de la evidencia cruda de la
comparativa: `datos/results-comparativa.json` sha256
`34d876c080d0599e1e3d00aab0bf8dae3fae36c98dd8d32406f6a189ca01bc46`
(el hash corresponde al JSON tal como se generó en el temporal; las copias
en este directorio son idénticas byte a byte salvo que el supervisor
regeneren el script).

## Operaciones nativas descubiertas por ruta

| Ruta | Operación observada (nombre real) | Restricción encontrada | Alternativa usada en este piloto | Hash / puntero |
|---|---|---|---|---|
| CLI + MCP + SDK + HTTP | `discover` / `discovery.read` (autoridad única en los tres transportes) | El broker de Code Mode proyecta solo el alcance del token e ignora `q` (H-447-07) | Consulta comparable declarando la diferencia de payload; resto de rutas con `scope=agent&q=inspect` | `datos/discover.json`, `datos/discover-agent.json` |
| CLI | `author new course`, `author new lesson --expect-sha`, `author propose --expect-sha`, `author validate --json` | `--json` tras el posicional en `validate <dir> --json` se rechaza (H-447-02) | `validate -json <dir>`; `author validate` como vía JSON principal | Salidas en el informe (D2); índice sha256 inalterado tras propose |
| CLI | `validate <dir>` | Misma fricción de orden de flags que arriba | Invocación con flag delante del posicional | rc2 reproducido con la forma anunciada en `--help` |
| CLI/MCP/SDK/Code Mode | `director inspect` → `director propose` (setCamera, `save`, CAS `expect_sha`) | La cámara de la receta canónica (enter+exit 12+12) excede intervalos de ≤23 fotogramas: el lote se rechaza al planificar con remedio nombrado | Fixture dependiente de 100 fotogramas para el lote; en el fixture de 20, enter/exit 5 en una sonda previa | `prp-234b8bb9…` (Code Mode, deduplicada) y `prp-*` de MCP/CLI/SDK en `comparativa-ac2.md` |
| CLI | `director export --strict` | Exige ffmpeg declarado; sin él no hay MP4 que afirmar | ffmpeg 9.0.2 del host; conteo independiente con `ffprobe -count_frames` = 20 | Export en 1,380 s (producción, aparte del presupuesto focal) |
| CLI | `director import-cast` + `director terminal-inspect --at-ms` | Requiere asciicast v2/v3 cerrado; los eventos de entrada se cuentan, nunca se dibujan | Cast real grabado por PTY en esta sesión, inspeccionado en 3 instantes | `datos/terminal-real-447.cast` sha256 `bb960672…` |
| CLI | `director import-nextdraw`, `nextdraw-chapters`, `nextdraw-status`, `nextdraw-link-editable`, `nextdraw-check-editable` | Solo consume paquetes ya materializados; sin editor ni captura web en este piloto (declarado en su propia doc) | Paquete sintético equivalente versionado (5 capítulos) + editable compuesto con `nextdraw-cli` y vinculado por huella | Manifiesto `198fef2c…`; `datos/flujo-447.nextdraw` sha256 `dbe2adda…` |
| Herramienta fijada | `nextdraw-cli compose/export/diagnose` (v0.11.0) | `label` de nodo y de conexión rechazados por el pin actual (H-447-04) | Compose sin etiquetas → SVG exportado y diagnosticado sin defectos | `datos/flujo-447.svg` sha256 `8bfb5178…` |
| MCP | `tools/call`: `discover`, `lesson_validate`, `director_discover`, `director_inspect`, `director_propose`, `codemode_execute` | `director_propose` no deduplica: repetir un `save` crea otra `prp-*` | Guardar la primera proposalId si se reintenta (documentado en las recetas IKF-311) | 3 `prp-*` distintos por ruta repetidora (comparativa) |
| SDK generado | `IkfAgentClient.discoveryRead/directorInspect/directorPropose` | Sin transporte propio: el cliente exige un `invokeFn` inyectado | `invokeFn` real sobre MCP stdio (no el doble local de los ejemplos) | `datos/sdk-bench.mjs`; frontera y wire en la comparativa |
| Code Mode (broker) | `ikf.director.inspect/propose`, `ikf.invoke('discovery.read')` | Alcance efectivo del token: solo `director.*` + `discovery.read`; ops de propietario denegadas antes de tocar el Core (`TestAgent441DenegacionesOwner` PASS) | Receta inspect→propose con deduplicación por contenido | Sesión Podman `ikf308-agent-*`; registro `exe-*` con `brokerCalls` |
| Notebook | `notebook run --cell …` (kernel compartido) | rc del proceso = 0 aunque una celda falle; el veredicto va en `status` por celda (H-447-05) | Leer `status`/`evalue` por celda, nunca solo el rc | Celda `assert` → `error` con pista; celda siguiente → `ok`, `42` |
| Studio web (servido) | `start --fake-terminal`, `GET /api/status`, `/`, `/playground`; exportación HTML offline | Terminal y editor web retirados (410 `web_ui_sunset`); `browser/chromium` declarado `missing` (1255) aunque hay un Chromium 1259 de Playwright en el host | Capturas de bienvenida y de la exportación offline; terminal real por cast+CLI; Chromium del host solo como motor de captura, sin acreditar la capacidad del producto | `capturas/01…05.png` (hashes en el resumen) |
| CLI (humano) | `director approve --by` | Sin `--by` explícito se rechaza, pero el CLI valida antes el informe: con un informe vacío el mensaje nombra la revisión, no la firma ausente (H-447-08) | Contraste aislado con el test del producto; este piloto no firma nada | `TestApproval407EmptyByRejected` PASS |

## Brechas reproducibles (hallazgos; decidir es del supervisor)

Ningún hallazgo crea tarea. Las capacidades ya satisfechas (discover único,
CAS en propuestas, deduplicación del broker, transporte con hashes,
degradación honesta sin ffmpeg/OBS/voz) **no** se re-reportan como brecha.

- **H-447-01 (documental, baja).** El enunciado de IKF-447 supone unas
  dimensiones `D1–D12` literales en la skill; en `3ae46f9` la skill no usa
  esas etiquetas (Ensayo enumera nueve nombres). Reproducible con
  `grep -rn "D12" skills/ikasforge-course-authoring/` → sin resultados.
  Este piloto declara su numeración en el informe en vez de fingirla.
- **H-447-02 (CLI, baja).** `ikasforge validate <dir> --json`, tal como lo
  anuncia `--help` y la lente Ensayo, sale con rc2 (`uso: ikasforge validate
  <directorio-del-curso>`); la forma que funciona es `validate -json <dir>`
  (flag de Go antes del posicional).
- **H-447-03 (docs del SDK, baja).** `sdk/README.md` cita 42 operaciones /
  45.015 bytes y scope agent 18 / 26.153; `TestMedidas309` registra hoy
  59 operaciones / 82.926 bytes y scope agent 30 / 59.417 (72 %). El test
  pasa; las cifras de la guía no.
- **H-447-04 (NextDraw, media).** La skill `nextdraw-authoring` documenta
  `label` en nodos/conexiones para una «distribución 0.21.0», pero el pin
  del producto (web 0.10.0, CLI 0.11.0) rechaza `label` en ambos sitios
  (`unknown field 'label'`). Un agente fresco que siga el ejemplo
  `examples/flujo.json` tropieza sin remedio en la propia guía; la vía sin
  etiquetas compone y exporta. Alinear pin o guía es decisión del supervisor.
- **H-447-05 (notebook, baja).** `notebook run` devuelve rc0 con una celda
  en `status:error`; scripts que solo miren el rc certifican una corrida
  con fallo. Mismo patrón ya anotado para `director inspect` en IKF-437.
- **H-447-06 (atribución, baja).** `--version --json` declara
  `commit:"unknown"` en builds desde el árbol: atribuir evidencia a una
  revisión exige el `git rev-parse` externo + sha256 del binario (hecho
  aquí), no la autorreporte del binario.
- **H-447-07 (Code Mode, baja).** `discovery.read` en el broker ignora el
  filtro `q`: devuelve las 23 operaciones del alcance del token frente a
  las 5 que CLI/MCP responden a `scope=agent&q=inspect`. Quien compare
  payloads sin leer esto compara proyecciones distintas.
- **H-447-08 (CLI approve, baja).** Sin informe de revisión válido, la
  omisión de `--by` no se nombra: el rechazo llega por el informe. La
  garantía (IKF-407) se cumple —ninguna aprobación por omisión— pero su
  diagnóstico CLI solo es observable tras preparar una revisión, que este
  piloto no genera por prohibición de firmar.

## Ya conocido y no re-reportado como nuevo

- IKF-407 D1–D6 (`docs/FEEDBACK-FINAL.md`): D1 corregido y aquí reverificado
  por su test; D2–D6 se citan como antecedente, sin veredicto nuevo.
- IKF-406 H-406-1 (inspeccionar la cola no valida el cuerpo): aplicado en
  D11 con tres instantes; las tarjetas PNG estáticas no se usaron como
  evidencia de terminal.
- Retirada web (`410 web_ui_sunset`, `ikf-161-sunset-web.md`), rojos
  preexistentes de base listados en `docs/ikf441-agentes.md` y medidas de
  IKF-311: antecedentes citados, no hallazgos de este piloto.
