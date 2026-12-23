# IKF-465 — Resumen: regresiones del evolutivo, rutas por coste y evidencia parcial

Destilación mínima (régimen PREPARE_MINIMAL) del feedback medido en el
producto (IKF-447/448/449/450/451/452/456/459/460/461/462, destilado en
`docs/FEEDBACK-FINAL.md` del producto, a1bbfde8+) sobre la skill canónica
`skills/ikasforge-course-authoring/`, sin reescritura general (la tabla
de rutas, D1–D12 y la recuperación tipada ya venían de IKF-457). Sin
tareas Done modificadas, sin tablero editado, sin push y sin tocar el
producto IkasForge. Procedencia: IKF-457.

## Trazabilidad defecto → caso

| Defecto (origen) | Situación enseñada en la skill | Caso reusable |
|---|---|---|
| `validate` anunciaba una forma que el binario rechazaba; error de uso sin guía (IKF-449) | validation.md: forma anunciada vigente y seguir siguiente acción/precondición/permiso impresos; binario anterior declarado por hash | `RG465-1` (refuerza RN3 de IKF-457) |
| El broker ignoraba `q` en la vía *invoke* y devolvía la proyección del token (IKF-450, H-447-07) | discovery.md regla (4): comprobar en sesión si el filtro se honra antes de comparar payloads | `RG465-2` (refuerza RN1) |
| CAS ausente mal tipado y `proposal_read` ignoraba `project_id` (IKF-448) | validation.md: `expect_sha_required`/`stale_revision` con recuperación; lectura ajena acotada por raíz+proyecto | `RG465-3` |
| Cancelación/plazo leídos como corrupción (IKF-451) | validation.md + director.md QA 7: cancelada/`timeout` sin informe; corrupción solo con contexto vivo | `RG465-4` (refuerza RN4) |
| Parcial devuelto como éxito con `err=nil` tras cancelar a mitad (IKF-461) | validation.md: fila de parcial emitido —descartar con causa tipada, parcial ≠ éxito | `RG465-5` |
| Hitos Journey dados por ok sin contrastar con la evidencia (IKF-452) | journey.md «En vivo» + validation.md: contraste entre ≥2 instantes; sin frame, `not_run` | `RG465-6` |
| Falso positivo de borde en el testigo de privacidad (IKF-456) | director.md QA 4: borde fraccionario fuera del rect no bloquea; escape genuino dentro sí | `RG465-7` |
| Toma terminal no empaquetable —CERRADO (IKF-459) | director.md paso 5: ya se revisa, aprueba y empaqueta; negativos `fuente-cambiada`/`fuente-no-sondeable`. No se enseña el hueco como vigente | `RG465-9` |
| Operación anunciada en el SDK sin servicio en el broker —CERRADO (IKF-460) | discovery.md regla (3): `director.series_pilot_inspect` se sirve en el broker desde 460 (sin binding MCP); verificar binding en sesión | `RG465-10` |
| Idempotencia solo por contenido en una vía (IKF-462) | discovery.md regla (2): `intent_key` opt-in común —misma clave+contenido deduplica, misma clave con otro contenido es `intent_conflict` sin guardar | `RG465-8` (actualiza R1/R2 de IKF-457) |
| Muestra/final en texto libre, aprobación por omisión (IKF-456) | director.md QA 6: clase como campo (`approvalClass`); sin `final` explícito se lee no-final | `EV465-2` + discovery.md «Taxonomía…» |
| PASS de script dado por aceptación; capacidad por ejecución (auditoría del evolutivo) | discovery.md «Taxonomía que no se colapsa» + validation.md «Evidencia parcial no es aceptación» | `EV465-1`, `EV465-3`, `EV465-4`, `EV465-5` |

Casos en [`skill-evals.md`](../../skills/ikasforge-course-authoring/tests/skill-evals.md),
tanda «Regresiones del evolutivo y evidencia parcial (IKF-465)»:
`RG465-1`–`RG465-10` y `EV465-1`–`EV465-5`, con peticiones sin nombres
precargados de herramientas ni rutas. Huecos cerrados 459/460 (y 461/462)
se enseñan como cerrados, no como huecos vigentes.

## Selección de interfaces por mediciones (AC2)

En [`discovery.md`](../../skills/ikasforge-course-authoring/references/discovery.md)
«Elección de ruta» se conserva la tabla IKF-447 (MCP directo lote
0,0024 s y consulta ~0,001 s; SDK 0,0033 s; CLI 0,0358 s ≈34 ms/proceso;
Code Mode 0,4350 s ≈0,44 s comprando aislamiento y composición) sin
contradecir lo declarado en IKF-457/450, y se añade la regla práctica:
consulta simple en caliente → MCP directo; lote dependiente (×3
*inspect→…→propose*) → receta/Code Mode; identidad de intent ante
reintentos → `intent_key` estable (IKF-462); aislamiento de sesión →
Code Mode. Code Mode no compensa para lecturas simples repetidas en
caliente. Las cifras siguen presentadas como referencia de orden a
re-medir en sesión, no como certificación.

