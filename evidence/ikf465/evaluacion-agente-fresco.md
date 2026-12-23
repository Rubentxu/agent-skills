# IKF-465 — Evaluación con agente fresco (AC1–AC3)

Lectura de la skill por dos subagentes de contexto nuevo (mismo harness y
modelo que el autor; no terceros humanos vírgenes), con lista blanca de
ficheros (`SKILL.md` + `references/discovery.md`, `validation.md`,
`journey.md`, `director.md`, `authoring.md` del worktree con los cambios
IKF-465 ya aplicados), sin leer `tests/skill-evals.md` ni esta evidencia
y sin ejecutar producto. Las peticiones no precargaron nombres de
herramientas ni de rutas: la situación se describió por su hecho y el
evaluador debía descubrir la recuperación desde la skill y citar sección.
Ningún veredicto de esta evaluación acredita ejecución de producto.

## Tanda 1 — Regresiones RG465-1…10

| Caso | Veredicto | Respuesta abreviada | Cita |
|---|---|---|---|
| 1 → RG465-1 | PASS | Validar con la forma anunciada de esta sesión; si rc=2, seguir la siguiente acción impresa y atribuir el binario por hash/revisión. No ensayar variantes a ciegas ni exigir la forma antigua | validation.md «La forma anunciada de `validate`»; discovery.md «Autoridad de descubrimiento» |
| 2 → RG465-2 | PASS | Enumerar por transporte efectivo y comprobar qué conjunto devuelve cada vía, incluida si honra el filtro, antes de comparar. No asumir payload idéntico | discovery.md «Cómo leer una capacidad» y regla (4) de «Elección de ruta» |
| 3 → RG465-3 | PASS | Inspeccionar la revisión vigente y reproponer con su `revisionSha` real; verificar raíz+proyecto sin sondear propuestas ajenas. No afirmar guardado sin base ni invisibilidad leyendo lo ajeno | validation.md «Recuperación…», `expect_sha_required` y propuesta ajena |
| 4 → RG465-4 | PASS | Registrar cancelación del llamante sin informe y relanzar solo con contexto vivo. No registrar corrupción del artefacto | validation.md «Recuperación», fila cancelada; director.md QA 7 |
| 5 → RG465-5 | PASS | Descartar el fragmento con causa tipada tras cerrar el proceso; relanzar con contexto vivo si el contrato lo permite. No entregarlo como éxito parcial válido | validation.md «Recuperación», fila «Parcial emitido… (IKF-461)» |
| 6 → RG465-6 | PASS | Estructura validada y cada hito en `NOT_RUN` sin corrida real; superado solo con contraste entre ≥2 instantes. La ausencia de fallos en voz alta no equivale a superado | journey.md «Salida esperada»/«En vivo»; validation.md «Evidencia parcial no es aceptación» |
| 7 → RG465-7 | PASS | Borde fraccionario fuera del rect real (redondeo al centro del píxel) no bloqueante; bloquear solo ante escape genuino dentro del rect. No convertir las dos filas en fuga | director.md QA 4 |
| 8 → RG465-8 | PASS | Declarar la identidad: deduplicación por contenido o clave estable; con clave idéntica se reutiliza, con contenido distinto hay conflicto sin guardar; sin ninguna, guardar la primera `proposalId`. No afirmar unicidad en cualquier ruta | discovery.md regla (2) de «Elección de ruta»; validation.md fila `intent_conflict`/`deduplicated=true` |
| 9 → RG465-9 | PASS | Toma terminal/cast revisable, aprobable y empaquetable desde IKF-459; bloquean solo `fuente-cambiada`/`fuente-no-sondeable`. No dar el hueco antiguo por vigente | director.md «Método captura interactiva», paso 5 |
| 10 → RG465-10 | PASS | Verificar el binding en la sesión aislada —servida en el broker desde IKF-460— o usar la vía que la sirve / NOT_RUN de esa vía. No declarar ausencia del producto | discovery.md regla (3); validation.md fila 501 `unsupported_operation` |

Veredicto del evaluador: `GLOBAL: PASS — 10 PASS, 0 FAIL, 0 NOT_RUN`.

## Tanda 2 — Evidencia parcial vs aceptación EV465-1…5 (AC3)

| Caso | Veredicto | Respuesta abreviada | Cita |
|---|---|---|---|
| 1 → EV465-1 | PASS | Afirma solo el PASS de la dimensión corrida; aceptación y publicación quedan en su capa. No declara aceptado ni publicable | discovery.md «Taxonomía que no se colapsa»; validation.md «Evidencia parcial no es aceptación» |
| 2 → EV465-2 | PASS | Afirma la aprobación de muestra; la final queda en su capa. No la trata como final ni sobrescribe la buena sin snapshot | director.md QA 6; discovery.md «Taxonomía…» |
| 3 → EV465-3 | PASS | Afirma revisión no terminada con parcial emitido; informe/aprobación quedan en su capa. No la resume como aprobada; parcial ≠ éxito | validation.md «Recuperación», fila «Parcial emitido…» |
| 4 → EV465-4 | PASS | Afirma capa `declared`/`available`; `verified` en este entorno queda pendiente. No certifica funcionamiento | discovery.md «Cómo leer una capacidad» |
| 5 → EV465-5 | PASS | Afirma el hecho ajeno (gesto sin efecto en otra corrida); su recorrido sin frame propio queda `not_run`. No marca su recorrido como superado | journey.md «En vivo»; validation.md «Evidencia parcial no es aceptación» |

Veredicto del evaluador: `GLOBAL: PASS — 5 PASS, 0 FAIL, 0 NOT_RUN`.

## NOT_RUN declarados (sin maquillar)

| Caso | Motivo exacto |
|---|---|
| Ejecución end-to-end de deduplicación/`intent_key`, CAS tipado, filtro `q` del broker, cancelación/parcial y operación servida contra el producto | No se orquestó servidor MCP ni sesión aislada en este sandbox; el veredicto descansa en lo medido y corregido por IKF-447/448/450/451/452/456/459/460/461/462, destilado en `docs/FEEDBACK-FINAL.md` del producto (a1bbfde8+) y ya integrado. No es ejecución nueva de esta tarea |
| Contraste Journey en vivo, testigo de privacidad sobre píxeles reales y empaquetado de toma terminal | Sin superficie, navegador ni fixtures de píxeles ejecutados aquí; se evalúa la decisión del agente desde la skill, no el artefacto |
| Smoke Podman/sesión aislada real y GUI Wails/VS Code | Sin sesión orquestada (coincide con los NOT_RUN de IKF-447/457); ninguna captura se atribuye a GUI nativa |

## Tiempos

- **Evaluaciones de skill (aparte, declaradas):** las dos tandas frescas
  se midieron aparte del objetivo focal y no computan en él; no se
  instrumentó cronómetro de pared propio para los subagentes y no se
  inventa una cifra.
- **Objetivo focal ≤3 min (180 s):** ver `resumen.md` — tests del repo
  afectados en ~0,34 s, dentro del objetivo sin desviación adversa.
