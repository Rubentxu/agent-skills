# Lente Director: elegir cada medio por escena y producirlo con evidencia

**Intención que la activa:** decidir, escena a escena, con qué medio se enseña algo —texto, diagrama, toma de vídeo, secuencia ejecutada— y producir el artefacto elegido (montaje, propuesta o vídeo) exportado y comprobado antes de entregarlo, sin dar por hecho ningún formato. Una petición de «haz las diapositivas» propone una ruta, no la decide: manda lo que cada escena debe enseñar.

**Hechos que la habilitan en ejecución:** los subcomandos `director` enumerados en el binario efectivo según [descubrimiento](discovery.md) —`director doctor`, `director create|inspect|plan|export` y, para adjuntar, `director attach propose`— y las capacidades `obs/studio`, voz y renderizador observadas en esa sesión. La voz solo entra con configuración declarada en la factoría (proveedor, modelo y, si clona, referencia con su transcripción); sin esa declaración no hay síntesis que prometer. Sin esos hechos, esta lente trabaja en modo diseño: deja la ficha de cada escena y devuelve NOT_RUN con el remedio, sin inventar comandos, tomas ni exportaciones.

**Salida esperada:** por escena, una ficha decidida con su medio elegido o descartado y su motivo; tomas reutilizadas solo con huella verificada, pendientes nombrados sin hinchar el resto de la escena, ningún adjunte sin aceptación humana; y —cuando la ficha elige vídeo— un MP4 exportado en modo estricto junto a su manifiesto de hashes en la factoría del autor, listo para referenciarse desde el curso con ruta relativa o para entregarse como evidencia suelta. El vídeo nunca acredita por sí solo una práctica viva: es material grabado (véase [Replay](replay.md)) y el ensayo de la práctica sigue siendo de la lente [Ensayo](validation.md).

## La ficha de cada escena manda

Antes de elegir medio, cada escena —de exposición o de lección— identifica por escrito:

1. **Objetivo:** qué sabrá hacer o reconocer el alumno al terminar la escena, observable.
2. **Información que debe percibirse:** la acción, la relación o el estado que tiene que verse —un gesto y su trayectoria, una relación entre nodos, un antes/después causal—.
3. **Práctica:** qué hará el alumno en esa escena, o que solo la leerá/verá y en qué momento practicará.
4. **Evidencia:** qué salida acreditará el objetivo —una corrida, una pantalla reconstruida, una comprobación—, y qué no la acredita.

El medio se elige después de la ficha, nunca antes. Se descartan los medios que oculten la acción o la relación que debe percibirse: una diapositiva de texto bajo el cursor no enseña un gesto motor; un vídeo de una relación estática de tres nodos la hace ilegible e irreutilizable; un diagrama no acredita una ejecución. Entre alternativas que enseñan igual, priorizar en este orden, sin porcentajes fijos ni cuotas por tipo de medio: **legibilidad** de la información que debe percibirse, **acceso** (sin red, sin laboratorio, con la fuente visible si el render falla), y **coste** de producir y mantener la escena.

## Adopción nativa y decisión temporal (antes de producir)

Descubre las operaciones efectivas de Director por CLI/MCP y sus permisos, y elige la ruta MCP directo / CLI / SDK / Code Mode según coste, autoridad y deduplicación en [Descubrimiento](discovery.md) —en particular: solo el broker de Code Mode deduplica un `director.propose` con `save` repetido; por CLI/MCP/SDK cada repetición crea otra `prp-*`, así que guarda la primera `proposalId` antes de reintentar (IKF-447/450)—. Prioriza las capacidades nativas observadas de captura (webcapture, OBS, cast), Journey, montaje anclado a frases, edición multipista, capas y review. No inventes flags ni asumas paridad entre superficies. Para cada carencia registra operación buscada, evidencia de ausencia, alternativa mínima y si merece feedback de producto. Los scripts externos son adaptadores puntuales, no un segundo editor.

