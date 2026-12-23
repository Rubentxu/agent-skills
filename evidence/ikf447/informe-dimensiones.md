# IKF-447 — Informe del benchmark por dimensión (D1–D12)

Piloto de solo lectura sobre Core. Producto sin modificar: binario compilado a
temporal desde el árbol `ikasforge` en `0237c8e1799284f386b3e91d356ea6eb9eaabc13`
(`go build -o /tmp/ikf447-work/ikasforge ./cmd/ikasforge`, 7,651 s; sha256 del
binario `f0ae556bb30e98c350d1794d3365ba98ae66a0cb27bd45271892563d644482c9`).
Skill usada como checklist:
`skills/ikasforge-course-authoring/` en la revisión `3ae46f9` de este repo.

## Numeración D1–D12 (declaración necesaria)

La skill en `3ae46f9` **no etiqueta** ninguna dimensión como D1–D12: la lente
Ensayo ([validation.md](../../skills/ikasforge-course-authoring/references/validation.md))
enumera nueve dimensiones con nombre propio. Este benchmark las numera así,
sin inventar contenido: D1 = Descubrimiento (la puerta de entrada que la
propia skill declara en `discovery.md`), D2–D10 = las nueve de Ensayo en su
orden literal, D11 = terminal real grabada y D12 = workflow gráfico y
diagrama progresivo (las tres producciones que pide AC1, con la terminal como
producción propia). La discrepancia con el enunciado «D1–D12 viven en la
skill» queda registrada como hallazgo H-447-01 del registro de operaciones:
a fecha de esta revisión no existen esas etiquetas en la skill.

Método de «agente fresco por ruta»: no se invocó un LLM virgen por ruta. Cada
ruta ejecutó en un proceso nuevo con perfil XDG desechable propio
(`XDG_DATA_HOME/STATE/CACHE` bajo `routes2/<ruta>/xdg/`), copia idéntica del
mismo fixture (curso `curso-447` + proyecto Director recreado por ruta desde
la misma fuente de 100 fotogramas) y sin estado compartido salvo la lectura
del fixture maestro. Así queda declarado: frescura de proceso y perfil, no de
contexto de modelo (igual que los ensayos IKF-437/IKF-404 de la propia skill).

## Tabla de veredictos

