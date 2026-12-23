# IKF-447 — Resumen del piloto de solo lectura sobre Core

Benchmark ejecutado sobre el producto IkasForge sin modificar una línea del
Core (binario compilado a temporal; fixtures desechables con perfiles XDG
propios por ruta). Procedencia: IKF-437, IKF-309, IKF-441. Sin tareas nuevas
creadas, sin tablero editado, sin push, sin aprobaciones firmadas.

## Veredicto por AC

| Criterio | Veredicto | Base |
|---|---|---|
| AC1 — D1–D12 con terminal real, workflow gráfico y diagrama progresivo | PASS de ejecución y registro | Las 12 dimensiones están corridas y registradas en `informe-dimensiones.md` con PASS/FAIL/NOT_RUN por superficie. PASS aquí significa «ejecutado y evidenciado», no «todo en verde»: D5 lleva un FAIL real (terminal/editor web retirados) y D9/D10-humano quedan NOT_RUN declarados. La numeración D1–D12 es de este benchmark (la skill no la trae etiquetada, H-447-01). |
| AC2 — MCP directo vs CLI/SDK vs Code Mode, simple y lote dependiente, 3 reps | PASS | Tabla medida en `comparativa-ac2.md` con llamadas, bytes reales por capa, latencia fría/caliente, 0 reintentos y 0 intervenciones humanas en las 48 ejecuciones. Tokens: NOT_RUN en las cuatro rutas (el harness no los expone). La payload de descubrimiento en Code Mode difiere (H-447-07) y queda declarada en la propia tabla. |
| AC3 — Operaciones nativas, restricciones, alternativas y hashes; brechas sin tareas espurias | PASS | Registro en `registro-operaciones.md`: 8 hallazgos nuevos numerados (H-447-01…08), sin reportar como brecha lo ya acreditado en IKF-406/407/441 ni como satisfecho lo allí pendiente. |

## Veredicto por superficie

| Superficie | Veredicto | Nota con evidencia |
|---|---|---|
| CLI | PASS | Descubrimiento, autoría con CAS (propose no escribe), Director inspect/propose/export, notebook, cast, NextDraw y transporte de biblioteca, todos con salida real. Fricciones H-447-02 y H-447-08. |
| MCP directo | PASS | `discover`, `lesson_validate`, `director_*` por stdio; propuesta sin deduplicar al repetir (3 `prp-*` distintos en 3 reps). |
| SDK generado | PASS | Cliente compilado desde el `sdk/agent.ts` fijado e invocado contra MCP real; mismas formas que MCP, con coste de frontera medido. Drift de tipos: test PASS (H-447-03 solo afecta a cifras del README). |
| Code Mode | PASS | Sesión Podman real vía `codemode_execute`: inspect→propose completado en 1 ronda, deduplicando la propuesta en las 3 reps; denegación de ops de propietario acreditada por `TestAgent441DenegacionesOwner`. Latencia ~0,44 s frente a ~2,4 ms de MCP: se compra aislamiento y reintento seguro, no velocidad. |
| Studio web (servido) | PASS parcial con FAIL declarado | Bienvenida y exportación HTML offline se leen y capturan (PASS); terminal y editor web están retirados con `410 web_ui_sunset` visible en captura (FAIL de esa superficie web, retirada intencional con remedio VS Code/CLI). |
| Wails nativo / VS Code | NOT_RUN | No se abrió ninguna GUI nativa en este sandbox. Motivo exacto, además de la ausencia de superficie: `director doctor` declara `gtk4` y `webkitgtk-6.0` `missing` (pkg-config) y `discover` declara `browser/chromium` `missing`. Ninguna captura web se atribuye a Wails. |
| NextDraw (materializado + CLI fijada) | PASS con límites | Importación progresiva de 5 capítulos y diagrama compuesto/exportado a SVG (PASS); captura web real en navegador y etiquetas vía compose con el pin actual: NOT_RUN / rechazado (H-447-04). |

## Presupuesto (coste de la ficha)