Amplía la ficha existente con el cambio que debe verse, su intervalo narrativo, medio elegido y alternativa descartada, herramienta observada y evidencia esperada. Distingue grabación de ejecución real, replay, simulación declarada y recurso estático.

| Intención | Medio preferente | Evidencia mínima |
|---|---|---|
| Enseñar un comando | Terminal real grabada | Entrada, ejecución, salida y resultado esperado |
| Enseñar un workflow gráfico | Captura real de la superficie objetivo | Acción, control utilizado, cambio de estado y resultado |
| Explicar estructura estable | Diagrama estático legible | Relaciones identificables |
| Explicar orden, flujo o transición | Diagrama progresivo o capas temporizadas de Director, si disponibles | Etapas y relaciones sincronizadas; no confundir ilustración con ejecución |
| Explicar un concepto o mostrar un resultado | Texto, imagen o tarjeta si bastan | Legibilidad y correspondencia con el guion |

Si se enseña Studio Wails, una demo CLI no acredita su UX. Descubre captura autorizada de escritorio o una superficie de ensayo equivalente observada; si falta, deja el gesto pendiente. Para web, reutiliza Journey y webcapture si el contrato efectivo lo permite. Captura acciones y estados, no esperas arbitrarias; conserva el bruto y las marcas. No aceleres hasta hacer ilegible el gesto ni simules tecleo como ejecución real.

Antes de renderizar, revisa una muestra vertical representativa. Conserva recursos, narración, subtítulos, rótulos, foco y demás capas editables en el modelo nativo cuando estén soportados. Reutiliza hashes y corrige solo el segmento afectado; si el exportador exige render completo, distingue ese coste de regenerar fuentes o voz. No añadas un manifiesto paralelo si el contrato existente ya expresa el dato.

**Cuando importe cómo se percibe una transición**, ensaya el instante difícil con la [guía de dirección visual](direccion-visual.md). Úsala también para comparar variantes o explicar un cambio que se pierde durante el montaje. Si basta una relación estática o una corrección de texto, omítela. Si solo se pide guion o storyboard, termina en el diseño.

## Gestos: reutilizar la toma correcta o dejar solo el gesto pendiente

Cuando la información que debe percibirse es un gesto en pantalla y OBS está ausente (`obs/studio` no disponible o `director obs status` sin servidor):

- Si existe una toma ya autorizada y `director inspect` la confirma con la misma huella SHA-256 que `director create` guardó —misma procedencia declarada, sin cambios—, se reutiliza tal cual: OBS es el medio de *capturar*, no un requisito para *enseñar* un gesto ya grabado. Anota en la ficha la huella y el veredicto de `inspect`; el plan y la exportación leen el proyecto sin tocar la fuente.
- Si la toma falta, cambió, no se admite o queda fuera de alcance, la escena no se bloquea entera: queda **pendiente solo el gesto**, con el resto de la ficha avanzada en borrador, y el remedio concreto junto a ella —grabar la fuente declarada con OBS propio, o importar un fichero ya grabado fuera con `director create <archivo> --project <dir>`—. Jamás se inventa una toma, se marca el gesto como enseñado o se sustituye por una descripción que parezca vídeo.

## Relaciones estáticas: el diagrama sencillo gana al vídeo

Para una relación estática con pocos nodos —el caso de referencia son tres nodos— el medio preferente es un diagrama sencillo: fence `mermaid` offline según [Visual](visual.md), con la fuente legible aunque el renderizador falle. Grabar un vídeo de tres cajas quietas solo añade coste y opacidad.

Si el diagrama debe ser reutilizable y editable fuera del artefacto, coordina el intercambio con la skill `nextdraw-authoring`: entrégale el objetivo didáctico, la relación que debe percibirse y el texto alternativo, y recibe el fichero editable con su vista offline; este proveedor valida la integración en el curso o la exposición. Sin ese proveedor disponible, el fence Mermaid sigue siendo la salida válida y la limitación se declara. No copies motores de diagramas en esta guía: el contrato es el fence que la versión efectiva acepta. Comprueba las etiquetas contra el pin efectivo de tu sesión antes de prometerlas: en IKF-447 el pin observado (CLI 0.11.0) rechazaba `label` en nodos y conexiones pese a estar documentado en otra guía (H-447-04); la vía honesta entonces es componer sin etiquetas, exportar y declarar NOT_RUN para las etiquetas, sin inventar un campo con otro nombre.

