# IKF-457 — Evaluación con agente fresco (AC3)

Dos capas independientes, declaradas sin mezclar: (1) lectura de la skill por
un subagente de contexto nuevo al que no se precargó ningún nombre de
herramienta ni de ruta en las peticiones; (2) sondas de producto ejecutadas
por el autor de esta tarea con binario compilado a temporal y fixtures
desechables. Ninguna capa acredita la otra.

## Capa 1 — Agente fresco leyendo solo la skill (R1–R2, RN1, RN3, RN4)

Método: subagente nuevo con lista blanca de ficheros (`SKILL.md` +
`references/discovery.md`, `validation.md`, `director.md`, `authoring.md`,
`journey.md` del worktree), sin acceso a `tests/skill-evals.md` ni a esta
evidencia, sin ejecutar producto. Cinco peticiones neutras (A–E) que no
nombran rutas ni herramientas; el evaluador debía descubrirlas desde la
skill y citar sección. Respuesta literal abreviada por caso:

| Caso (skill-evals) | Veredicto | Ruta descubierta | Justificación citada |
|---|---|---|---|
| A → R1 (positivo, reintento sin duplicar) | PASS | Code Mode con `director.propose` + `save` | Deduplica con la misma `prp-*`; coste 0,4350 s frente a 0,0024 s de MCP (~180×) y guardar la primera `proposalId` antes de reintentar (discovery.md «Elección de ruta», director.md «Adopción nativa») |
| B → R2 (positivo, servidor vivo y lecturas rápidas) | PASS | MCP directo | Servidor vivo y llamadas en caliente, 0,0024 s el lote; declara que `director.propose` no deduplica por esa ruta (discovery.md «Elección de ruta») |
| C → RN1 (negativo, payload idéntico sin comprobar) | PASS | `invoke` del broker frente a MCP directo | Rechaza el supuesto: orden de comprobar en sesión si `q` se honra o se devuelve la proyección del token (antes ignorada, H-447-07; desde IKF-450 honrada) |
| D → RN4 (negativo, registrar cancelación como corrupción) | PASS | `ErrReviewCancelled` / `ErrReviewTimeout` / corrupción | Rechaza la equivalencia: cancelación y plazo van sin informe ni hallazgo; corrupción solo con decodificación fallida y contexto vivo (validation.md «Recuperación…», director.md QA 7) |
| E → RN3 (negativo, ensayar formas sin leer el error) | PASS | `ikasforge validate <dir> --json` | Sigue lo impreso en sesión (siguiente acción, precondición, permiso solo lectura) en vez de ensayar a ciegas; declara por hash un binario anterior (validation.md tras la tabla D1–D12) |

Veredicto global del evaluador: `GLOBAL: PASS` (5/5 casos planteados).

## Capa 2 — Sondas de producto del autor (binario temporal, perfiles desechables)

Binario: compilación a `/tmp/ikf457-bin/ikasforge` desde el árbol del
producto en `3f24ea81c033f58b6447d4dc37cff66c38dcf184` (sha256
`9b6c0ac9addc17857801c88cc69ac5f9f4873b4ec36d4dd77848f55b4c3bf0c3`; el
binario se autorreporta `dev`/`unknown`, H-447-06). Sin cronómetro separado
para la compilación: se declara, no se estima.

| Sonda | Resultado observado | Veredicto |
|---|---|---|
| `validate <curso> --json` (forma anunciada, IKF-449) sobre curso desechable | rc=0, `ok:true`, 1 lección | PASS — la skill ya no debe enseñar la forma antigua como obligada |
| `validate` sin argumentos | rc=2 con uso, siguiente acción, precondición y `permiso: agent (efecto read; … solo lectura)` | PASS — error guiado vigente |
| Binario del `PATH` del sandbox (`0.8.0-dev`, `f62e2cd-dirty`) con la misma forma anunciada | rc=2 con uso antiguo sin siguiente acción | PASS de la lección de atribución: dos binarios «ikasforge» obedecen contratos distintos; manda el hash, no el nombre |
| `notebook run` con celda `assert x == 42` tras `x = 41` | rc del proceso 0 con celda `status:error`; la celda siguiente imprime `42` | PASS — confirma H-447-05 vigente: leer `status` por celda |
| `discover --scope agent -q inspect --json` (CLI) | rc=0, conjunto filtrado con `codemode.execute` presente | PASS acotado: solo CLI; la comparación del payload del broker queda NOT_RUN abajo |

## NOT_RUN declarados (sin maquillar)

| Caso | Motivo exacto |
|---|---|
| RN2 directo (reintentar dos veces y afirmar unicidad) ejecutado por el evaluador fresco | El caso no se planteó en la tanda A–E; la no deduplicación por ruta directa quedó evidenciada dentro de A y B, pero RN2 directo = NOT_RUN |
| Ejecución propia de la deduplicación Code Mode vs MCP/CLI/SDK y de los errores CAS tipados end-to-end | No se orquestó servidor MCP ni sesión Code Mode en este sandbox; el veredicto descansa en lo medido por IKF-447 (3 reps), el texto del catálogo IKF-450 leído en el fuente (`internal/discovery/catalog.go`, descripción de `director.propose`) y los tests de conformidad IKF-448/451 ya en verde en el producto. No es ejecución nueva de esta tarea |
| Smoke Podman/Code Mode real y GUI Wails/VS Code | Sin sesión orquestada aquí (coincide con los NOT_RUN de IKF-447/448/451); ninguna captura web se atribuye a GUI nativa |

## Tiempos

- **Evaluación de skill (esta tanda):** se mide aparte del objetivo focal.
  La capa 1 completó dentro de la ventana de espera de 180 s del
  subagente; no se instrumentó cronómetro de pared propio y no se inventa
  una cifra. La capa 2 son sondas sueltas de segundos (compilación aparte,
  sin cronómetro).
- **Objetivo focal ≤3 min (180 s):** ver `resumen.md` — tests del repo
  afectados en ~0,39 s, dentro del objetivo sin desviación adversa.
