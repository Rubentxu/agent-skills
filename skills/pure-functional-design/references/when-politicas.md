# ¿Qué restricciones preservar al refactorizar?

## Políticas irrenunciables

- Preservar contratos públicos, compatibilidad, semántica de errores, persistencia, concurrencia, cancelación y orden de efectos. Si cambia alguno, exigir aprobación como **cambio funcional**, no etiquetarlo refactor.
- No introducir mutabilidad compartida donde antes no existía. **Mutabilidad local encapsulada** es admisible si conserva equivalencia observacional y reduce coste; en Rust usar un `Vec` construido localmente puede ser mejor que clonar estructuras en cada `fold`.
- `val List<T>` en Kotlin no prueba inmutabilidad profunda. `suspend` y `Flow` tampoco implican pureza; `Future`, `async` o `Arc` de Rust tampoco.
- Las invariantes reales deben estar respaldadas por términos/casos de uso, no por preferencias estéticas del agente. Evitar estados ilegales en la API pública cuando su coste sea razonable.
- Sin refactor horizontal de todos los módulos, sin cambio de librería por defecto, sin reorganizar carpetas solo por apariencia, sin crear un segundo harness CI.
- Si un módulo utiliza CogniCode con restricciones de lectura, usar exclusivamente sus capacidades permitidas y sus precondiciones; no afirmar que existe un grafo si no se ha obtenido.
- En `unknown` o `stale`: inspeccionar, marcar `BLOCKED` o limitar recomendaciones; jamás aprobar implementación imaginaria.

## Autodescubrimiento y activación por conversación

- `SKILL.md` describe **cuándo usar la skill**; la activación real depende de que el agente anfitrión la anuncie o permita encontrarla. Ninguna referencia a otra skill equivale a instalación.
- Descubrimiento progresivo: **(1)** detectar intención y problema, **(2)** seleccionar lentes `ready` por evidencia, **(3)** en `plan`, consultar solo la receta aplicable, **(4)** en `verify`, descubrir y delegar únicamente a skills incluidas en `available_skills` observadas.
- Recalcular decisiones después de cada nueva evidencia y cada cambio de objetivo; no retener lentes activadas como obligación de otros turnos. No guardar estado nuevo dentro del repositorio ni crear un daemon.
- La ayuda delegada mantiene fronteras: `cognicode-diagrams` observa código con sus precondiciones, `delivery-first-testing` selecciona y verifica garantías. Sin skill disponible: ofrecer inspección/proceso manual sin simular ejecución.
