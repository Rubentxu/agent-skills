# Dirección visual con IkasForge Director

Empieza por la pregunta del alumno. Completa la ficha existente con una frase «Al observar ___, el alumno distinguirá ___ porque cambia ___ mientras sigue visible ___». Si basta una imagen fija o un texto, termina ahí. No crees otro manifiesto.

## Qué puedes hacer ahora

Aplica el [descubrimiento](discovery.md) existente. Elige la superficie de Director disponible y autorizada. Studio y CLI son vías alternativas. No exijas ambas ni supongas que ofrecen lo mismo. Los nombres de CLI de esta guía son pistas que debes contrastar con la ayuda local. No los ejecutes en cadena.

- **Solo guion o storyboard.** Describe el plano, la frase, el cambio y su comprobación prevista. No necesitas instalar nada, consultar el equipo ni producir un vídeo. Detente si ese era el encargo.
- **Proyecto accesible.** En Studio observa el medio y la línea de tiempo disponibles. En CLI, si se anuncian, usa `director inspect` para comprobar las fuentes y `director plan` para consultar la planificación. Si no puedes comprobar una huella, no certifiques la toma. Un plan no demuestra reproducción.
- **Acción concreta.** Para capturar, sintetizar o exportar, comprueba solo la capacidad relevante. Si está anunciado, `director doctor` permite consultar la operación. La presencia de un botón o comando no acredita recursos, permisos ni ejecución. Un fallo de captura no invalida una toma previa verificada. Si falta síntesis, conserva la narración autorizada que ya exista o prepara el guion sin simular audio.
- **Sin acceso efectivo.** Trabaja con el material facilitado, declara qué queda en diseño y qué comprobación solicitada queda NOT_RUN. No inventes pantallas, archivos, marcas de tiempo ni estados.

## Dirige la atención con el material existente

1. **Conserva una referencia.** Mantén el mismo clip, línea, nombre o valor a ambos lados del corte. Si cambia el encuadre, asegúrate de que el alumno pueda reencontrarlo.
2. **Ensaya el instante difícil.** En la vista previa disponible de Director localiza el estado anterior, la acción, la primera respuesta y el resultado estable. Pueden coincidir. En una terminal registrada, si se ofrece `director terminal-inspect`, contrasta el estado en la marca real. Un cursor en movimiento no acredita el resultado.
3. **Prueba la mínima intervención.** Si basta mantener el plano, conserva la pausa. Si cuesta localizar el dato, prueba foco, flecha, rótulo o cámara según los controles disponibles. Elige uno. Retíralo si tapa el resultado. Si falta ese control, conserva el plano legible y señala en el guion dónde mirar. No inventes una capa.
4. **Sincroniza solo con evidencia.** Vincula el cambio a una frase inequívoca cuando Director lo permita. Si se repite, conserva el montaje y deja el ancla pendiente. Para una traducción comprueba de nuevo la lectura de subtítulos. Evita recortar una pausa pedagógica solo por falta de movimiento.
5. **Separa propuesta de edición.** Si solo se pide revisar, no modifiques el proyecto. Si se autoriza corregir, conserva el original, respeta la revisión de partida y trabaja en un candidato separado. Si no puedes aislarlo, entrega la corrección como propuesta. Compara el mismo intervalo, cambia una sola variable y respeta el presupuesto de intentos.

## Contraste de la escena

Compara la fuente con el resultado a velocidad normal y en el tamaño de destino. Comprueba qué se distingue sin sonido y si los subtítulos ocultan la respuesta. Si solo tienes vista previa, limita el juicio a la vista previa. Atribuye cada hallazgo al material realmente visto.

| Lo que observas | Qué haces con Director |
|---|---|
| El cambio se ve en origen y desaparece en el montaje | Revisa corte, encuadre y capas. Propón corregir solo el tramo y verifica ambos empalmes si se aplica |
| El cambio tampoco aparece en el origen | Deja el gesto pendiente y explica qué estado debe capturarse. No lo reconstruyas como prueba |
| Hay pausa de lectura declarada | Comprueba que el dato sigue legible durante la pausa |
| Candidato exportado y revisión disponible | Consulta `director review` con el proyecto y la salida correspondiente. Distingue controles técnicos y observación visual |
| Ya existe una composición procedural compatible | Solo si se ofrece, `director visual-review` analiza esa composición. Con vídeo y capacidades suficientes puede añadir muestras. Sin vídeo no acredita el MP4. No lo uses sobre una grabación suelta |
| Solo hay un MP4 sin proyecto | Describe lo visible si puedes reproducirlo. Sin fuente no atribuyas el defecto al montaje ni afirmes revisión nativa |

