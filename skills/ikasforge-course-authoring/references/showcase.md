# Lente Showcase: exposición efímera

**Intención que la activa:** exponer o demostrar algo leyendo un documento, sin importarlo a la biblioteca, sin evaluarlo y sin convertirlo en curso. Si la petición pide progreso, práctica verificable o persistencia del alumno, la ruta es [Curso: autoría](authoring.md), no esta lente.

**Hechos que la habilitan en ejecución:** una carpeta cuyo raíz contiene `showcase.md` y una superficie de la versión efectiva que carga exposiciones — la extensión de VS Code, o un consumidor del Core que acepte el directorio como exposición. La autoría del documento no necesita esa superficie; abrirlo, paginarlo y afirmar su renderizado, sí.

**Salida esperada:** un `showcase.md` válido y legible tal cual: cabecera de metadatos, escenas por títulos, recursos locales confinados y ningún efecto al abrir.

## Forma del documento

- La primera línea es `---` y la cabecera declara al menos `id: <slug>` en minúsculas; `title:` es opcional y la revisión la calcula el Core del contenido completo, así que no se declara a mano. Confirma los campos admitidos en la versión efectiva antes de añadir ninguno.
- Cada título de nivel 1 o 2 abre una escena. El sufijo `{#id}` en el título declara un id de escena estable y único; sin sufijo, el Core deriva el id del título y resuelve las colisiones. El contenido anterior al primer título es la escena de introducción.
- Las imágenes y recursos son ficheros locales referenciados con ruta relativa desde la raíz de la exposición. Una ruta con `..` o absoluta se rechaza al abrir: nada sale de la carpeta.
- Una exposición se lee; no ejecuta nada. Los bloques de código se muestran para copiarlos, pero abrir la exposición no arranca sandbox, terminal, vista previa ni contenedor alguno, y ningún clic de escena ejecuta shell por sí mismo.
- El cursor de escenas —Anterior y Siguiente, pausa, notas del expositor— es comportamiento de la superficie que presenta, no datos que el documento declare. El autor ordena el documento; no programa el cursor.

## Qué medio lleva cada escena: ninguna nace diapositiva

Que la superficie pagine por escenas no convierte cada escena en una diapositiva. Antes de escribirla, fija su ficha según [Director](director.md): objetivo, información que debe percibirse, práctica —en Showcase, lectura sin ejecución— y evidencia de que se percibió. Recién entonces elige el medio: texto cuando basta leer una relación en orden; diagrama cuando la relación es espacial y estática; toma de vídeo solo cuando lo que debe percibirse es un gesto o un movimiento que el texto oculta. Si ningún medio deja percibir la información sin ocultarla, dilo en la escena y deja el hueco declarado con su remedio en vez de rellenarlo con el formato habitual.

## De escena de Showcase a material de curso

Reutilizar una escena como materia prima de un curso exige un rediseño pedagógico explícito, nunca una copia de fichero:

1. Reescribe la escena como lección con objetivo observable, práctica y evidencia propias; el tono expositivo no acredita aprendizaje.
2. Añade lo que Showcase expresamente no tiene: declaración de capacidades, acción o comprobador que observe un resultado independiente, y modo de finalización conforme al contrato vigente.
3. No traslades progreso, porque no lo hay: Showcase no registra lecturas ni intentos. Nada de la exposición llega al curso como estado del alumno.

Si el rediseño no se hace, el material sigue siendo una exposición y debe presentarse como tal.

## Sin superficie que cargue la exposición

Alternativas honestas, sin instalar nada: entregar el documento con la ruta exacta para abrirlo en VS Code, describir su estructura de escenas y declarar NOT_RUN para apertura, cursor y renderizado. Tampoco afirmes que «se ve bien» desde un validador de Markdown ajeno: la validación que cuenta es la del Core efectivo cuando exista. Si además se necesita una copia desconectada para compartir, la lente [Replay](replay.md) decide si la versión efectiva puede exportarla; sin esa capacidad, el documento viaja como fichero y la limitación se declara.
