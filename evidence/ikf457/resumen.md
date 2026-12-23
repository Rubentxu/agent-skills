# IKF-457 — Resumen: actualización de la skill canónica desde el benchmark

Actualización mínima de `skills/ikasforge-course-authoring/` (la skill
canónica; sin skill nueva ni catálogo paralelo) y de su tanda de
evaluaciones, justificada únicamente por el benchmark IKF-447
(`evidence/ikf447/`) y por los contratos posteriores IKF-448/449/450/451
del producto. Procedencia: IKF-437, IKF-441. Sin tareas Done modificadas,
sin tablero editado, sin push, sin tocar el producto IkasForge.

## Trazabilidad hallazgo → cambio

| Origen | Brecha demostrada | Cambio en la skill |
|---|---|---|
| H-447-01 | La skill no etiquetaba D1–D12 (la numeración era del benchmark) | [validation.md](../../skills/ikasforge-course-authoring/references/validation.md): etiquetas D1–D12 con origen declarado (D1 Descubrimiento, D2–D10 Ensayo, D11 terminal real, D12 workflow/diagrama), distinguidas de los casos D1–D12 de IKF-406 |
| H-447-02 + IKF-449 | `validate <dir> --json` (forma anunciada) fallaba en la base 447; IKF-449 la acepta y su error de uso guía con siguiente acción/precondición/permiso | validation.md: se enseña la forma anunciada vigente y seguir el error impreso; la forma legada `-json` queda como compatibilidad, no como redescubrimiento. Sonda propia en binario actual: rc=0 anunciada, rc=2 guiado sin argumentos |
| H-447-05 | `notebook run` cierra rc=0 con una celda en `status:error` | validation.md (D4 Práctica): leer `status`/`evalue` por celda, nunca solo el rc. Confirmado por sonda propia vigente |
| H-447-06 | Builds desde el árbol declaran `commit:"unknown"`; atribuir por versión autorreportada induce contratos equivocados | [discovery.md](../../skills/ikasforge-course-authoring/references/discovery.md): atribuir con revisión externa + `sha256sum` del binario. Reproducido en 457: el binario del `PATH` rechazaba la forma anunciada que el compilado acepta |
| H-447-07 + IKF-450 | El broker ignoraba `q` en la vía *invoke* (447); IKF-450 lo corrige y declara la `q` en el catálogo | discovery.md (regla 4): no asumir payload idéntico; comprobar en sesión si `q` se honra o se devuelve la proyección del token, con ambos hechos fechados |
| H-447-04 | El pin NextDraw observado (CLI 0.11.0) rechaza `label` pese a estarlo en otra guía | [director.md](../../skills/ikasforge-course-authoring/references/director.md) «Relaciones estáticas»: comprobar etiquetas contra el pin efectivo; si se rechazan, componer sin etiquetas y declarar NOT_RUN |
| H-447-08 | Sin informe válido, el CLI diagnostica la revisión antes que la firma `--by` ausente | director.md (QA 6): aprobar exige informe válido + firma explícita; preparar el informe antes de concluir que falta la firma |
| IKF-447 comparativa + IKF-450 | La skill no enseñaba elección de ruta por coste/autoridad ni la asimetría de deduplicación declarada en catálogo y guía de recetas del producto | discovery.md «Elección de ruta» (tabla MCP 0,0024 s / SDK 0,0033 s / CLI 0,0358 s / Code Mode 0,4350 s del lote 447, autoridad y no-dedup por ruta, excepción `series_update_propose`) y puntero en director.md «Adopción nativa» |
| IKF-448 | Errores tipados por transporte y CAS (`expect_sha_required`, `stale_revision`, `reserved_to_person`, no servida pese a anunciada/SDK, revocación, presupuesto) sin referencia de recuperación en la skill | validation.md «Recuperación ante errores tipados» (tabla compacta) + cláusula CAS en [authoring.md](../../skills/ikasforge-course-authoring/references/authoring.md) y en director.md «Custodia mínima» |
| IKF-451 | Cancelación/plazo tipados (`ErrReviewCancelled`/`ErrReviewTimeout`) distintos de corrupción; `running` desconocido conserva la reserva y el replay no duplica | validation.md (filas de recuperación) + director.md (QA 7) |
| D5 (447) / retirada web | El Studio web servido retira terminal/editor (410): una captura web no acredita experiencia en vivo ni GUI nativa | [journey.md](../../skills/ikasforge-course-authoring/references/journey.md) «En vivo» + fila D5 en validation.md |
| AC3 (esta ficha) | Sin casos de ruta/errores sin nombres precargados en la tanda reusable | [skill-evals.md](../../skills/ikasforge-course-authoring/tests/skill-evals.md): tanda IKF-457 (R1–R2, RN1–RN4) + ejecución registrada en [evaluacion-agente-fresco.md](evaluacion-agente-fresco.md) |

**Sin cambio, con motivo (AC1: solo donde hay brecha demostrada):**
`pedagogy.md`, `showcase.md`, `visual.md`, `environment.md`, `replay.md`
no fueron objeto del benchmark; `maintenance.md` (Evolución) y
`distribution.md` salieron PASS/NOT_RUN honesto en IKF-447 (D8/D9) sin
hallazgo que les exija texto nuevo, y `SKILL.md` conserva su contrato de
entrada breve: las etiquetas D1–D12 viven en la lente Ensayo donde nacieron
como dimensiones, no como un segundo registro en la entrada.

## Veredicto por AC