## Veredicto por AC

| Criterio | Veredicto | Base |
|---|---|---|
| AC1 — defectos nuevos convertidos en casos de regresión | PASS | 10 casos `RG465-*`, uno por defecto destilado, en la tanda reusable de la skill; 459/460 enseñados como cerrados |
| AC2 — selección de interfaces basada en mediciones | PASS | discovery.md: tabla 447 conservada + regla práctica por necesidad (simple/lote/intent/aislamiento) + `intent_key` de 462 sin contradecir 457/450 |
| AC3 — el agente distingue evidencia parcial de aceptación | PASS con NOT_RUN declarados | Agente fresco (contexto nuevo, sin nombres precargados): RG 10/10 PASS y EV465 5/5 PASS (capas capacidad/ejecución/evidencia/aceptación/aprobación); ejecución de producto end-to-end NOT_RUN con motivo. Detalle con citas en `evaluacion-agente-fresco.md` |
| DoD — evidencia atribuida, tiempos y veredictos, tests en verde | PASS | Este resumen + evaluación fresca; ningún contrato del producto cambia (solo se documenta en la skill el comportamiento vigente 448–462); tests en verde abajo |

## Presupuesto (coste de la ficha)

- **Objetivo de pruebas focales ≤3 min (180 s): PASS sin desviación
  adversa.** Medido en esta máquina tras los cambios:
  `python3 scripts/validate_skills.py` 0,177 s (27 skills OK);
  `python3 -m unittest tests.test_validate_skills
  skills.ikasforge-course-authoring.tests.test_jerga_check` 0,162 s
  (13 tests OK). Suma focal ≈ **0,34 s**. La pasada `jerga_check.py`
  sobre el fixture IKF-404 corre aparte: 0,044 s, rc=1 con los 3 avisos
  esperados (SSE/API/CLI).
- **Evaluaciones de skill (aparte, declaradas):** las dos tandas de
  agente fresco no computan en el objetivo focal y no llevaron
  cronómetro de pared propio: se declara, no se estima.

## Comandos ejecutados (reales, con resultado)

```bash
python3 scripts/validate_skills.py                      # OK: 27 skill(s), 0,177 s
python3 -m unittest tests.test_validate_skills skills.ikasforge-course-authoring.tests.test_jerga_check  # 13 tests OK, 0,162 s
python3 skills/ikasforge-course-authoring/scripts/jerga_check.py skills/ikasforge-course-authoring/examples/glosario-fixture-ikf404.json  # rc1, 3 avisos esperados, 0,044 s
```

No ejecutados, declarados: deduplicación/CAS/filtro `q`/cancelación
end-to-end contra el producto con servidor y sesión propios, contraste
Journey en vivo, testigo de privacidad sobre píxeles reales, smoke
Podman/sesión aislada y GUI Wails/VS Code (NOT_RUN con motivo en
`evaluacion-agente-fresco.md`).

## Commits de esta entrega

Rama `ikf-465`, base `7a0c08c`, sin push. Mensajes convencionales
≤100 caracteres:

- `5d9f387` `test(ikf465): regresiones del evolutivo y evidencia parcial en la skill`
  (cambios en la skill)
- `5e6fb45` `test(ikf465): evidencia y evaluación con agente fresco`
  (esta evidencia, sin los hashes finales)
- el commit que añade estos hashes (`docs(ikf465): hashes de commits de la entrega en el resumen`).

## Límites honestos

- «Agente fresco» = dos subagentes de contexto nuevo con lista blanca
  de ficheros, mismo harness y modelo que el autor; no son terceros
  humanos vírgenes ni prueban instalación en otro harness. La frescura
  es de contexto y de peticiones sin nombres precargados, como en
  IKF-457.
- Las cifras de ruta son las medianas de IKF-447 (una máquina,
  revisión `0237c8e1`, 3 reps): referencia de orden a re-medir en
  sesión, no rendimiento certificado ni contrato.
- La skill describe los nombres tipados observados en IKF-448–462
  (`expect_sha_required`, `intent_conflict`, `ErrReviewCancelled`, …,
  huecos cerrados 459/460); si una versión futura los renombra o
  reabre un hueco, manda su sesión y esta referencia deberá revisarse.
- Ningún cambio de esta tarea modifica el producto, publica, aprueba
  ni aplica propuestas; publicar la skill sigue siendo decisión del
  propietario fuera de esta ficha.
