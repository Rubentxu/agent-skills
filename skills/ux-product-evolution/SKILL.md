---
name: ux-product-evolution
description: "Investiga cómo evolucionar una interfaz existente, compara referentes y valida un rediseño con un prototipo interactivo antes de implementarlo. Úsala para replantear flujos de producto, paridad visual y de interacción, espacios de trabajo y equivalencia GUI y Agent First. Para una prueba de uso sin rediseño, prefiere ux-research. Para ejecutar un cambio ya decidido, usa el flujo de implementación."
---

# Evolución de una interfaz existente

Empieza por una decisión que el usuario pueda tomar al terminar. Por ejemplo, ¿puede una persona previsualizar y exportar el mismo nivel sin perder su selección? Respeta el idioma, la plataforma, el alcance y las reglas del proyecto. Si piden solo investigar, entrega el diagnóstico y el plan de contraste. Si piden prototipar, entrega algo operable. Publicar, modificar el producto o escribir en el tablero requiere que esté dentro del encargo.

## Descubre

1. Define quién hace qué, en qué documento y qué resultado independiente demuestra éxito. Identifica los flujos que deben quedar intactos. Registra versión, entorno y limitaciones.
2. Aprovecha evidencias previas si coinciden versión y recorrido. Para primer uso, aplica ux-research si está disponible o prueba primero por señales visibles en una copia segura. Registra el primer desvío antes de abrir código o soluciones. Distingue intentos asistidos, sesiones humanas y pruebas del agente.
3. Sigue una acción desde el control hasta el resultado persistido o reproducido. Comprueba contratos, consumidores y pruebas del código actual. Distingue funcionalidad existente, inaccesible, rota, propuesta y desconocida. Si falta acceso, acota las conclusiones y avanza con lo disponible.
4. Si hay una referencia explícita o dudas sobre los patrones, aplica la [comparación visual y de interacción](references/contraste.md). Una captura permite estudiar composición. Para afirmar comportamiento necesitas interacción observada o una fuente que lo documente.

## Simplifica y prueba

5. Contrasta conservar, ajustar y rediseñar con la misma tarea. Elige el cambio menor que solvente la fricción. Explicita qué observación haría cambiar la decisión. Si el problema es de motor, separa su corrección de la presentación.
6. Si procede, construye un prototipo aislado con datos representativos, recorrido completo, recuperación y controles reales para la decisión. Etiqueta los límites de la simulación. Entrega cómo abrirlo y qué probar. Respeta las restricciones tecnológicas de cada proyecto.
7. Repite el recorrido y un flujo vecino protegido. Compara resultados y fricciones. Corrige el fallo de mayor impacto y repite cuando esté autorizado. Detente al satisfacer la aceptación, agotar el presupuesto acordado o encontrar un bloqueo real. Conserva el intento fallido y la incertidumbre residual.

## Decide y entrega

Comunica primero la decisión, su evidencia y el mayor riesgo. Distingue lo comprobado en el producto de lo ensayado en el prototipo. Para paridad agéntica, implementación o tareas usa la [guía de entrega](references/entrega.md). Omite pasos ajenos al encargo. Sin acceso a una superficie, deja su verificación pendiente.

Casos para adaptar después del primer intento · [Bevy 2D Editor](examples/bevy.md) · [NextDraw](examples/nextdraw.md). Para evaluar la propia skill usa los [casos de activación](tests/skill-evals.md).