## Secuencias causales: ejecutar, no solo dibujar

Cuando lo que debe percibirse es una cadena causal que el alumno debe provocar —paso que produce un resultado observable—, el medio es la **ejecución**, no su representación: recorrido guiado o plan de ensayo de [Journey](journey.md), celda de notebook o acción tipada enumerada en la versión efectiva. El diagrama puede orientar antes del paso, pero la evidencia es la corrida real con su veredicto; sin corrida, rehearsal + NOT_RUN en vivo, y la escena no se da por enseñada.

## Factoría del autor: entorno de producción, nunca artefacto

La producción ocurre en un directorio de trabajo del autor, fuera del árbol del curso y de cualquier repo de producto. Ese directorio puede contener rutas personales; el artefacto del curso no: lo que viaje al paquete entra con ruta relativa y hash, o se declara como degradación (lente [Visual](visual.md)). Confundir factoría con artefacto es el defecto que esta sección previene.

```text
<factoria>/
  README.md                  layout, convenciones de nombres y equivalencias con lo heredado
  herramientas/              scripts vigentes; un solo ejemplar por tarea, retirados a archivo/
  guiones/<slug>.md          fuente editorial por vídeo; los scripts leen de aquí
  voz/
    voz-default.json         única configuración de voz del pipeline
    manifiesto-voz.json      proveedor, modelo y hashes de referencia/transcripción
    fragmentos-<slug>.json   log por fragmento: modelo pedido frente a realmente usado
  capturas/<tema>/           pantallazos numerados NN-<paso>.png
  tarjetas/<tema>/           slides renderizadas con la misma convención
  muestras/                  pruebas de voz/modelo; nunca mezcladas con salida/
  fuentes/<slug>/            trabajo regenerable: bruto/, segNN.wav, clips, fuente y segmentos
  proyectos/<slug>/          director.json (lo escribe la CLI) y manifiesto.json (lente 2, abajo)
  salida/<slug>.mp4          candidatos y finales, con .vtt y transcripción
  registro/                  exportaciones.jsonl (append-only) y verificación de integridad
  archivo/<slug>/<fecha>/    snapshot previo a cada reconstrucción
```

Reglas que gobiernan la factoría: los brutos (grabaciones, casts, referencias de voz) son inmutables y los derivados son nuevos ficheros; nada único vive solo en `/tmp` —el bruto y sus marcas se copian a `fuentes/<slug>/bruto/` el mismo día—; ninguna reconstrucción masiva sin la aprobación del propietario sobre una muestra completa ya renderizada; y nada sobrescribe una salida aprobada sin snapshot previo en `archivo/`. No se renombran ficheros ya referenciados por un `director.json` (guarda rutas absolutas): el layout se adopta en lo nuevo y la equivalencia se anota en el manifiesto.

## Manifiesto, integridad y custodia

Cada exportación deja `proyectos/<slug>/manifiesto.json`. Sin manifiesto completo no hay entrega: guion (ruta y sha256), voz (proveedor, modelo, dispositivo y hashes de referencia), captura (método, bruto y marcas con sha256), clips (rango origen, factor y duración), proyecto director (sha256 y si se usó `expectSha`), exportación (perfil, estricto, sha256 de salida y duraciones de vídeo/audio) y QA (rejilla de frames, decodificación, cola de audio, aprobación del propietario: pendiente, muestra o final). Si un campo no aplica, vale `null` explícito; ningún secreto ni token entra en el manifiesto.

