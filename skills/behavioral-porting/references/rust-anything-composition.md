# Composición con rust-anything fijada

rust-anything se usa como **guía técnica dentro del worker nativo**. La tarea Backlog conserva trabajo y aceptación; `delegated-task-loop` conserva la coordinación y sus reservas. La herramienta no sustituye ninguna de las dos autoridades.

## Fijación y límites

- Fuente fijada por el producto en `compat/locks/rust-anything.lock` (upstream `erkamyaman/rust-anything`, commit `c77173a8d7ab8f6f4a7d6ea6ce8ea1abfae3ede9`, versión observada 5.2.0). Su checkout vive en el laboratorio del workspace, no se instala globalmente ni se añade como dependencia del producto.
- **No lanzar `go --agent`**: entrega el trabajo a otro proceso; el workflow usa instrumentos explícitos y delegación nativa autorizada.
- **No crear otro sistema de claims en `MAP.md`**: `TASK.md`, `MAP.md`, `DECISIONS.md`, `RULES.md` y `GLOSSARY.md` son derivados técnicos enlazados al caso, tarea o decisión canónicos del Backlog. El claim de coordinación sigue en Backlog.
- `gate`, `map`, `reports` y `obligations` son **evidencia de alcance declarado**, no una matriz de progreso paralela ni un `Done` independiente de los AC. Una familia `enumerated` o `none-found` no prueba completitud; lo no enumerado requiere revisión y atestación humana.
- No imponer pausas de aprobación por cada unidad cuando el handoff ya autorizó el alcance; no reducir garantías para producir un gate verde ni ejecutar toda la suite upstream por rutina.

## Recorridos usados

1. **Unidad o función**: `analyze` para planificar, `record` para fijar comportamiento del original y `diff` para comparar el port; un mismatch es una diferencia de comportamiento y no se corrige la grabación.
2. **Aplicación o corte real**: `app record <repo> -- <original>` graba casos externos (stdin/argv, stdout, stderr, código y ficheros); `app replay <repo> --build "<candidato o mutante>"` ejecuta esos casos contra otro build. Sin `--build` el replay es original-contra-original y no acredita avance del port.
3. `obligations`/`obligations --check` y `app drift` leen alcance declarado; no sustituyen los AC ni el comparador del producto.

## Fallo inducido observado

El piloto fijado del producto (`compat/pilot/pilot-receipt.json`) conserva el `app record` real con el runtime Bun del snapshot. El replay mutante ejecutado en el [tutorial](tutorial.md) usa `compat/pilot/mutants/mutant_id.sh` para alterar un campo significativo de `task-create` (`TASK-1` → `TASK-9`) y produce `FAIL` localizado en `stdout` línea 3, columna 11. El recibo está en [evidence/tutorial-receipt.json](evidence/tutorial-receipt.json).

Distinguir en el recibo la procedencia `SOURCE_INSPECTED` (recibo y corpus del piloto leídos) de la ejecución `EXECUTED` (replay mutante relanzado). Un replay contra el binario Rust bootstrap sin el comando portado es un `FAIL` esperado y no se presenta como paridad.
