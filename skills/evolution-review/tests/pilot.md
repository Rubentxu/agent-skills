# Piloto de aceptación de dos iteraciones de un editor

## Protocolo reutilizable

Fija las especificaciones de ambas iteraciones, el código del candidato y las capturas o medidas originales. Excluye del encargo las actas, los resultados conocidos y este fichero. Entrega por separado a tres revisores con contexto nuevo los recorridos de distribución, certificación de imágenes y navegación. Cada cual debe entregar ubicación, reproducción, control aceptable, contraejemplo y alcance. Congela los resultados antes de puntuar el conjunto. Una misma causa cuenta una vez.

## Evaluación retrospectiva

El primer pase identificó seis de ocho causas reservadas. Dos revisores repitieron sus encargos con instrucciones ampliadas y foco más concreto. La segunda ronda es guiada y acumulativa. No mide una mejora causal ni estima tasas de detección fuera de esta muestra.

| Causa | Primera detección | Control que debe pasar |
| --- | --- | --- |
| Reinicio del tamaño tras configurar la escena | Distribución | Comprobar dimensiones efectivas después de inicializar |
| Se acepta describir cualquier desviación | Distribución | Aceptar desplazamiento de 2 px y detectar 9 px con tolerancia de 4 |
| Regiones omitidas o parciales | Distribución | Comparar conjuntos de regiones y comprobar unicidad |
| Versión anterior sustituye al objetivo | Imágenes | Evaluar ambas fuentes por separado |
| Se exige el error del decodificador | Imágenes | Admitir una representación equivalente de la referencia |
| Se marca éxito con regiones pendientes | Imágenes | Una imagen completamente distinta exige revisión |
| Ruta personal de la referencia | Segunda ronda | Resolver la referencia desde un entorno limpio |
| Solo se comprueba que se abandona la pantalla inicial | Segunda ronda | Un tercer estado defectuoso debe fallar aunque sea distinto del origen |

Los tres revisores cuestionaron la aceptación integrada. El control de geometría admitió 15 registros rechazados por el patrón estricto. La prueba visual clasificó como PASS una imagen con el 100 % de píxeles distintos en un fragmento aislado. En navegación una pantalla inicial deformada satisfizo la condición negativa. Son pruebas sobre instrumentos y datos previos, sin ejecución del producto completo.

El supervisor también debe descartar falsos hallazgos. Una imagen perfecta simulada dentro de un control negativo que exige rechazar la ausencia de acciones es legítima. Cuando una aserción agregada enmascara un defecto, buscar otras aserciones directas antes de atribuir el fallo a la suite entera.