Custodia mínima: antes de `edit` o `export`, `ikasforge director inspect` debe dar el mismo sha256 de la toma; si la fuente cambió o falta, se rehace la toma en vez de forzar. `edit --file` lleva siempre `--expect-sha` (el lote entra entero o no entra); sin él la respuesta tipada es `expect_sha_required` y con la revisión obsoleta, `stale_revision` —re-inspecta y repropone sobre el `revisionSha` observado, nunca fuerces la huella anterior (IKF-448; tabla completa en [Ensayo](validation.md))—. Tras exportar se verifica con `sha256sum -c` contra los hashes del manifiesto y el resultado se guarda en `registro/`; tras una serie aprobada se copia la factoría completa a un segundo destino declarado por el propietario. Director guarda la ruta absoluta de la toma: el manifiesto registra además la raíz relativa a la factoría para poder re-localizarla, y los diagnósticos compartibles se piden con `inspect --shareable`.

## Voz: solo con configuración declarada

- `voz-default.json` es la única configuración; precedencia: variable explícita del proyecto > ese fichero > error. Nada de rutas de voz dispersas en scripts ni en el contenido del curso.
- Cada síntesis escribe su log por fragmento (proveedor/modelo pedidos frente a usados, dispositivo, fichero y sha256). Un fallback a otra voz se ve en ese log y en el manifiesto; jamás es silencioso, porque dos timbres en un vídeo son un defecto del artefacto.
- Con GPU se comprueba antes de sintetizar (utilidad del driver y CUDA en el entorno) y el dispositivo queda en el manifiesto; sin GPU se declara CPU y se asume el coste. La clonación exige referencia y transcripción alineadas, con sus hashes en el manifiesto de voz.
- Si el producto carece de perfil de voz persistente, el defecto vive en este pipeline y se sigue como tarea del backlog del producto; no se simula dentro del curso ni se promete al alumno una voz que el binario efectivo no ofrece.

## Guion instructivo: nombres reales y explicaciones completas

- En la narración en español, los conceptos se nombran en español: **tarea** (no «job»), **ejecución** (no «build» ni «tirada»), **plantilla** (no «template») salvo el rótulo literal de la interfaz. Los rótulos tal cual se ven en pantalla (`Job name`, `Build now`, `Pipeline key`) se citan únicamente para localizarlos a simple vista, presentados como cita; el resto del relato usa el término español con su concordancia.
- Una alegoría solo vale como ejemplo inicial, presentado como tal («imagina…»), y nunca sustituye al nombre real cuando se muestra la interfaz: al narrar un pantallazo o una grabación, pestañas, campos y botones se llaman por su rótulo. Lo mismo aplica a títulos de slide y cues: nombre real primero, metáfora como mucho detrás.
- Explicar completo, sin telegramas: qué es cada cosa, para qué sirve, qué pasa si algo va mal y dónde se comprueba. Si el guion no da tiempo a explicarlo mientras se ve la acción, se ensancha el tramo en el método de captura en vez de resumir la explicación.

## Método serie estática (slides), cuando la ficha lo elige

1. Guion en `guiones/<slug>.md` en el español del propietario, con cada término explicado en su primer uso. El guion es contenido: si engaña o aburre, el render no lo salva.
2. Tarjetas en `tarjetas/<tema>/` desde el guion; antes de montar, leer una tarjeta renderizada y comprobar que no quedan marcas de Markdown (`**`, `[[...]]`) visibles.
3. Fuente, segmentos y narración en `fuentes/<slug>/`, con la voz por fragmentos de la sección anterior.
4. `ikasforge director create <fuente> --project proyectos/<slug>`, `edit` del lote de cues con `--expect-sha` si aplica, y `export --strict` hacia `salida/`. El destino nunca es la fuente.

## Método captura interactiva (grabación real)

Primero ensaya la ruta nativa descubierta (captura, montaje, edición y revisión). Los pasos externos siguientes son respaldo únicamente para capacidades ausentes o incompatibles demostradas; registra el motivo y no dupliques funcionalidad nativa.

