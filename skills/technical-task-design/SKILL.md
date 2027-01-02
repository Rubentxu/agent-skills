---
name: technical-task-design
description: "Convierte ideas, auditorías, diseños, prototipos y requisitos en tareas de programación concretas para agentes con contexto o capacidad limitados. Usar al diseñar, dividir, revisar o preparar tareas para cualquier tablero o ZIP, antes de delegar. Resuelve arquitectura, tipos, interacciones y pruebas en proporción al riesgo."
---

# Diseño técnico de tareas

Asume la responsabilidad del diseño antes de entregar trabajo. Una tarea debe poder ejecutarse en una sesión nueva sin reconstruir la conversación. Redacta en el idioma del usuario. Trabaja sobre el gestor y repositorio autorizados o entrega una propuesta portable. Ningún gestor, herramienta o fichero adicional es obligatorio.

Si ya existe una tarea, compara primero el original con el código, pruebas y evidencia reciente. Entrega solo el cambio que resuelve una decisión o mejora una comprobación. Para refinamiento, reparto de un mismo módulo o comparación A/B/C sigue [refinar tareas existentes](references/refine-existing.md).

## Preparar el incremento

1. Recupera intención, restricciones y decisiones posteriores. Inspecciona instrucciones, tareas existentes y cambios actuales. Busca equivalencia por comportamiento, consumidor y destino. Conserva IDs y trabajo vigente al proponer ampliar, reabrir o sustituir. No conviertas una hipótesis en un defecto confirmado.
2. Sigue un caso de uso desde la entrada pública hasta el efecto y su lectura posterior. Cita revisión, ruta y símbolo existentes, implementación análoga y prueba cercana. Distingue lo comprobado de lo que se propone crear. Si tienes acceso, resuelve tú las dudas. Cuando falte acceso identifica el hecho pendiente y su efecto.
3. Ajusta la precisión al ejecutor. En un arreglo local basta causa, ancla, cambio concreto y regresión. Para un agente limitado proporciona una ruta recomendada, ejemplo de entrada y salida, pasos ordenados con resultados intermedios, archivos que preservar y diagnóstico si falla. Ante riesgo transversal o intentos fallidos incluye el contrato preciso, caso adverso y recuperación. Si desconoces al ejecutor, usa guía concreta para los riesgos materiales.
4. Divide por resultados demostrables. Conserva juntos los cambios que deben funcionar simultáneamente. Separa por dependencias de datos, decisiones o recursos compartidos. Indica qué entrega desbloquea qué tarea, qué se puede hacer en paralelo y quién verifica el recorrido integrado. Centraliza decisiones comunes una vez y enlaza su versión y sección exacta.
5. Resuelve las decisiones difíciles mediante [diseño de código](references/code.md). Para UI, movimiento o paridad aplica también [referencias visuales](references/visual.md). Entrega el material que falte cuando esté dentro del encargo. Para una decisión propia indica por qué la recomiendas, qué alternativa descartaste y qué evidencia justificaría revisarla.

Cuando varias tareas tocan la misma API, asigna un solo propietario por símbolo que cambia de módulo. Indica quién conserva la fachada pública, orden de integración y prueba del consumidor combinado. Distingue dependencia funcional de colisión de escritura.

## Redactar y refutar

Usa el formato del destino. Incluye resultado, exclusiones, anclajes, decisiones, secuencia, ejemplos, comprobaciones y dependencias pertinentes. Distingue restricciones vinculantes con su fuente, recomendaciones modificables con evidencia y detalles locales libres. Un patrón propuesto por ti no adquiere autoridad del usuario.

Por criterio describe situación, acción, observable exacto, contraejemplo, prueba, superficie y evidencia que deberá aportar el ejecutor. Mantén separadas las pruebas previstas y los resultados obtenidos. Incluye la regresión de lo que debe seguir funcionando. Conserva la DoD aplicable.

Lee la tarea como si solo dispusieras de ella y sus enlaces. Intenta construir una solución equivocada que pasaría los criterios. Cierra el hueco. Prueba también una mejora legítima para detectar sobreespecificación. Comprueba que las referencias se pueden abrir desde el destino del worker. Si una duda cambia contrato, seguridad, coste irreversible o producto, resuélvela o marca únicamente el tramo afectado como borrador con pregunta y método. Entrega los demás tramos.

## Transferir

Usa [proyección por capacidades](references/boards.md). El [ejemplo técnico](examples/plan.json) muestra el formato opcional para lotes. Desde esta carpeta ejecuta `python3 scripts/brief.py examples/plan.json markdown` o sustituye markdown por hodei-preview. El helper solo comprueba estructura y prepara texto. Nunca exige JSON para una tarea normal. Una vez importada, la tarea del proveedor es la autoridad. Al recibir evidencia contradictoria revisa la decisión, sus consumidores y solo las pruebas afectadas.