| Criterio | Veredicto | Base |
|---|---|---|
| AC1 — lentes actualizadas solo con brecha demostrada | PASS | Tabla hallazgo→cambio arriba; cada edición cita H-447-xx o contrato 448–451; lentes sin brecha intactas |
| AC2 — elección MCP/CLI/SDK/Code Mode por coste y autoridad, recuperación compacta, D1–D12 conservadas | PASS | discovery.md «Elección de ruta» con cifras 447 y asimetría 450 sin contradecir el catálogo del producto; validation.md conserva D1–D12 etiquetadas con origen y trae la recuperación tipada compacta |
| AC3 — agente fresco, casos positivos y negativos sin nombres precargados, PASS/FAIL/NOT_RUN | PASS con NOT_RUN declarados | Agente fresco de contexto nuevo: A/R1 PASS, B/R2 PASS, C/RN1 PASS, D/RN4 PASS, E/RN3 PASS; RN2 directo NOT_RUN (no planteado; cubierto indirectamente por A/B) y ejecución propia de dedup/CAS end-to-end NOT_RUN con motivo. Detalle y sondas de producto en `evaluacion-agente-fresco.md` |
| DoD — evidencia atribuida, tiempos y veredictos, tests en verde, contratos documentados si cambian | PASS | Este resumen + `evaluacion-agente-fresco.md`; ningún contrato del producto cambia (solo se documenta en la skill el comportamiento vigente 448–451); tests del repo en verde abajo |

## Presupuesto (coste de la ficha)

- **Objetivo de pruebas focales ≤3 min (180 s): PASS sin desviación
  adversa.** Medido en esta máquina tras los cambios:
  `python3 scripts/validate_skills.py` 0,179 s (27 skills OK);
  `python3 -m unittest tests.test_validate_skills
  skills.ikasforge-course-authoring.tests.test_jerga_check` 0,162 s
  (13 tests OK, incluye los 3 avisos esperados del fixture IKF-404 vía
  `jerga_check.py`, corrida aparte en 0,046 s). Suma focal ≈ **0,39 s**.
- **Evaluaciones de skill (aparte, declaradas):** la tanda de agente
  fresco y las sondas de producto se midieron aparte y no computan en el
  objetivo focal; tardaron más que los tests focales. La compilación del
  binario temporal para las sondas no llevó cronómetro separado: se
  declara, no se estima (mismo criterio que IKF-447/449).

## Comandos ejecutados (reales, con resultado)

```bash
go build -o /tmp/ikf457-bin/ikasforge ./cmd/ikasforge   # árbol producto 3f24ea81, sha256 9b6c0ac9…
ikasforge validate <curso-desechable> --json            # rc0 ok:true (forma anunciada, IKF-449)
ikasforge validate                                      # rc2 con siguiente acción/precondición/permiso agent/read
ikasforge validate <dir> --json                          # con el binario del PATH (0.8.0-dev viejo): rc2 uso antiguo
ikasforge notebook run --cell "x = 41" --cell "assert x == 42" --cell "print(x + 1)" --json  # rc0, celda 2 status:error, 42 ok
ikasforge discover --scope agent -q inspect --json      # rc0 (solo CLI; broker NOT_RUN aquí)
python3 scripts/validate_skills.py                      # OK: 27 skill(s), 0,179 s
python3 -m unittest tests.test_validate_skills skills.ikasforge-course-authoring.tests.test_jerga_check  # 13 tests OK, 0,162 s
python3 skills/ikasforge-course-authoring/scripts/jerga_check.py skills/ikasforge-course-authoring/examples/glosario-fixture-ikf404.json  # rc1, 3 avisos esperados, 0,046 s
```

No ejecutados, declarados: deduplicación y CAS end-to-end por transporte
con servidor/sesión propios (NOT_RUN, evidencia 447/448/450/451 citada),
smoke Podman de Code Mode, GUI Wails/VS Code, suite completa del producto.

## Commits de esta entrega

Rama `ikf-457`, base `22da1a5`, sin push. Mensajes convencionales
≤100 caracteres:

- `c0dd9ba` `docs(ikf457): rutas, errores tipados y D1-D12 en la skill canónica`
  (cambios en la skill)
- `9fd1464` `test(ikf457): evidencia y evaluación con agente fresco`
  (esta evidencia, sin los hashes finales)
- el commit que añade estos hashes (`docs(ikf457): hashes de commits de la entrega en el resumen`).

## Límites honestos

- «Agente fresco» = subagente de contexto nuevo con lista blanca de
  ficheros de la skill, mismo harness y modelo que el autor; no es un
  tercero humano virgen ni prueba instalación en otro harness. Las sondas
  de producto son del autor con binario temporal; su frescura es de
  proceso y perfil desechable, como en IKF-447/449/450.
- Las cifras de ruta son las medianas de IKF-447 (una máquina, revisión
  `0237c8e1`, 3 reps): la skill las presenta como referencia de orden a
  re-medir en sesión, no como rendimiento certificado ni como contrato.
- La skill describe los nombres tipados observados en IKF-448/451
  (`expect_sha_required`, `stale_revision`, `ErrReviewCancelled`, …);
  si una versión futura los renombra, manda su sesión y esta referencia
  deberá revisarse —queda dicho en la propia tabla—.
- Ningún cambio de esta tarea modifica el producto, publica, aprueba ni
  aplica propuestas; publicar la skill sigue siendo decisión del
  propietario fuera de esta ficha.