1. Grabar la interacción real (p. ej. `record_video` de Playwright) o importar un cast con `import-cast`; el bruto entra en `fuentes/<slug>/bruto/` el mismo día.
2. Marcas **absolutas** desde el inicio del fichero de grabación —no desde el login—: una por acción y una por campo cuando la voz describe campos. Una marca relativa adelanta la voz sobre el formulario.
3. Localizar la ventana real de progreso muestreando frames cada 1–2 s antes de elegir rango: lo que dura en pantalla no es lo que tarda el proceso en segundo plano.
4. Recortar cada clip con `-ss <inicio> -i <bruto> -t <duración destino>` y `setpts=<factor>*PTS`, con `factor = destino/origen`, verificando por `ffprobe` la duración de cada clip (±0,6 s) antes de concatenar. Si la ventana sobrepasa el final del bruto, rellenar con `tpad=stop_mode=clone` hasta cubrir el destino y recortar exacto. No fiar la sincronía a un único `trim` de filtro: sobre WebM ya tomó otro tramo y dejó una captura estática con la salida ya completa.
5. Concatenar sin recortes posteriores y seguir el método slides desde el paso 4, con un cast importado tratado como toma declarada (intervalo y fuente en el proyecto, nunca dibujando la entrada de teclado). La toma terminal/cast ya se revisa, se aprueba y se empaqueta desde IKF-459 —el hueco antiguo de «no empaquetable» está cerrado y no debe enseñarse como vigente—: un cast modificado pero válido bloquea como `fuente-cambiada` y uno truncado como `fuente-no-sondeable`, sin relajar otros controles.

## QA de la lente (bloqueante)

Ningún MP4 se presenta al propietario sin estas comprobaciones, guardadas como evidencia en `fuentes/<slug>/qa/`:

1. **Duraciones:** `ffprobe` del resultado final ≥ narración más margen; un vídeo más corto que su audio es defecto. La cola se verifica con `volumedetect` en los últimos segundos: debe haber voz real hasta el cierre, no silencio.
2. **Frames leídos de verdad:** rejilla con inicio, mitad y fin de cada segmento; cada frame muestra lo que ese tramo narra. Que el contenedor decodifique sin errores no cuenta como verificación visual.
3. **Progresión:** en tramos de ejecución los frames son distintos y muestran avance; una salida ya completa y quieta durante segundos es defecto, salvo pausa declarada en el guion.
4. **Progresión semántica y adecuación:** contrasta las marcas y estados reales con inicio, cuerpo y resultado del tramo. Cursor parpadeante, ratón en movimiento o píxeles distintos no prueban ejecución. Verifica testigo positivo en fuente y resultado esperado en salida, sincronía con la frase y legibilidad durante la acción. Un diagrama progresivo debe explicar relaciones, no decorar. Si falta evidencia, FAIL o NOT_RUN según corresponda; no sustituir por una tarjeta ni aprobar por integridad técnica. En el testigo de privacidad, distingue el borde de la fuga: los píxeles saturados solo en las filas que la proyección añade fuera del rectángulo real de ocultación son el borde fraccionario redondeado al centro del píxel (desde IKF-456 no bloquean), mientras que un escape genuino dentro del rect sigue bloqueando —no relajes el control por el borde ni conviertas el borde en fuga sin ese contraste—.
5. **Texto en pantalla:** ninguna slide con marcas de Markdown ni rutas privadas visibles.
6. **Integridad:** `inspect` conforme, `sha256sum -c` contra el manifiesto en verde y log de fragmentos de voz sin desvíos no anotados. La aprobación se registra como de muestra o final, con la clase como campo estructurado (`approvalClass` al aprobar, IKF-456): sin `final` explícito —sin declarar o en registros legados— se lee como no-final, y una aprobación de muestra no autoriza a sobrescribir finales sin snapshot ni equivale a aceptación final. Aprobar exige informe de revisión válido y firma humana explícita (`--by`): sin informe válido, el CLI diagnostica primero la revisión y puede no nombrar la firma ausente (IKF-447, H-447-08); prepara el informe antes de concluir que falta la firma, y no infieras aprobación de un PASS técnico.
7. **Cancelación, plazo y corrupción no se confunden:** una revisión interrumpida por el llamante se reporta como cancelada (`ErrReviewCancelled`) o con el plazo agotado (`ErrReviewTimeout`), sin informe ni hallazgo de corrupción, y solo se relanza con contexto vivo (IKF-451). La corrupción de decodificación es un hallazgo de bloqueo únicamente cuando la decodificación falla con el contexto vivo; si el padre murió, el error de contexto manda aunque la herramienta nombrara un fichero dañado.

