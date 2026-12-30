---
name: retrospective-cycle-audit
description: "Investiga un ciclo de desarrollo ya escrito antes de continuar: reconstruye qué se hizo, delimita el radio de impacto, formula hipótesis y las refuta primero, hunt de falsos éxitos y de tests que no pueden fallar, y corrige sólo lo confirmado con test rojo → fix mínimo → verde → commit atómico. Úsala al retomar trabajo de otro agente o tras una pausa, antes de escribir una línea, cuando un gate está verde y nadie sabe si algo se rompió de verdad."
metadata:
  version: "1.0.0"
---

# Auditoría retrospectiva de un ciclo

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

## Flujo por defecto

```text
1. reconstruct   qué se hizo, con qué autoridad, y qué dice el roadmap
2. blast radius  módulos, contratos, estados, dependencias afectadas
3. hunt-signals  duplicidad, fallbacks silenciosos, typos, ramas sin cubrir
4. refute        hipótesis concretas, empezando por la más probable de ser falsa
5. false-success operaciones que devuelven OK sin cumplir su objetivo
6. corrige       sólo lo confirmado: test rojo → fix mínimo → verde → commit atómico
7. closeout      causa raíz, trazabilidad, apartado `siguiente`
```

Los pasos 1-5 no tocan código. El 6 sí, y sólo para lo confirmado.

## Cuándo NO usar esta skill

- El cambio es tuyo y aún no está commiteado: revísalo como revisión, no como retrospectiva.
- Hay un incidente en curso: arrests primero, audita después.
- El trabajo está sin autoridad de estado (sin ciclo, sin pre-flight, sin roadmap): establecer la autoridad es el primer paso, no un audit más.

## Referencias

- [`00-decision-tree.md`](references/00-decision-tree.md) — qué modo elegir
- [`01-reconstructing-the-cycle.md`](references/01-reconstructing-the-cycle.md) — reconstruir sin inventar
- [`02-falsification.md`](references/02-falsification.md) — refutar antes de creer
- [`03-false-successes.md`](references/03-false-successes.md) — falsos éxitos y tests ciegos
- [`04-signal-catalog.md`](references/04-signal-catalog.md) — dónde mirar primero
- [`05-commit-and-closeout.md`](references/05-commit-and-closeout.md) — atomicidad y recibo
- [`worked-example.md`](worked-example.md) — un ciclo real, hallazgo a hallazgo


## Procedencia inter-agente y Ghost Context

Al retomar trabajo ajeno, contrastar IDs de Backlog, mensajes originales, revisión del código y gates antes de aceptar el handoff. «El propietario aprobó» en un informe de agente no acredita autoría. Evidencia ejecutable determina comportamiento actual; decisión humana contrastada determina objetivo.

Si `backlog-agile-workflow` está disponible, enlazar IDs de tarea/decisión y su origen. Si no, conservar la incertidumbre sin crear otra autoridad.

## Cierres contradichos
Si una tarea Done no resulta consumible, reconstruir AC originales, destino, PR y evidencia primaria; distinguir el veredicto de sesión del de entrega. Buscar bypass de fixtures, pruebas que omiten cliente exigido, falta de integración y cambios de alcance. Refutar antes de reabrir; preservar commits y notas, comprobar dependientes y entregar un caso de regresión focalizado. Una tarea abierta con código existente se inspecciona antes de redelegar.


## Flujo y bloqueos recurrentes (opcional)

Al cerrar un objetivo amplio o cuando se solicita retrospectiva de flujo,
usar scripts/flow_cycle.py por stdin con flow-cycle-observations v1:
cycleRef y episodes (id, rootKey, category, taskIds, status resolved/open,
resolutionMs observado o null, evidenceRefs). La fuente son eventos,
operaciones y checkpoints existentes, no otro registro. El resumen agrupa
raíces recurrentes y métricas de episodios; no deduce causas ni suma tiempos
como makespan cuando se solapan. Investigar solo una hipótesis material por
grupo, refutar primero y proponer mejoras a la tarea/decisión correspondiente.
No crear tickets por cada espera ni bloquear el cierre por esta revisión.
Sin episodios observados: NOT_OBSERVED. Usar métricas en evaluate_runs.py
de delegated-task-loop si está disponible, conservando evidencia y controles.

## Economía de validación opt-in

Si delivery-first-testing está instalada, analizar oportunidades comunicadas por su governor solo tras entrega o cuando el usuario elija la campaña. Comparar alcance, herramienta, caché y presión de recursos de runs; distinguir deuda del harness de saturación, no relanzar batería para medir sin presupuesto. Proponer retirada/composición de pruebas con garantía equivalente, ahorro y escapes observables. No crear automáticamente tarea, gate, regresión permanente ni dependencia de release; respetar selección de usuario y Backlog.md como autoridad.

Para economía de gates, si está instalada delivery-first-testing, usar gate_optimizer.py sobre las observaciones ya disponibles (no relanzar suites). Corroborar oportunidades, elegir solo la campaña solicitada y devolver propuesta deduplicable no bloqueante al flujo de Backlog.md.

Si el usuario elige comparar economía antes/después, usar pilot_summary.py de delivery-first-testing sobre recibos disponibles; diferenciar resultados de entrega, presupuesto, presión y escapes desconocidos. No convertir la campaña en gate.
