# Bevy 2D Editor · del cambio en la escena al juego nativo

Petición reutilizable

> Investiga cómo reducir la incertidumbre entre Play, Build Game y Export Game en Bevy 2D Editor. Compara el flujo con Godot y otro editor pertinente. Prototipa un recorrido con LUMI. Protege la edición y contrasta GUI y accesos agénticos. Entrega las brechas antes de proponer implementación.

## Ensayo propuesto, pendiente de ejecutar

1. Confirma la versión y los niveles realmente disponibles. Abre una copia. Selecciona una plataforma, cambia una propiedad reversible y comprueba su valor tras volver a seleccionar. Si falla, conserva el error del puente y la revisión del documento. Nunca continúes como si el clic hubiera mutado la escena.
2. Traza qué consume cada acción en el código. Distingue la revisión en memoria, la guardada y la incluida en el artefacto. Comprueba qué significa construir y qué incluye exportar antes de elegir etiquetas.
3. Ensaya una indicación discreta de revisión junto al botón de ejecución. Si el binario quedó antiguo tras editar, muestra el desfase y permite reconstruir o cancelar. Compara con mantener los mandos actuales. Descarta el indicador si ya existe una señal inequívoca.
4. Prueba Play, parada y vuelta a la selección. Genera el artefacto en un destino aislado cuando esté autorizado. Arranca desde una carpeta limpia sin depender del proyecto. Contrasta el mismo nivel, entradas por tick, semilla, paso fijo, colisiones y transiciones. Fija tolerancias justificadas antes de medir. Una diferencia de runtime exige diagnóstico propio.
5. Con un nivel basta para decidir sobre el prototipo. Para afirmar cobertura de LUMI registra por separado inicio, juego, meta y transición o final de cada uno de los ocho niveles solicitados. Marca ausentes y bloqueados.

Mantén el dominio en Rust y Bevy. Busca primero sistemas ECS, plugins, Logic Bricks y contratos existentes. Comprueba si la discrepancia nace en configuración, serialización, programación de sistemas o recursos. Evita otro motor de simulación y otro SDK TypeScript. Repite la intención con el SDK Rust y cada superficie requerida, indicando dónde solo se pudo inspeccionar código.