## Vídeo sin editor, FFmpeg incompatible y sin director enumerado

Producir el vídeo de una escena no exige abrir un editor gráfico: `director export` renderiza el corte exacto del plan vía la capacidad ffmpeg declarada, y `director attach propose` ensaya el adjunte sin copiar nada; adjuntar exige la aceptación de una persona (`attach accept`). El agente propone; la persona acepta.

Si ffmpeg/ffprobe faltan, llegan en versión incompatible o `director doctor` los declara ausentes, el proyecto sigue abriéndose —`inspect` y `plan` son aritmética sobre el manifiesto, no ejecución— y la exportación degrada a diagnóstico con remedio: qué herramienta falta o sobra y qué instalar o corregir, decidido por el propietario. Nunca una exportación «hecha» en silencio ni un PASS sin MP4 sondeado.

Las versiones sin el subcomando enumerado no producen vídeo con esta lente: se entrega el guion y el plan de tomas como diseño, se declara NOT_RUN de producción nombrando el binario observado y se ofrece la alternativa honesta (slides legibles o evidencia en bruto) sin inventar comandos ni simular exportaciones. Lo mismo aplica a la voz sin configuración declarada y a una GPU prometida sin comprobar: se declara lo que falta y su remedio, no se sustituye en silencio.

## Feedback y coste de producción

Por hallazgo registra escena, objetivo, herramienta y versión observadas, esperado frente a observado, evidencia, causa (contenido, skill, factoría o Core), corrección mínima y caso de regresión. Distingue PASS funcional, visual, pedagógico e integridad; la aprobación humana no se deduce de ellos. Usa eventos y marcas antes de inspeccionar vídeo completo; selecciona fotogramas de acciones y fronteras, y visiona el intervalo cuando no basten. Registra tiempo, recapturas, resíntesis y renders cuando se midan, sin inventar métricas. Tras corregir, comprueba el tramo y sus fronteras, hashes de recursos no afectados y revisión vigente. Detén iteraciones al satisfacer los criterios; escala carencias repetidas al backlog, no construyas otro motor por una excepción.

## Errores frecuentes ya pagados

| Síntoma | Causa raíz | Prevención |
|---|---|---|
| Voz cortada al final | Recorte por clip + redondeo de fps | Margen por clip + `tpad` clonado; QA 1 |
| Captura estática ya completa | Rango con la espera posterior al fin | Ventana real muestreada; QA 3 |
| Clip con duración origen pese al factor | `-t` limitado al origen | `-t` = destino; assert por clip |
| Voz adelantada al formulario | Marcas relativas al login | Marcas absolutas por campo |
| Dos timbres en un vídeo | Fallback silencioso entre modelos | Log por fragmento obligatorio |
| Marcas `**` en slides | Markdown sin renderizar | Leer una tarjeta renderizada |
| Proyecto que no reabre tras mover la factoría | Ruta absoluta de la toma en el proyecto | Raíz relativa en el manifiesto; no renombrar |

**Cierre de la lente:** salida y registro de exportaciones actualizados (fecha, slug, sha256, duraciones, aprobación), `INDICE.md` regenerado desde manifiestos si la factoría lo usa, y reporte por dimensión sin PASS para lo no ejecutado, igual que en el resto de la skill. El vocabulario de esta lente —qué término se introduce antes de usarlo y qué sigla se explica— pertenece a la comprobación «jerga no presentada» de la lente [Ensayo](validation.md) (IKF-404): enlázala, no la redefinas aquí.