- **Checks focales** (definidos y medidos en `datos/results-comparativa.json`):
  `discover --scope agent`, `author validate`, `author propose` (sin escribir),
  `preflight --no-probe`, `director inspect`, `notebook run`,
  `jerga_check` sobre el fixture IKF-404.
  Suma medida: **0,221 s** (por comando: 0,0181 / 0,0176 / 0,0210 / 0,0158 /
  0,0185 / 0,0798 / 0,0499 s). Objetivo de la ficha: 15 min = 900 s.
  **Desviación: −899,779 s (0,02 % del objetivo).** El objetivo era un techo
  para los checks focales; cumplirlo por debajo no es una desviación adversa
  y no se presenta como mérito de rendimiento del producto más allá de estas
  corridas concretas en esta máquina sin carga artificial declarada.
- **Producción (aparte):** compilación del binario 7,651 s de reloj;
  `director export --strict` de 20 fotogramas 640×360: 1,380 s (CPU,
  libx264 por ffmpeg 9.0.2); materialización NextDraw (50 frames) sin
  cronómetro separado: se declara, no se estima.
- **GPU:** NOT_RUN. Nada se ejecutó sobre GPU ni se midió uso de GPU.
- **Revisión humana:** NOT_RUN como medida. Intervención humana durante las
  ejecuciones: 0 (ninguna aprobación, firma ni escucha fue necesaria o
  realizada — la escucha y la aprobación final siguen siendo del propietario,
  como recuerda IKF-407). La revisión de esta evidencia por el supervisor
  queda fuera del presupuesto medido.

## Comandos ejecutados (reales, con resultado)

Producto compilado fuera del árbol (el árbol del Core no se tocó):

```bash
cd ikasforge && go build -o /tmp/ikf447-work/ikasforge ./cmd/ikasforge   # 7,651 s, rc0
ikasforge --version --json        # dev / commit unknown (H-447-06)
ikasforge discover --json         # rc0, 214.500 bytes, 24 capacidades
ikasforge discover --scope agent --json   # rc0, 73.226 bytes
ikasforge author new course curso-447 --dir <tmp> --title "Curso benchmark 447"   # rc0
ikasforge author propose curso-447 practica --expect-sha <sha-real> --json  # ok:true, índice intacto
ikasforge author new lesson curso-447 practica --expect-sha <sha>   # en copia desechable, rc0
ikasforge author validate curso-447 --json    # ok:true, 2 lecciones
ikasforge validate <dir> --json   # rc2 (H-447-02);  validate -json <dir>  # ok:true
ikasforge preflight <curso> --json --no-probe # rc0, readyClaim:false
ikasforge notebook run --cell "x = 41" --cell "print(x + 1)" --json        # ok/ok, 42
ikasforge notebook run --cell "x = 41" --cell "assert x == 42" --cell "print(x + 1)" --json  # error con pista / ok 42 (rc proceso 0, H-447-05)
ffmpeg … testsrc 640x360 20f …; ikasforge director create/inspect/plan/export --strict  # inspect ok, MP4 20 frames (ffprobe independiente)
ikasforge director import-cast terminal-real-447.cast …   # rc0, 6 eventos
ikasforge director terminal-inspect <proyecto> --at-ms 1000|2000|3000 --json  # cuerpo progresivo
ikasforge director import-nextdraw secuencia --origin-label synthetic-equivalent  # rc0, 5 capítulos
ikasforge director nextdraw-chapters / nextdraw-status / nextdraw-link-editable / nextdraw-check-editable  # match:true
ikasforge export-html showcase-447 --out … --json  # 2 páginas, 0 degradaciones (hashes recomputados: 0 discrepancias)
ikasforge export-html curso-447 …   # rc1, rechazado sin artefacto (solo borradores)
ikasforge library import/export/preview (perfil desechable)  # ZIP 3.612 bytes, contentSha256 44efcab7…
nextdraw-cli compose/export/diagnose  # sin etiquetas: ok + SVG 14.149 bytes (con etiquetas: error, H-447-04)
python3 scripts/jerga_check.py examples/glosario-fixture-ikf404.json  # rc1, 3 avisos esperados
python3 -m unittest tests.test_jerga_check  # 8 tests OK
python3 datos/benchmark447.py        # comparativa CLI/MCP/SDK/Code Mode ×3 reps (datos/results-comparativa.json)
go test ./internal/director/ -run 'TestApproval407EmptyByRejected|TestApproval407RenewalPreservesContent' -count=1  # PASS
go test ./internal/discovery/ -run 'TestSDKDrift309|TestMedidas309|TestWireNames309' -count=1  # PASS
go test ./internal/sandbox/codemode/ -run 'TestAgent441|TestRecipes311ComparativeDobleLocal' -count=1  # PASS
```

