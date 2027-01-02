# ¿Qué modo y qué autoridad aplican?

Investigar el trabajo anterior **no es hacer una review del diff**. Una review busca errores en lo que se ve; una retrospectiva busca lo que el diff **no muestra**: invariantes que nadie comprobó, reglas declaradas que nada ejecuta, y tests verdes que no pueden fallar.

> Esta skill es un router. Carga sólo la referencia del modo actual.

Ante una entrega cuestionada enlaza con `evolution-review`. Localiza el primer fallo en producto, especificación, prueba o supervisión, reproduce el escape y contrasta el aprendizaje con una mejora válida. Registra coste y reincidencia en la tarea de origen.

## Modos

| Modo | Cuándo | Referencias |
|---|---|---|
| `reconstruct` | Hay que saber qué se hizo realmente y con qué autoridad | `01-reconstructing-the-cycle.md` |
| `hunt-signals` | Ya sabes el alcance y buscas dónde puede estar roto | `04-signal-catalog.md` |
| `refute` | Tienes una hipótesis de defecto y quieres comprobar si es real | `02-falsification.md` |
| `false-success` | Todo está verde y la pregunta es si el verde significa algo | `03-false-successes.md` |
| `closeout` | Has corregido y hay que dejar trazabilidad y siguiente paso | `05-commit-and-closeout.md` |

## No negociables

1. **Nunca arregles antes de refutar.** Una hipótesis sin refutación intentada no es un hallazgo, es una corazonada. Escribe primero la operación que la tumbaría si fuera falsa.
2. **No atribuyas poder discriminante sin evidencia.** Ante un falso verde sospechado, buscar el control negativo mínimo; adoptar evidencias válidas existentes, no forzar rojo/mutación de toda prueba en cada entrega. Di explícitamente "no pude refutar" cuando sea el caso.
3. **Un test verde en un default que permite todo no prueba nada.** Si la política, el flag o el permiso por defecto concede lo que quieres negar, toda prueba pasa exista o no la puerta. Instala un caso de control que niegue.
4. **Afirmación positiva sobre ausencia de error.** `code != Upstream` dentro de `if let Error` también pasa con un éxito. Prefiere `match` exhaustivo, o un marcador positivo que sólo el camino real produce.
5. **El control y el caso de denegación van juntos, mismo fixture.** Si el caso negativo puede explicarse por un vault cerrado, una sesión ajena o un argumento malformado, no midió la puerta que creías.
6. **Mide antes de atribuir.** Antes de decir que tu cambio rompió una puerta de rendimiento, mide la baseline en el commit anterior y compárala en la misma máquina, en el mismo momento. El historial de este repo ya tiene dos mediciones que no reproducen.
7. **Un comentario puede ser la única garantía de un invariante.** Si el código afirma en prosa que una comprobación ocurre "más abajo", verifícala. UnaGate inexistente descrita con seguridad es el hallazgo más caro que existe, porque un reviewer no tiene nada que revisar.
8. **El mínimo cambio seguro, no el mínimo cambio.** Un arreglo que arregla la mitad es un arreglo que se_docs_como completo.
9. **Nada de push, merge, tag ni publish sin autorización explícita en ese turno.** Autorizar un push anterior no autoriza el siguiente.
10. **Registra la desviación de protocolo, no la omitas.** Si una herramienta te obliga a saltarte un paso, el recibo dice por qué, con la evidencia de la herramienta.
