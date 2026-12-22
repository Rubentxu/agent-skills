# Lente Ensayo: validación proporcional

**Intención que la activa:** obtener evidencia suficiente sobre un cambio concreto, sin convertir el proceso en una batería fija. **Hechos que la habilitan:** el validador del binario efectivo sobre el artefacto real, y para la práctica, un sandbox autorizado. **Salida esperada:** cada dimensión como PASS, FAIL, NOT_RUN o N/A justificado. Cuando la versión efectiva ofrece un plan de preparación sin efectos, forma parte de este ensayo y de la lente [Entorno y laboratorio](environment.md): dice qué falta antes de ensayar, sin descargar ni arrancar nada.

No conviertas el proceso en una batería fija. Decide según el cambio y su riesgo; reutiliza evidencia vigente. Registra versión del Core, revisión de contenido y tecnología, entorno, comandos, resultado y límites.

| Dimensión | Evidencia mínima |
|---|---|
| Estructura | `ikasforge author validate <id> --dir <raíz> --json` o `ikasforge validate <dir> --json`; salida y código |
| Fidelidad | API y ejemplos contrastados con versión/revisión; ejecutar ejemplos representativos cuando sea posible |
| Práctica | Sandbox autorizado: estado inicial incorrecto produce FAIL con pista, respuesta correcta produce PASS; error de entorno separado |
| Experiencia | Vista previa o VS Code: código visible, navegación, editor/terminal y acciones comprensibles; UI real si se afirma UI real |
| No regresión | Hash/diff de lecciones previas no afectadas, revisar solo contratos y rutas modificados |
| Preparación | Plan sin efectos de la versión efectiva, si existe: dependencia presente, ausente o con remedio, sin descargar ni arrancar nada |
| Transporte | Paquete, identidad y digest; importación en perfil desechable y lectura |
| Publicación | Índice/artefactos HTTPS desde consumidor sin credenciales e instalación real |
| Jerga no presentada | Pasada local sobre el texto antes de sintetizar: avisos con término, capítulo, segmento y sugerencia; ver [comprobación «jerga no presentada»](#comprobación-jerga-no-presentada) |

Registra cada dimensión como PASS (evidencia observada), FAIL (defecto reproducido), NOT_RUN (sin ejecución o sin infraestructura) o N/A (justificado). Un draft, mock, fixture, validador o importación no acreditan un laboratorio real. Un error de entorno no es un fallo del alumno.

No ejecutes material externo desconocido en el host. Usa un perfil desechable y un sandbox limitado para las prácticas, nunca la biblioteca del alumno para pruebas invasivas. Si faltan permisos o runtime, conserva el borrador y explica la prueba pendiente.

Cierre: criterios logrados, evidencias referenciables y pendientes que cambian la aceptación. No prometas experiencia validada ni publicación por el mero hecho de que los archivos estén en Git.

## Comprobación «jerga no presentada»

**Nombre exacto:** comprobación «jerga no presentada» de la lente Ensayo (IKF-404). Detecta la primera mención de una sigla o término del glosario que llega sin haberse presentado al alumno: sin definición anterior en la pieza, sin prerrequisito declarado y sin explicación inmediata en la misma frase. El vocabulario de [Director](director.md) —qué término se introduce antes de usarlo y qué sigla se explica— se comprueba aquí; no se redefine en aquella lente.

**Cuándo y con qué coste:** pasada local sobre el texto, antes de sintetizar cualquier narración. No usa GPU, navegador ni modelo de lenguaje para detectar coincidencias: solo el script de la skill, [`scripts/jerga_check.py`](../scripts/jerga_check.py), sobre el glosario-fixture de la pieza. Si cambia una definición, se vuelve a revisar desde el primer segmento afectado —el script reevalúa la pieza en orden y basta relanzarlo—.

**Entradas (glosario-fixture):** un JSON con el glosario mínimo —cada término con sus alias—, los prerrequisitos explícitos por lección y los segmentos en orden de aprendizaje, cada uno con su `texto` (narración y rótulos) separado de su `codigo_literal`. Ejemplo reproducible: el [fixture IKF-404](../examples/glosario-fixture-ikf404.json), con ensayo ejecutado en [ensayo-ikf404](../examples/ensayo-ikf404.md). El fixture distingue dos clases por término y lección: `DEFINIDO_EN_PIEZA` (definido en la propia pieza: antes o en la misma frase) y `ASUMIDO` (prerrequisito declarado de la lección); un término sin ninguna de las dos es `SIN_DEFINIR`, y uno que solo aparece en código literal queda `sin_mencion_en_prosa`.

**Procedimiento:**

1. Fija el orden de aprendizaje: lección → segmento → frase, tal como lo leerá el alumno. Nunca se escanea un segmento posterior para salvar uno anterior.
2. Separa el código literal: lo que vive en `codigo_literal` no cuenta ni como mención ni como definición, así que una coincidencia accidental ahí no genera aviso.
3. Por lección, inicializa dos conjuntos vacíos —definidos en la pieza y vistos— y suma los prerrequisitos declarados de esa lección como asumidos. La siguiente lección arranca sin supuestos ocultos: lo definido en la anterior no se hereda salvo que se declare prerrequisito.
4. Recorre frase a frase. En la primera mención de cada término o alias: si está en los prerrequisitos declarados, es `ASUMIDO` y no avisa; si ya se definió antes en la misma lección, es `DEFINIDO_EN_PIEZA` y no avisa; si la misma frase lo define de inmediato, es `DEFINIDO_EN_PIEZA` y no avisa. Son definiciones en la misma frase el paréntesis inmediato tras el término, «…, es decir, …», «término es/significa …» y «definimos/llamamos/se llama término». El ejemplo aceptable fijado para esta comprobación es: «Todo se maneja desde la CLI (Command Line Interface, la interfaz de línea de comandos), es decir, desde la terminal» —primera mención con la explicación pegada a ella, sin aviso—.
5. Si la primera mención no cumple ninguna condición anterior, emite un aviso con **término, capítulo, segmento y sugerencia** (definir antes de usar o declarar el prerrequisito), por ejemplo: `SSE · Lección 1 · Transporte de eventos · L1-S1`. Una definición posterior no corrige retrospectivamente el aviso: el informe conserva el aviso con su primera-mentión y anota, aparte, en qué segmento llegó la definición tardía.
6. Al cerrar cada lección, vuelca la clasificación por término para poder auditarla: definido en la pieza frente a asumido, aviso abierto o solo en código.

**Regresión nombrada — JERGA-REG-01 «SSE sin presentar»:** en el fixture IKF-404, la primera mención de SSE llega desnuda en `L1-S1` y su definición recién aparece en `L1-S3`. Ese caso es la regresión permanente de esta comprobación: si una revisión «arregla» el aviso mirando la definición posterior, marca `L1-S1` como correcto o deja de avisar en la primera mención sin explicar, ha roto JERGA-REG-01. Las pruebas `tests/test_jerga_check.py` la fijan junto al resto de casos (definición anterior, prerrequisito declarado, código literal, ejemplo fijado de la misma frase y reinicio en la siguiente lección).

**Comprobación por una persona (NOT_RUN hasta ejecutarla):** la pasada automática detecta la forma, no que la explicación se entienda. Para cerrarla, una persona lee el fixture en orden —`L1-S1` → `L1-S3` y la frase fijada de la CLI— y, antes de seguir al segmento siguiente, escribe con sus palabras qué significa cada término encontrado y para qué sirve. Es PASS si acierta en la primera mención de API y CLI, acepta JWT como prerrequisito declarado y detecta que SSE no se entiende hasta `L1-S3`; es FAIL si no puede explicarlo en ese punto. Se registra quién lo hizo, la fecha y sus respuestas literales. Hasta entonces esta parte queda NOT_RUN y ningún PASS automático la sustituye.

Comando repetible desde la skill: `python3 scripts/jerga_check.py examples/glosario-fixture-ikf404.json` (sale con código 1 si hay avisos). El validador del repositorio no cambia: esta pasada es local a la skill y no toca el motor.

## Composición opcional con Begira

Para laboratorios guiados, descubre opcionalmente `begira` con consentimiento del aprendiz. Separa intento autónomo y ayuda; no captures otras sesiones ni conviertas observación en requisito del curso.