No ejecutados, declarados: suite completa del producto (NOT_RUN en este
piloto), publicación a destino alguno (NOT_RUN, sin autorización), voz,
captura OBS, captura web NextDraw en navegador, GUI Wails/VS Code.

## Hashes de evidencia

| Artefacto | sha256 |
|---|---|
| Binario `ikasforge` (temporal, desde `0237c8e1`) | `f0ae556bb30e98c350d1794d3365ba98ae66a0cb27bd45271892563d644482c9` |
| `datos/results-comparativa.json` | `34d876c080d0599e1e3d00aab0bf8dae3fae36c98dd8d32406f6a189ca01bc46` |
| `datos/terminal-real-447.cast` | `bb960672253e0aa64d4026bfa221ee5284a2efa427a964452552adf4c605cbf5` |
| `datos/flujo-447.nextdraw` | `dbe2adda55f1ccab3bd3521fbc9e46fb63ccea70b13e1b0c45307e1ff7f4a616` |
| `datos/flujo-447.svg` | `8bfb51788373cd1e20b73460ce858ee5e6d876e58940d8bfaa98fe25a31f22d1` |
| `capturas/01-bienvenida.png` | `17ccbf0fe8a40bc9f5bc4f34b6dbbbbfa17cde6f20b013fac55cf1d245be9a69` |
| `capturas/02-playground.png` | `c88846cf78ad77806a4b2089b04066c17492a83d0c1d622272913063eb078a77` |
| `capturas/03-export-index.png` | `dbf3ba21a95b07639e3afa9ee4addab1537b85d7b35ccdeb1868aa766d471633` |
| `capturas/04-export-escena1.png` | `599c559b68a2944b45be7961d02257573956c5df6a47cca8693ec18c67c1391a` |
| `capturas/05-export-escena2.png` | `db974c43d78eeb820da9bcfbf0c7c3f8ee63d3338dc32d4f181c92da4f46b119` |
| Manifiesto NextDraw importado | `198fef2cd2ff15c7bcf9c28b45c42cd93dc2bcebcdc8aa9fa9b774e3d1ef516d` |

Commits de esta entrega en la rama `ikf-447` (mensajes convencionales
≤100 caracteres, sin push): `0d4c6c1`
(`docs(ikf447): benchmark D1-D12 sobre Core, comparativa y registro`) y
`2f2a1b1` (`test(ikf447): datos crudos, capturas Studio y scripts del
benchmark`), más el commit que añade estos hashes. Base de la rama:
`3ae46f9`.

## Límites honestos

- «Agente fresco por ruta» = proceso y perfil XDG nuevos por ruta, mismo
  ejecutor (el autor de este piloto). No es un tercero virgen por ruta.
- Una sola máquina, sin carga artificial, una revisión del Core
  (`0237c8e1`) y fixtures sintéticos desechables. Las cifras de latencia son
  de estas corridas, no una certificación de rendimiento.
- La web ejercitada es el Studio servido (HTTP); la GUI nativa Wails y la
  extensión de VS Code no se abrieron (NOT_RUN con motivo exacto arriba).
- El Chromium usado para capturar pantallas es el de Playwright del host;
  la capacidad `browser/chromium` del producto consta `missing` en su
  propio `discover` y así se reporta.
- Nada de lo aquí medido firma, aprueba, adjunta ni publica: las propuestas
  `prp-*` quedan guardadas para revisión humana y las revisiones editoriales
  no se aplicaron (revisión 0 en todos los fixtures al cerrar).
