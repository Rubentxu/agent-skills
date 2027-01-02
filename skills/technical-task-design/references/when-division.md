# ¿Cómo dividir sin colisiones?

Asume la responsabilidad del diseño antes de entregar trabajo. Una tarea debe poder ejecutarse en una sesión nueva sin reconstruir la conversación. Redacta en el idioma del usuario. Trabaja sobre el gestor y repositorio autorizados o entrega una propuesta portable. Ningún gestor, herramienta o fichero adicional es obligatorio.

Si ya existe una tarea, compara primero el original con el código, pruebas y evidencia reciente. Entrega solo el cambio que resuelve una decisión o mejora una comprobación. Para refinamiento, reparto de un mismo módulo o comparación A/B/C sigue [refinar tareas existentes](refine-existing.md).

## Preparar el incremento

1. Recupera intención, restricciones y decisiones posteriores. Inspecciona instrucciones, tareas existentes y cambios actuales. Busca equivalencia por comportamiento, consumidor y destino. Conserva IDs y trabajo vigente al proponer ampliar, reabrir o sustituir. No conviertas una hipótesis en un defecto confirmado.
2. Sigue un caso de uso desde la entrada pública hasta el efecto y su lectura posterior. Cita revisión, ruta y símbolo existentes, implementación análoga y prueba cercana. Distingue lo comprobado de lo que se propone crear. Si tienes acceso, resuelve tú las dudas. Cuando falte acceso identifica el hecho pendiente y su efecto.
3. Ajusta la precisión al ejecutor. En un arreglo local basta causa, ancla, cambio concreto y regresión. Para un agente limitado proporciona una ruta recomendada, ejemplo de entrada y salida, pasos ordenados con resultados intermedios, archivos que preservar y diagnóstico si falla. Ante riesgo transversal o intentos fallidos incluye el contrato preciso, caso adverso y recuperación. Si desconoces al ejecutor, usa guía concreta para los riesgos materiales.
4. Divide por resultados demostrables. Conserva juntos los cambios que deben funcionar simultáneamente. Separa por dependencias de datos, decisiones o recursos compartidos. Indica qué entrega desbloquea qué tarea, qué se puede hacer en paralelo y quién verifica el recorrido integrado. Centraliza decisiones comunes una vez y enlaza su versión y sección exacta.
5. Resuelve las decisiones difíciles mediante [diseño de código](code.md). Para UI, movimiento o paridad aplica también [referencias visuales](visual.md). Entrega el material que falte cuando esté dentro del encargo. Para una decisión propia indica por qué la recomiendas, qué alternativa descartaste y qué evidencia justificaría revisarla.

Cuando varias tareas tocan la misma API, asigna un solo propietario por símbolo que cambia de módulo. Indica quién conserva la fachada pública, orden de integración y prueba del consumidor combinado. Distingue dependencia funcional de colisión de escritura.
