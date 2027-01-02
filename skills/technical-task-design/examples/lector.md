# Mostrar el plan técnico de una tarea en modo lectura

Ejemplo de diseño, versión 1. Referencia propuesta [lector.html](lector.html). El prototipo muestra un resumen ficticio y no presupone que Studio necesite otra vista. Antes de asignar, localizar el detalle actual y la representación de plan en el modelo de lectura. Si ya existe, comparar diferencias y limitar el cambio. Falta confirmar estos anclajes y el encaje visual con el sistema de diseño del producto.

## Decisión y límites

Quien revisa una tarea distingue el objetivo, los pasos previstos y las pruebas esperadas sin perder su selección. Conservar controles de edición, permisos y navegación existentes. No incluir el interruptor de simulación ni crear un estado nuevo del tablero. Los estados de la prueba no son veredictos de ejecución.

El adaptador del detalle distingue carga, error y contenido disponible con plan opcional. El componente solo controla la sección activa. Renderizar texto de usuario con el componente seguro existente, sin interpretar HTML arbitrario. No buscar el plan analizando los títulos traducidos de la descripción. No duplicar el plan en estado de edición. Un cambio de ID invalida respuestas tardías de la tarea anterior. Probar A lenta y B rápida.

## Referencia y comparación

En 1280 × 800 y 360 × 800 usar el mismo contenido del prototipo. Cabecera verde oscuro #123a43, superficie clara, borde inferior activo #087968 de 3 px y foco contrastado. Reutilizar tokens equivalentes de Studio. Mantener jerarquía, orden y legibilidad al variar el ancho. Permitir adaptación de tipografía y texto. El ejemplo usa botones nativos con aria-pressed y no requiere un patrón de pestañas. Si Studio ya tiene pestañas accesibles, respetar su convención de teclado.

| AC | Acción | Observable y contraejemplo | Evidencia requerida |
|---|---|---|---|
| 1 | Desde Objetivo, activar Plan con teclado | Solo Plan visible y foco conservado. Falla si solo cambia el subrayado. | Captura y estado accesible en ambos anchos |
| 2 | Abrir caso sin plan y volver al caso con plan | Mensaje explícito y después tres pasos, sin residuos del caso previo. Un error de red no equivale a plan vacío. | Secuencia real con datos conocidos y error controlado |
| 3 | Activar Pruebas y volver a Plan | Sin escritura, duplicación ni pérdida de sangría del dato real. | Traza de lectura y comparación con el modelo persistido |
| 4 | Cambiar rápidamente de A a B | Nunca aparece el plan de A dentro de B. | Prueba de respuestas invertidas y captura final |

La maqueta permite explorar navegación y ausencia de plan. La red, la carga, los errores y la concurrencia se verifican en el producto. Para iterar, versionar referencia y describir diferencia, motivo, AC y capturas anterior/nueva. No actualizar la referencia para ocultar el defecto observado.
