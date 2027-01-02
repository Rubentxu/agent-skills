# ¿Qué receta de lenguaje o dominio corresponde?

## Navegación rápida

| Situación observada | Lente metodológica | Resultado buscado |
|---|---|---|
| Diagnóstico sin causa confirmada | [problem-diagnosis](lenses/problem-diagnosis.md) | hipótesis, evidencia, alternativas y abstención |
| Aplicación legacy sin seam seguro | [legacy-refactoring](lenses/legacy-refactoring.md) | estrategia incremental reversible |
| Transformación con coste dudoso | [architectural-economics](lenses/architectural-economics.md) | comparar KEEP_AS_IS, riesgo y coste |
| Términos y responsabilidades ambiguas | [domain-discovery](lenses/domain-discovery.md) | mapa de lenguaje, invariantes y preguntas abiertas |
| Muchos `null`, booleanos y estados imposibles | [adt-invariants](lenses/adt-invariants.md) | tipos válidos y transiciones explícitas |
| Servicio con IO mezclado con reglas | [effects-and-core](lenses/effects-and-core.md) | núcleo puro + intérprete de efectos |
| Código horizontal/acoplado | [vertical-slices](lenses/vertical-slices.md) | un caso de uso end-to-end aislado |
| Clase/archivo gigante o lógica duplicada | [responsibility-refactor](lenses/responsibility-refactor.md) | dueño único de cada regla y seams correctos |
| Bucle/recursión/transformación compleja | [functional-algorithms](lenses/functional-algorithms.md) | algoritmo nativo eficiente + justificación |
| Garantías algebraicas y refactors arriesgados | [algebraic-laws](lenses/algebraic-laws.md) | leyes + contraejemplos discriminantes |
| Actualizaciones inmutables anidadas | [optics-persistent-data](lenses/optics-persistent-data.md) | decidir copy, optics, persistencia o mutación local |

**Lentes de lenguaje:** [Rust](languages/rust.md) · [Kotlin](languages/kotlin.md). Consultar [primitivas](primitives.md), [bibliografía](sources.md) y [extensión de lentes](extend-lenses.md) únicamente cuando proceda.

**Evaluación portable:** los ejemplos y tests de esta skill son sintéticos y prueban solo sus decisiones; no deben contener diagnósticos de repositorios consumidores ni presentarse como refactors reales. Ver [evaluaciones portables](portable-evaluations.md).

**Handoff testing:** la skill produce garantías + particiones + leyes; `delivery-first-testing` decide dónde ejecutarlas y qué evidencia conservar. Ejemplo de sesión en `examples/*.json`; pruebas propias del selector en `tests/`.

**Catálogo de recetas:** [extract-pure-decision](recipes/extract-pure-decision.md) · [legacy-seam](recipes/legacy-seam.md) · [mikado-refactor](recipes/mikado-refactor.md) · [parallel-change](recipes/parallel-change.md) · [branch-by-abstraction](recipes/branch-by-abstraction.md) · [domain-state-refactor](recipes/domain-state-refactor.md) · [algorithm-substitution](recipes/algorithm-substitution.md) · [simplify-nested-updates](recipes/simplify-nested-updates.md). Consultar solo la necesaria.