Entrega en la evidencia existente la pregunta, el momento o frase, el cambio esperado, lo observado, el soporte y la acción mínima. Distingue FAIL observado, NOT_RUN por imposibilidad y N/A justificado por alcance. No rellenes juicios humanos, apruebes ni publiques. Aplica la [QA de Director](director.md) cuando corresponda.

## Revisar un candidato exportado

Si se pide conservar sonido, verifica que el plan incorpora la pista, que la salida contiene audio y que se oye en el intervalo esperado. En un ensayo, una toma con tono dio una exportación estricta con `audio: silencio`. Si se esperaba sonido, detén la entrega y revisa el montaje. No sustituyas un foco local por cámara sin verificar qué contexto desaparece. Contrasta también cada rótulo y subtítulo con el dato enseñado en el fotograma decisivo, aunque el informe sea favorable.

Comprueba el informe incluso tras exportar en estricto. Usa nombres de entrega distintos de los medios privados y declara el póster real si el contrato lo exige. Si hay bloqueo, conserva el primer diagnóstico y revisa de nuevo el candidato corregido. Un informe sin bloqueos no constituye aprobación. Distingue la cadencia del contenido explicado de la del vídeo. En NextDraw, del fotograma 1 al 16 a 30 fps transcurren 0,5 s aunque Director exporte la explicación a 25 fps. Una reconstrucción rotulada de esos valores no acredita el gesto en el editor.

## Controles observados con NextDraw

- **Captura.** Diferencia una grabación continua, una secuencia de capturas reales con pausas y una maqueta. Identifica el método en la entrega. Para enseñar un arrastre comprueba inicio, varios estados intermedios y final estable. Tras pulsar, espera la confirmación visible y verifica también los píxeles de la captura. El estado accesible puede actualizarse antes del repintado. No presentes una acción sobre un lienzo como ejecutada si solo cambió el cursor.
- **Foco.** Si la versión admite el lote de edición con `setLayer`, considera una capa `kind: foco` en la región medida de la toma. Que la ayuda breve no liste cada operación del lote no demuestra su ausencia. Verifica el contrato de esa revisión antes de editar. En un candidato aislado comprueba la revisión esperada, el identificador de plano, el rectángulo y los fotogramas de entrada y salida. Revisa antes, durante y después. Si el marco tapa el valor o pierde contexto, descarta el candidato.
- **Audio.** La etiqueta de pista `audio-original` no garantiza que la mezcla incluya sonido. Si se espera conservarlo y `audioRate` es cero, detén la entrega y contrasta plan, informe de exportación y pista decodificada. No afirmes que variar la frecuencia resuelve el problema. Una pieza deliberadamente muda debe declararlo.
- **Revisión procedural.** En `ikf-director-visual-review/1` lee `diagnostics[].severity` y `checks[].status` incluso con salida 0. Un bloqueo impide dar conformidad. Distingue controles estáticos de `contactSheet` y `audioRhythm`. Sin el vídeo asociado conserva NOT_RUN para lo que dependa de él. Si el esquema es desconocido, no infieras éxito. No atribuyas a la herramienta la lectura semántica de un subtítulo.

## Si una capacidad falta

Si el encargo se limita a Director, omite también las recomendaciones externas. Primero ofrece la mejor salida viable con Director. Solo si hay una carencia concreta y mejora materialmente el resultado, puedes mencionar una alternativa externa como opción separada, explicar qué resolvería y conservar la ruta sin ella. Nunca presupongas que está disponible. Antes de usarla verifica presencia, compatibilidad y autorización. No instales ni descargues por iniciativa propia.

[Encargos de ejemplo](../examples/direccion-visual.md)
