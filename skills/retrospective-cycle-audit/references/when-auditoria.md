# ¿Cómo recorrer el ciclo y cuándo omitirlo?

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

- [`00-decision-tree.md`](00-decision-tree.md) — qué modo elegir
- [`01-reconstructing-the-cycle.md`](01-reconstructing-the-cycle.md) — reconstruir sin inventar
- [`02-falsification.md`](02-falsification.md) — refutar antes de creer
- [`03-false-successes.md`](03-false-successes.md) — falsos éxitos y tests ciegos
- [`04-signal-catalog.md`](04-signal-catalog.md) — dónde mirar primero
- [`05-commit-and-closeout.md`](05-commit-and-closeout.md) — atomicidad y recibo
- [`worked-example.md`](../worked-example.md) — un ciclo real, hallazgo a hallazgo


## Procedencia inter-agente y Ghost Context

Al retomar trabajo ajeno, contrastar IDs de Backlog, mensajes originales, revisión del código y gates antes de aceptar el handoff. «El propietario aprobó» en un informe de agente no acredita autoría. Evidencia ejecutable determina comportamiento actual; decisión humana contrastada determina objetivo.

Si `backlog-agile-workflow` está disponible, enlazar IDs de tarea/decisión y su origen. Si no, conservar la incertidumbre sin crear otra autoridad.
