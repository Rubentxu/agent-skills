---
name: pure-functional-design
description: "Diseña o refactoriza Rust y Kotlin con tipos de dominio, ADTs, invariantes, núcleo funcional, efectos aislados y pruebas de propiedades. Valora conservar la solución actual."
---

# Pure Functional Design

Fija comportamiento observable y compara con KEEP_AS_IS. Extrae solo si reduce riesgo o coste. Nombra invariantes mediante tipos del dominio. Aísla efectos en el borde y preserva errores, orden, cancelación, identidades y coste.

Caracteriza al consumidor antes de editar. Sin reescrituras, librerías ni abstracciones por defecto. Respeta CogniCode-only cuando aplique. Compara coste y extracción local. Sin cambios de contrato no autorizados. Contrasta equivalencia, rendimiento y límites reales.

Consulta solo lo que falte.

- [¿Qué estados deben ser imposibles?](references/lenses/adt-invariants.md)
- [¿Dónde separar efectos y decisiones?](references/lenses/effects-and-core.md)
- [¿Por dónde empezar en código existente?](references/recipes/legacy-seam.md)
- [¿Qué alternativa justifica el cambio?](references/when-decision.md)
- [¿Qué restricciones preservar al refactorizar?](references/when-politicas.md)
- [¿Qué receta de lenguaje o dominio corresponde?](references/when-lentes.md)
- [¿Cómo colaborar y medir sin imponer herramientas?](references/when-integracion.md)
