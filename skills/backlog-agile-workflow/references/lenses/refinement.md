# Refinement — de necesidad a valor observable

1. Elegir una capacidad usable y un slice vertical **suficientemente pequeño para demostrar valor y cerrar con frecuencia**; no crear tareas por capas, comités, informes ni gates. Si la tarea lleva demasiado sin un incremento real, recortar por funcionalidad verificable antes de añadir más subtareas.
2. Escribir AC que demuestren comportamiento; contemplar fallos, compatibilidad y seguridad según impacto.
3. Usar la Definition of Done nativa del proyecto **sin ampliarla con trámites** o documentación de seguimiento. Actualizar documentación de API cuando cambie su contrato.
4. Registrar decisiones duraderas en objetos nativos de Backlog.md; no exigir ROADMAP, CHANGELOG o ADR paralelos. `--plan` es opcional y justo a tiempo.
5. Dependencias solo si el entregable de otra tarea se necesita para implementar/verificar la actual; no encadenar por orden, review o gate.
6. Investigar incertidumbres técnicas solo lo suficiente para avanzar o crear un spike con resultado verificable. Si se repiten dos intentos sin nueva evidencia, activar [flow-recovery](flow-recovery.md): resolver, cambiar el corte, repriorizar o escalar en vez de extender indefinidamente el plan.

Para programación resuelve las decisiones materiales durante el refinamiento aunque el campo plan sea opcional. Aporta anclas verificadas o creaciones explícitas, contrato tipado, propietario de la regla, ejemplo y prueba que descarte una implementación falsa. En UI adjunta estados y recursos versionados. Distingue restricciones de recomendaciones y explica cuándo revisarlas.

Al actualizar conserva el ID y los criterios ya demostrados. Contrasta notas recientes y prueba original. Adjunta únicamente decisiones pendientes, ejemplo de borde y evidencia a obtener. Si dos extracciones comparten fachada, acuerda el propietario por símbolo. No conviertas un conflicto de edición en dependencia de producto.

**Salida:** resultado, AC concisos, primer incremento y dependencias auténticas.