| Dim | Dimensión (lente) | Veredicto | Evidencia decisiva |
|---|---|---|---|
| D1 | Descubrimiento (`discovery.md`) | PASS | `discover --json` rc0: 24 capacidades (18 `available`, 3 `missing`, 3 `not-run`), 59 operaciones semánticas; `--scope agent` 73.226 bytes guardados en `datos/discover-agent.json`. Faltan declarados: `browser/chromium`, `obs/studio`, `voice/local-tts` y los tres `notebook/not-run/*`. |
| D2 | Estructura (Ensayo) | PASS | `author validate curso-447 --json` → `ok:true`, 2 lecciones. `validate -json <dir>` → `ok:true`. Fricción: `validate <dir> --json` (forma anunciada en `--help`) → rc2, ver H-447-02. |
| D3 | Fidelidad (Ensayo) | PASS | `TestSDKDrift309`, `TestWireNames309`, `TestMedidas309` PASS en esta revisión; recetas IKF-311/IKF-441 ejecutadas contra el broker real (ver D4/D12 y comparativa). Las cifras de `sdk/README.md` están obsoletas (H-447-03). |
| D4 | Práctica (Ensayo/Entorno) | PASS acotado | Notebook de kernel compartido: `x=41` → `assert x==42` da `status:error` con pista (`AssertionError: pista: x vale 41`) → `print(x+1)` da `ok` y `42`. Code Mode en sesión Podman real: inspect→propose completado (ver comparativa). Sub-counter: examen tipado rojo-verde `examiner:check`, NOT_RUN (el scaffold no lo declara; no se inventó). Backend notebook declarado por el propio Core: `local-persistent`, 0/9 capacidades certificadas por sonda. |
| D5 | Experiencia (Ensayo/Journey) | FAIL en web | Studio web servido real: bienvenida OK (captura 01). Playground: terminal y editor Monaco retirados con banner `410 web_ui_sunset` visible en captura 02 («usa la extensión IkasForge Aula para VS Code o la CLI»). Lectura de exportación HTML offline OK (capturas 03–05). VS Code y Wails nativo: NOT_RUN (sin superficie abierta aquí; `director doctor` declara `gtk4` y `webkitgtk-6.0` `missing` por pkg-config). Ninguna evidencia web se atribuye a Wails. |
| D6 | No regresión (Ensayo) | PASS acotado | Tras `author propose` sobre copia fresca, sha256 de `lessons/bienvenida.yaml` y de `modules/modulo-1.yaml` idénticos antes/después; `revision` editorial del proyecto Director sigue en 0 tras tres proposes. Tests afectados ejecutados: `TestApproval407*` (2), `TestSDKDrift309`/`TestWireNames309`/`TestMedidas309`, `TestAgent441*` (5) y `TestRecipes311ComparativeDobleLocal`, todos PASS. Suite completa del producto: NOT_RUN en este piloto (no se declara verde global); los rojos preexistentes en base ya constan en `docs/ikf441-agentes.md` y no se re-atribuyen. |
| D7 | Preparación (Ensayo/Entorno) | PASS | `preflight <curso> --json --no-probe` rc0: plan estático sin descargar ni arrancar, `readyClaim:false`, dependencias `no-comprobada`/`ausente` con remedio nombrado. `director doctor --json`: ffmpeg/ffprobe 9.0.2 `ok`; voz `no-instalado`/`incompatible` declaradas, sin síntesis intentada. |
| D8 | Transporte (Ensayo/Replay/Distribución) | PASS acotado | Showcase: `export-html` → 2 páginas, 12 ficheros, 0 degradaciones, 0 redacciones; recomputo independiente de los 11 hashes del manifiesto `export-manifest.json`: 0 discrepancias. Biblioteca en perfil desechable: `library import` + `library export` ZIP (6 ficheros, 3.612 bytes, `contentSha256 44efcab7…`) + `library preview --json` con inventario y hashes. Curso solo-borrador: `export-html` rechaza en falso cerrado («no produce ninguna página exportable», rc1, sin artefacto) — NOT_RUN para exportar el curso con drafts, igual que en el piloto IKF-220. La lista de biblioteca muestra «0 lecciones» para el curso importado porque ambas lecciones están en borrador; el ZIP sí viaja con `lessons/*.yaml`. |
| D9 | Publicación (Ensayo/Distribución) | NOT_RUN | Sin destino autorizado en esta tarea: no se publicó ni se desplegó nada, no se tocaron catálogos HTTPS. No se maquilla como PASS. |
| D10 | Jerga no presentada (Ensayo, IKF-404) | PASS automático; NOT_RUN humano | `python3 scripts/jerga_check.py examples/glosario-fixture-ikf404.json` → rc1 con los 3 avisos esperados (`SSE L1-S1`, `API L2-S1`, `CLI L2-S2`; JWT asumido, WS solo en código). `python3 -m unittest tests.test_jerga_check` → 8 tests OK. La comprobación por una persona (J8) queda NOT_RUN: ningún PASS automático la sustituye, según la propia lente. |
| D11 | Terminal real grabada (AC1) | PASS | Sesión real de `sh` bajo PTY registrada en asciicast v2 (`datos/terminal-real-447.cast`, sha256 `bb960672…`), importada con `director import-cast` (6 eventos, 3.511 ms). `director terminal-inspect --at-ms` en 1000/2000/3000: el cuerpo progresa (cursorY 0→3→5; a los 3000 ms la pantalla contiene `42`), cumpliendo la regla de IKF-406 de no inspeccionar solo la cola. Secuencia causal además ejecutada en notebook (D4). |
| D12 | Workflow gráfico y diagrama progresivo (AC1) | PASS con límites | Gráfico: recorrido Studio web real con capturas en `capturas/` (bienvenida y exportación offline legibles; terminal/editor web retirados, ver D5). Progresivo: paquete NextDraw materializado de 5 capítulos importado con `director import-nextdraw --origin-label synthetic-equivalent` (50 frames, manifiesto sha256 `198fef2c…`, 5 pasos con huella), inventariado con `nextdraw-chapters`/`nextdraw-status`. Diagrama compuesto con el binario fijado `nextdraw-cli v0.11.0`: `compose` sin etiquetas → 4 nodos + 3 flechas, `export --format svg` (14.149 bytes) y `diagnose` sin defectos; editable vinculado por huella con `nextdraw-link-editable`/`nextdraw-check-editable` → `match:true`. Etiquetas de nodo/conexión vía compose: rechazadas por el pin actual (H-447-04). La captura web real de NextDraw en navegador: NOT_RUN declarado (el ejemplo es sintético equivalente, como rotula su README). |

## Producciones de AC1, una a una

- **Terminal real:** D11. Grabada tecleando en un PTY vivo, no una tarjeta
  PNG ni el `.cast` sintético versionado de ejemplo.
- **Workflow gráfico:** D5/D12. Studio servido en `127.0.0.1:18447`
  (`--fake-terminal`, perfil XDG desechable, Chromium de Playwright presente
  en el host vía `executable_path`; la capacidad `browser/chromium` del
  producto sigue `missing` según su `discover`, y no se acredita lo contrario)
  + exportación HTML servida en local y capturada página a página.
- **Diagrama progresivo:** D12. Cinco capítulos NextDraw con intervalos,
  huellas por paso y texto alternativo; más el diagrama compuesto y exportado
  a SVG en `datos/flujo-447.svg`.

## Garantía crítica con contraste independiente (DoD)

La garantía de mayor riesgo tocada por este piloto es la de IKF-407: aprobar
sin decir quién aprueba. Contraste independiente ejecutado en esta revisión:
`go test ./internal/director/ -run TestApproval407EmptyByRejected|TestApproval407RenewalPreservesContent -count=1`
→ ambos PASS (15,75 s y 15,92 s), sin que este piloto firme aprobación alguna.
El control positivo del mismo test (renovar conserva contenido y cambia la
procedencia) también pasa. El resto de hallazgos D2–D6 de IKF-407 no se
re-evalúan aquí: constan en `docs/FEEDBACK-FINAL.md` y se citan como
antecedente, no como veredicto nuevo.
