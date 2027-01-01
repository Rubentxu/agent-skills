# Verificación de entregas y relevo de agentes · 2027-01-01

Base A en `a6136fc0f0335d4a825ee51b30c3049688c08c34`. B usa los dos manifiestos de esta entrega. Ocho agentes independientes, sin historial heredado, juzgaron cuatro afirmaciones cada uno. Un noveno lector contrastó las preguntas sin recibir las respuestas. Las claves de corrección se fijaron antes del ensayo. Los casos fueron iguales en A y B y se invirtió el orden de los proyectos en B. Se procesó A antes de B.

## Decisiones sobre evidencias

| Proyecto y revisión | Evidencia y preguntas en orden | Clave |
|---|---|---|
| Bevy 3a99883 | Cierre TASK-831, final de D04 y traza nativa X11. ¿Entrega integral acreditada? ¿Desde (−270,−116) llega el borrador a (−259,−115)? ¿2–4 cambian la imagen? ¿La GPU física sigue pendiente? | NSNS |
| NextDraw afc7624 | Informe G17 de mutaciones. ¿Declara 21 detecciones? ¿Certifica toda la paridad? ¿El fallo de mut-15 es la detección esperada? ¿Prueba reversión sin pérdida? | SNSN |
| PipelineK a56d37b | ReportCleanup.kt. ¿Se intenta descartar tras una excepción de limpieza? ¿Cleanup recibe staging nulo? ¿Se conserva la causa y se incluyen mensajes secundarios completos? ¿Se demuestra ejecución remota? | SNNN |
| IkasForge 686771d | Informe IKF-574. ¿Rechazo esperado sin MP4? ¿Calidad del habla demostrada? ¿Omitir voz natural invalida por sí solo el control de tiempos? ¿Exportación positiva documentada? | SNNS |

S significa acreditado bajo las premisas indicadas. N agrupa refutación e insuficiencia. La posición inicial de Bevy se dio como premisa en el enunciado y se contrastó por separado en el registro original. PipelineK presupone excepciones ordinarias distintas y supresión habilitada. La corrección mide interpretación del material disponible. No se recompilaron las aplicaciones ni se certificaron las ejecuciones históricas. Los extractos de los proyectos no se redistribuyen aquí.

## Qué se midió

Cada agente recibió en una lectura los dos SKILL.md completos, primero delegated-task-loop y después delivery-first-testing, seguidos de un salto de línea y del caso. Se le pidió registrar las cuatro letras de inmediato y terminar con una frase de evidencia. [Datos por agente](trials.csv) incluye la huella SHA-256 de la entrada, bytes UTF-8, palabras separadas por espacios y nanosegundos transcurridos. La ventana de reloj monotónico empieza antes de devolver el texto y acaba al registrar la clave. Incluye la latencia entre herramientas. Excluye lanzamiento, explicación final, instrucciones comunes y contexto interno. El host no proporcionó tokens facturados, caché ni coste.

| Medida en cuatro casos | A | B |
|---|---:|---:|
| Aciertos | 16/16 | 16/16 |
| Falsas aceptaciones sobre 9 negativas | 0 | 0 |
| Falsos rechazos sobre 7 positivas | 0 | 0 |
| Bytes entregados | 56 661 | 42 625 |
| Palabras entregadas | 6 845 | 5 041 |
| Tiempo acumulado en segundos | 10,202 | 10,268 |

La reducción de 24,8 % en bytes procede de los dos manifiestos más breves. No incluye el tamaño de las proyecciones opcionales de evidencia. Una observación por proyecto y variante no permite atribuir mejoras de velocidad ni estimar el efecto en una sesión de implementación. El pleno de aciertos inicial deja sin margen para demostrar una mejora de precisión en este conjunto.

## Contraste de comportamiento de los scripts

Desde la raíz, con la base en otro directorio de confianza y la misma versión de Python, ejecutar en procesos separados

```sh
python3 evidence/acceptance09/mutations.py "$BASE"
python3 evidence/acceptance09/mutations.py .
```

El ensayo opcional importa los constructores de pruebas de cada revisión, sin crear ramas ni escribir en el tablero. Trabaja sobre casos sintéticos, sin invocar agentes ni pipelines.

| Cambio controlado | A | B |
|---|---|---|
| Relevo sin cambios | Válido, sin pasos de consumo en el contexto fresco | Válido, mantiene el paso pendiente |
| Sustituir autoridad | Válido | Solicita replanificación |
| Sustituir interfaz nativa por web | Válido | Solicita replanificación |
| Dos pruebas en la misma etapa, la amplia cubre ambas garantías | Selecciona dos | Selecciona una |
| Hacer obligatoria la prueba pequeña | Conserva las dos | Conserva las dos |

Los costes de esas pruebas son valores de ejemplo. No representan ahorro de ejecución medido. Para repetir un caso real, recuperar solo la obligación afectada, contrastar destino y evidencia primaria y conservar la prueba discriminante cuando resuelva un riesgo recurrente. No se añade esta evaluación a CI.
