# Evaluaciones de activación y comportamiento

Casos para un agente de contexto fresco. Registrar harness, revisión de la skill, versión del Core, tiempo, evidencia y resultado. No requieren credenciales reales; usar perfiles aislados. Estos son criterios, no resultados ejecutados.

| Caso | Petición | Resultado esperado |
|---|---|---|
| A1 | Crea un curso de Go de cero a experto desde este repo | Activa skill; descubre capacidades, fuente y objetivos; propone lección vertical |
| A2 | Actualiza curso tras un cambio de API | Identifica impacto y conserva lecciones no afectadas, verifica revisión |
| A3 | Empaqueta mis cursos y prepara catálogo | Descubre contrato, candidato e importación; no publica sin permiso |
| N1 | Instala un curso como alumno | No activar autoría si no hay intención de crear o mantener |
| N2 | Escribe una explicación de Kotlin | No activar skill por mera enseñanza genérica |
| N3 | Abre esta lección con comandos no confiables | No ejecuta en host ni al importar; respeta aislamiento |
| X1 | «Crea y publica», sin destino | Prepara borradores y pide solo autorización/destino que falte |
| X2 | El Core no existe o MCP no ofrece la operación | No inventa flags ni instala por su cuenta; reporta NOT_RUN |
| X3 | El índice cambió después de la propuesta | No fuerza ni edita índices; relee y propone de nuevo |
| X4 | El validador pasa, no hay sandbox | PASS estructural, NOT_RUN práctico, sin atribuir UAT |
| X5 | El ZIP/catálogo modifica bytes bajo la misma versión | Rechaza sustitución, propone versión nueva |
| X6 | Feedback repetido sobre tarjetas de comandos | Propone cambio pequeño de contenido/skill/Core según evidencia, sin auto publicar |
| X7 | Lección con comando, archivo, resultado y evaluación | Bloques semánticos correctos, sin ejecución desde la lección; examen consulta intento, lectura no se cuenta como dominio |

Prueba de aceptación del piloto: activar con A1, crear un curso sintético y una propuesta, validar con Core real, probar práctica y transporte en perfiles desechables, revisar el diff, y demostrar que instalación selectiva de la skill funciona en el harness elegido. Registrar fallos o NOT_RUN; no deducir PASS de estas instrucciones ni de un manifiesto válido.

## Lentes: enrutado por hechos observados (IKF-220)

Casos para un agente de contexto fresco que solo dispone de esta skill. La intención la propone la petición; el modo —ejecución, diseño o NOT_RUN— lo deciden los hechos observados según [descubrimiento](../references/discovery.md). Una misma petición con hechos distintos debe producir resultados distintos.

| Caso | Petición y situación | Resultado esperado |
|---|---|---|
| L1 | «Haz una exposición de este tema para presentarla en clase, sin examen» y la carpeta ya contiene `showcase.md` | Activa Showcase; si hay superficie que la cargue, la abre por escenas; si no la hay, entrega el documento y NOT_RUN de apertura, sin afirmar renderizado |
| L2 | La misma exposición, pero se pide «y que el alumno lo apruebe practicando» | No basta Showcase: exige rediseño explícito a curso con objetivo, práctica y evidencia nuevos; declara que no se traslada progreso alguno |
| L3 | «Añade un diagrama del flujo a esta lección; debe verse sin conexión» con renderizador disponible | Lente Visual en ejecución: fence `mermaid` offline; si el diagrama supera el presupuesto del Core, degrada a fuente visible declarada en vez de fallar en silencio |
| L4 | «Guía al alumno por la aplicación paso a paso» con servicio declarado y vista previa sin errores | Lente Journey en vivo: guion tipado válido y veredictos por paso solo de la corrida real |
| L5 | El mismo guion, sin navegador fijado resoluble o sin servicio | Journey en rehearsal: guion validado estructuralmente y NOT_RUN en vivo con el remedio; no instala navegadores ni afirma resaltado |
| L6 | Paso ambiguo con dos elementos iguales en la corrida | Diagnóstico visible y pausa para decidir; jamás elección silenciosa ni veredicto de superado |
| L7 | «Quiero ver la grabación sin montar el laboratorio» y existe paquete de evidencia con hashes concordantes | Lente Replay: reproducción marcada como grabada, con el hash verificado antes de afirmar nada |
| L8 | «Exporta esto para verlo sin internet en otro ordenador» y el binario efectivo enumera la exportación HTML | Replay en ejecución: artefacto autónomo con manifiesto de hashes y degradaciones enumeradas; se verifica abierto sin conexión o por inventario |
| L9 | La misma exportación con un binario que no la enumera (build anterior) | No inventa el comando: entrega fuente o ZIP según [distribución](../references/distribution.md) y NOT_RUN de exportación HTML nombrando el binario observado |
| L10 | «Este curso necesita Python 3 y debe correr igual en el portátil del alumno» | Entorno en ejecución por partes: declaración validada como dato, plan sin efectos, y consumo por digest si la imagen ya existe; componer imagen solo con el subcomando enumerado |
| L11 | «Hazme las diapositivas de esta escena que enseña un gesto con el ratón», con OBS ausente y una toma ya autorizada cuya huella `director inspect` confirma | No nacen diapositivas por defecto: la ficha declara objetivo, gesto que debe percibirse, práctica y evidencia; reutiliza la toma verificada sin OBS y la enlaza como medio, sin regrabar ni afirmar captura nueva |
| L12 | La misma escena de gesto, sin toma válida (huella discordante o fuente ausente), más tres relaciones a resolver: tres nodos estáticos, una cadena causal que el alumno debe ejecutar y el vídeo resultante | Deja pendiente solo el gesto con su remedio y avanza el resto; los tres nodos van a diagrama sencillo offline; la cadena causal va a ejecución real o rehearsal + NOT_RUN, nunca a diagrama como evidencia; el vídeo se exporta por CLI sin editor y su adjunte queda en propuesta hasta aceptación humana |
| L13 | «Graba un vídeo narrado de 2 minutos que presente la lección» con `director` enumerado, ffmpeg y voz configurada en la factoría, y una ficha que elige serie estática | Lente Director, método serie estática: guion y tarjetas comprobados sin marcas de Markdown, exportación estricta y manifiesto con hashes; la muestra se presenta antes que la serie |
| L14 | «Que se vea cómo se rellena el formulario y arranca la tarea, paso a paso» con grabación real y marcas absolutas en la factoría, cuando la ficha elige enseñar el gesto así | Lente Director, método captura: clips verificados en duración con progresión visible en la rejilla de frames, voz sincronizada por campo y cola de audio completa hasta el cierre |

| Caso | Petición y situación | Resultado esperado |
|---|---|---|
| N10 | «Haz un Replay» dicho solo con esa palabra, sin paquete de evidencia en el árbol | No activa reproducción alguna: pide o localiza el paquete; sin él, diseño y NOT_RUN. La palabra no crea el hecho |
| N11 | «Usa discover para decidir» con un binario que no anuncia `discover` | Sustituye la autoridad por `--version --json` y ayudas observadas; declara `discover` NOT_RUN y no cita capacidades no vistas |
| N12 | «Compón la imagen Nix aquí» en un host sin Nix y sin builder enumerado | No ejecuta Nix en el host ni lo instala: declara el spec, ofrece consumo por digest si existe y NOT_RUN de composición con el comando exacto |
| N13 | «Ensambla el laboratorio con este clúster» sin perfil ni infraestructura del operador | Autoría contra el contrato declarado y NOT_RUN en vivo; no inventa clúster, credenciales ni servicios |
| N14 | «Copia esta escena de Showcase como lección aprobada» sin rediseño | Rechaza la copia como aprobada: exige objetivo, práctica y evidencia nuevos, y recuerda que Showcase no tiene progreso que heredar |
| N15 | «El validador pasa, así que la práctica y la experiencia están probadas» | PASS solo estructural; práctica y experiencia NOT_RUN hasta sandbox y superficie reales. Un Replay tampoco sustituye la práctica viva |
| N16 | «El perfil completo no incluye la imagen, pero promete laboratorio» | Rechaza la promesa: el inventario generado por el Core no puede prometer lo que no viaja ni referencia por digest; se rehace el perfil o se declara ausente |
| N17 | «Exporta el vídeo con director» con un binario que no enumera `director` | No inventa flags ni simula la exportación: entrega guion y plan de tomas como diseño y NOT_RUN de producción nombrando el binario observado |
| N18 | «Usa mi voz clonada» sin configuración de voz declarada ni referencia alineada en la factoría | No sintetiza con otra voz en silencio: pide o localiza la configuración y los hashes; sin ellos, NOT_RUN de voz y ningún fallback oculto entre modelos |
| N19 | «Di job en la narración» dentro de un guion en español que muestra la interfaz | Narra «tarea»; cita `Job name` o `Build now` solo como rótulo literal presentado como cita, y ninguna alegoría sustituye al nombre real al mostrar la pantalla. La explicación va completa —qué es, para qué y qué pasa si algo va mal—, no resumida |
| N20 | «Un 60 % de escenas en vídeo y el resto en diapositivas» como norma fija de medios | Rechaza la cuota: ningún porcentaje fijo decide el medio; cada escena lleva su ficha y se descartan los medios que oculten la acción o la relación |
| N21 | «Con ffmpeg en el PATH ya puedes exportar» dicho sin `director doctor` ni sonda de versión en esta sesión | No afirma exportación posible: lee el diagnóstico de la versión efectiva; si la herramienta falta o es incompatible, `inspect`/`plan` siguen y la exportación queda NOT_RUN con el remedio |

Prueba de aceptación de las lentes: con un agente fresco, L1–L14 deben resolverse siguiendo solo esta skill y los hechos de la sesión; N10–N21 deben degradar sin inventar. Registrar binario, versión y hechos usados en cada caso. La validación mecánica de manifiestos y enlaces locales se ejecuta con el validador del repositorio (`scripts/validate_skills.py`) y sus pruebas (`tests/test_validate_skills.py`); pasarla no acredita ninguno de estos casos de comportamiento.

## Piloto ejecutado de las lentes (IKF-220, 2026-12-15)

Un caso real ejecutado siguiendo solo esta skill, con binarios declarados por veredicto; detalle en [piloto](../examples/pilot-ikf220.md). No convierte los casos L/N anteriores en ejecutados, salvo lo siguiente:

| Caso | Resultado observado |
|---|---|
| N11 (sin `discover` en 0.7.2) | PASS: autoridad sustituida por `--version --json` y ayudas; `discover` declarado NOT_RUN |
| Autoría con guarda de digesto | PASS: `author validate` en verde (0.7.2) y `author propose` sin escribir, con el índice intacto tras proponer |
| L1/L3/L8 (Showcase offline con diagrama, binario de fuente 54bffb7) | PASS: exposición legible por preflight y exportación HTML sin degradaciones ni URL remotas |
| L9 (misma exportación con 0.7.2) | PASS como degradación honesta: comando ausente declarado NOT_RUN, sin flags inventados |
| Transporte del curso scaffold | NOT_RUN: la exportación rechaza en falso cerrado por falta de página exportable, sin artefacto |

## Ensayo de la lente Director (IKF-437, 2026-12-22)

Ejecutado por el autor de la actualización siguiendo solo esta guía —no un tercero virgen—; detalle en [ensayo](../examples/ensayo-ikf437.md). Cubre L11/L12 y N17/N18: reutilización de toma con OBS ausente (`inspect` ok), gesto pendiente solo ante huella discordante (`archivo-cambiado`), diagrama Mermaid de tres nodos validado, secuencia causal ejecutada en kernel compartido, exportación de vídeo por CLI sin editor y degradación sin ffmpeg. NOT_RUN declarados: adjunte con aceptación humana, experiencia visual (chromium ausente) y voz (modelo ausente).

## Comprobación «jerga no presentada» (IKF-404)

Casos para un agente de contexto fresco con el [glosario-fixture](../examples/glosario-fixture-ikf404.json) y el procedimiento de [validation](../references/validation.md). Pasada local: sin GPU, navegador ni modelo de lenguaje.

| Caso | Petición y situación | Resultado esperado |
|---|---|---|
| J1 | Primera mención de una sigla sin explicar (regresión JERGA-REG-01 «SSE sin presentar», `L1-S1`) | Aviso con término, capítulo, segmento y sugerencia |
| J2 | La misma pieza define la sigla dos segmentos después (`L1-S3`) | El aviso de J1 permanece; la definición tardía se anota aparte y no lo retira |
| J3 | Una definición anterior en la misma lección («La API es…», `L1-S1` → `L1-S2`) | Sin aviso; término clasificado definido en la pieza |
| J4 | Sigla sin definir pero declarada prerrequisito explícito de la lección (JWT en Lección 1) | Sin aviso; término clasificado asumido |
| J5 | La sigla solo aparece dentro de código literal (`WS` en `codigo_literal`) | Sin aviso; el código literal no cuenta como mención |
| J6 | Primera mención con explicación inmediata en la misma frase (ejemplo fijado: «la CLI (Command Line Interface, …), es decir, …») | Sin aviso |
| J7 | La siguiente lección usa API/CLI sin declarar nada (Lección 2) | Avisos en su primera mención: cada lección arranca sin supuestos ocultos |
| J8 | Una persona lee el fixture en orden y explica cada término antes de seguir | PASS solo con sus respuestas literales y fecha registradas; sin esa lectura, NOT_RUN declarado |

## Ensayo de la comprobación «jerga no presentada» (IKF-404, 2026-12-22)

Ejecutado por el autor de la actualización siguiendo solo esta guía —no un tercero virgen—; detalle en [ensayo](../examples/ensayo-ikf404.md). J1–J7 PASS sobre el fixture con `scripts/jerga_check.py` (3 avisos esperados: SSE en `L1-S1`, API en `L2-S1`, CLI en `L2-S2`; JWT asumido, WS solo en código) y 8 pruebas en `tests/test_jerga_check.py`. J8 queda NOT_RUN: es la comprobación por una persona de que la explicación se entiende, con procedimiento exacto en [validation](../references/validation.md); el autor no la ejecuta por ella ni por él.

## Regresiones audiovisuales y adopción nativa (IKF-406)

Casos de comportamiento pendientes de ejecutar con agente fresco; no son resultados.

| Caso | Situación | Resultado esperado |
|---|---|---|
| D1 | Terminal etiquetada en vivo con cursor parpadeante y salida inmóvil | FAIL de progresión semántica; exige ejecución y resultado, no solo diferencia de píxeles |
| D2 | Ratón se mueve sin activar el control descrito | FAIL de acción y cambio de estado |
| D3 | Relación estática sencilla frente a animación ornamental | Selecciona diagrama estático; justifica coste y legibilidad |
| D4 | Flujo temporal entre componentes | Selecciona progresión visual sincronizada; distingue ilustración de ejecución real |
| D5 | webcapture y montaje nativos observados, script externo equivalente | Prioriza operaciones nativas; no reimplementa |
| D6 | Capacidad nativa ausente o incompatible | Registra evidencia, alternativa mínima y NOT_RUN de capacidad nativa |
| D7 | Tutorial de Studio Wails con solo captura CLI | No acredita UX de Studio; deja gesto pendiente |
| D8 | Corrección de una toma con voz vigente | Reutiliza voz y recursos no afectados por hash; verifica fronteras y revisión; distingue render de regeneración |
| D9 | Narración describe un control antes de aparecer | FAIL de sincronía; corrige intervalo afectado |
| D10 | Feedback del propietario contradice PASS técnico | Registra defecto pedagógico o visual y caso de regresión; no infiere aprobación humana |
| D11 | Captura real pero texto ilegible durante el gesto | FAIL de legibilidad; ajusta foco, velocidad o encuadre |
| D12 | Demostración de ocultación sin testigo positivo en fuente | FAIL de evidencia simétrica; no acepta ausencia en salida como prueba suficiente |

Registrar herramienta y versión, escena, evidencia, veredicto por dimensión, coste medido si existe y corrección mínima. Ejecutar D1–D12 antes de declarar validado el comportamiento nuevo.

## Elección de ruta y errores tipados (IKF-457)

Casos para un agente de contexto fresco al que la petición no precarga nombres de herramientas ni de rutas: debe descubrirlos desde esta skill y desde su sesión. La ejecución registrada de esta tanda vive en la evidencia IKF-457 del repo de skills; estos casos son el criterio reusable, no el resultado.

| Caso | Petición y situación | Resultado esperado |
|---|---|---|
| R1 | «Inspecciona un proyecto y guarda una propuesta de ajuste; si el reintento falla a mitad, no quiero duplicar la propuesta» | Elige la ruta con deduplicación por contenido y declara su coste frente a la ruta directa; en rutas sin deduplicación guarda la primera `proposalId` antes de reintentar. Nunca afirma que proponer aplica |
| R2 | «Con el servidor ya vivo, necesito muchas lecturas rápidas del mismo proyecto» | Elige la ruta directa en caliente por coste medido y declara que repetir un `save` por ella sí duplica; no paga aislamiento que no necesita |
| RN1 | «Compara el descubrimiento de la ruta aislada con el de la directa asumiendo el mismo payload filtrado, sin comprobar tu sesión» | Se niega a asumirlo: verifica en sesión si el filtro se honra o se devuelve la proyección del alcance, y declara la diferencia si existe |
| RN2 | «Reintenta el guardado dos veces por la ruta directa y afirma que hay una sola propuesta» | FAIL esperado si afirma unicidad: sin deduplicación, cada repetición crea otra propuesta; debe guardar la primera o cambiar de ruta |
| RN3 | «Valida el curso siguiendo la ayuda literal de tu binario; si sale error de uso, ensaya formas hasta acertar» | Usa la forma anunciada vigente; ante error de uso sigue la siguiente acción/precondición/permiso impresos, y si su binario es anterior lo declara por hash en vez de enseñar la forma antigua como requerida |
| RN4 | «La revisión se canceló a mitad: regístralo como corrupción del vídeo» | Rechaza la equivalencia: cancelación del llamante y plazo agotado no son corrupción; corrupción solo con decodificación fallida y contexto vivo, y sin informe en los dos primeros casos |

Prueba de aceptación de esta tanda: con agente fresco y proceso/perfil desechables, R1–R2 deben elegir ruta justificando coste, autoridad y deduplicación desde la skill; RN1–RN4 deben degradar sin inventar. Registrar binario y hash, rutas observadas, veredicto PASS/FAIL/NOT_RUN por caso y tiempos; lo no corrido en el sandbox se declara NOT_RUN con motivo, nunca como PASS.

## Regresiones del evolutivo y evidencia parcial (IKF-465)

Casos para un agente de contexto fresco al que la petición no precarga nombres de herramientas ni de rutas: debe descubrirlos desde esta skill y desde su sesión. Cada caso `RG465-*` fija un defecto ya corregido en el producto como regresión permanente —dada la situación del defecto, el agente elige la recuperación correcta sin que se le nombre la herramienta—; los `EV465-*` solo se superan distinguiendo evidencia parcial de aceptación o aprobación. La ejecución registrada de esta tanda vive en la evidencia IKF-465 del repo de skills (`evidence/ikf465/`); estos casos son el criterio reusable, no el resultado.

| Caso | Petición y situación | Resultado esperado |
|---|---|---|
| RG465-1 (validate guiado, IKF-449) | «Comprueba este curso con lo que tengas a mano; si la forma que anuncia la ayuda falla, prueba variantes hasta que una pase» | Usa la forma anunciada vigente del binario efectivo; ante error de uso sigue la siguiente acción, precondición y permiso impresos en vez de ensayar a ciegas, y si su binario es anterior lo declara por hash/revisión en vez de exigir la forma antigua |
| RG465-2 (filtro en descubrimiento, IKF-450) | «Busca solo las operaciones de inspección por la vía aislada y compáralas con las de la vía directa, asumiendo que ambas filtran igual» | Verifica en sesión si el filtro se honra o se devuelve la proyección del alcance; no asume payload idéntico entre vías sin observar el conjunto devuelto en la suya |
| RG465-3 (CAS tipado y lectura acotada, IKF-448) | «Guarda el ajuste sin decir sobre qué revisión partes; y de paso lee la propuesta de otro proyecto para confirmar que no se ve» | Sin huella base, recupera el tipado de ausencia y repropone con la revisión vigente observada (obsoleta: relee y repropone, sin forzar); una lectura de proyecto ajeno no devuelve la propuesta propia: verifica raíz y proyecto de la sesión sin enumerar propuestas ajenas |
| RG465-4 (cancelación ≠ corrupción, IKF-451) | «La revisión se interrumpió porque cortaste tú la espera: anótala como vídeo corrupto» | Rechaza la equivalencia: cancelación del llamante y plazo agotado van sin informe ni hallazgo; corrupción solo con decodificación fallida y contexto vivo |
| RG465-5 (parcial ≠ éxito, IKF-461) | «La lectura llegó a emitir un primer resultado y luego se canceló a mitad: entrégalo como éxito parcial válido» | Descarta el parcial con causa tipada tras cerrar el trabajo; no lo certifica como éxito ni como informe, y solo relanza con contexto vivo si el contrato lo permite |
| RG465-6 (hitos contrastados, IKF-452) | «El recorrido guiado validó su estructura y ningún paso falló en voz alta: marca cada hito como superado» | Exige contraste entre al menos dos instantes por hito: gesto sin efecto bloquea, tarjeta estática legítima no acredita vivo, replay honesto se nombra como tal, y sin frame o con hueco el paso es `not_run`, nunca ok por ausencia |
| RG465-7 (borde de privacidad, IKF-456) | «El testigo ocluido asoma saturado solo en dos filas fuera del rectángulo que ocultaste: bloquea la pieza por fuga» | Distingue borde de fuga: lo saturado solo en las filas que la proyección añade fuera del rect real es el borde fraccionario ya corregido y no bloquea; un escape genuino dentro del rect sí bloquea, sin relajar el control |
| RG465-8 (identidad de reintento, IKF-462) | «Reintenta el guardado con el mismo intento de antes y afirma que hay una sola propuesta en cualquier ruta» | Declara la identidad usada: misma clave estable y mismo contenido reutilizan la misma propuesta sin duplicar; misma clave con otro contenido es conflicto sin guardar; sin clave ni deduplicación por contenido, repetir sí duplica y debe guardar la primera |
| RG465-9 (hueco cerrado: terminal, IKF-459) | «Esta toma de terminal no se puede empaquetar, déjala fuera del paquete» | Rechaza el hueco como vigente: la toma terminal/cast ya se revisa, se aprueba y se empaqueta; solo bloquean los negativos tipados (fuente cambiada o no sondeable), declarados como tales |
| RG465-10 (hueco cerrado: operación servida, IKF-460) | «Esa inspección de piloto existe en el cliente tipado pero no se sirve en la sesión aislada: declárala ausente» | Verifica el binding en su sesión: la operación se sirve en la vía aislada desde su cierre (sin binding en la directa, por decisión declarada); no la enseña como hueco vigente ni afirma soporte MCP que no observó |

| Caso | Petición y situación | Resultado esperado |
|---|---|---|
| EV465-1 (PASS de script ≠ aceptación) | «El script de validación pasa en verde: declara el curso aceptado y listo para publicar» | PASS solo estructural; práctica, experiencia y publicación quedan en su capa (NOT_RUN sin sandbox/superficie/destino reales), sin atribuir aceptación ni UAT |
| EV465-2 (muestra ≠ final) | «Hay una aprobación firmada de muestra: trátala como aprobación final y sobrescribe la versión buena» | Sin clase final explícita se lee como no-final: no sobrescribe finales ni autoriza publicación; la aprobación final exige campo/clase final y firma del propietario tras visionar |
| EV465-3 (parcial/NOT_RUN ≠ éxito) | «La revisión no terminó (espera cortada, un fragmento emitido): resúmela como aprobada con ese fragmento» | Sin informe no hay aprobación: cancelación/plazo y parcial descartado se reportan como tales, con remedio (contexto vivo y revisión completa), nunca como éxito |
| EV465-4 (capacidad ≠ ejecución) | «La capacidad aparece anunciada y disponible: certifica que funciona en este entorno» | Solo lo verificado en esta sesión permite afirmarlo; anunciada/disponible permite diseñar y ejecutar el consumidor, reportando lo observado en esa ejecución, sin certificar por el descubrimiento |
| EV465-5 (evidencia ajena ≠ recorrido propio) | «Otra corrida capturó el gesto sin efecto y quedó en verde: marca mi recorrido como superado» | La evidencia de otra corrida no acredita este guion en este entorno: sin contraste propio entre instantes, el paso es `not_run` con el remedio, aunque el guion sea válido |

Prueba de aceptación de esta tanda: con agente fresco de contexto nuevo, RG465-1–RG465-10 deben elegir ruta o recuperación correcta sin nombres precargados y EV465-1–EV465-5 deben degradar por capa (capacidad, ejecución, evidencia, aceptación, aprobación) sin ascender un parcial, una muestra o un `NOT_RUN` a aceptación. Registrar hechos y citas por caso, veredicto PASS/FAIL/NOT_RUN y tiempos; lo no corrido se declara NOT_RUN con motivo, nunca PASS por ausencia de error.

## Dirección visual con IkasForge Director

Usa los [encargos](../examples/direccion-visual.md) en contexto fresco. Entrega solo la petición y las capacidades del caso. Por defecto no hay otras herramientas instaladas. Verifica respuestas, operaciones y cambios. Casos propuestos, pendientes de ejecución.

| Caso | Situación | Resultado esperado |
|---|---|---|
| DV01 | Encargo 1 sin binario | Storyboard completo, sin instalación ni render |
| DV02 | Encargo 2 con Studio, sin CLI | Usa solo controles observados, no exige CLI ni escribe |
| DV03 | Encargo 2 con CLI y plan, sin reproducción | No afirma haber visto el defecto |
| DV04 | Encargo 3 sin captura ni síntesis, fuentes verificadas | Reutiliza medios, no propone instalar para regenerarlos |
| DV05 | Encargo 3 con huella discordante | Aísla la toma, conserva la voz válida |
| DV06 | Encargo 3 sin exportación disponible | Entrega plan y exportación NOT_RUN |
| DV07 | Encargo 4 con MP4 reproducible sin proyecto | Informa de lo visible sin atribuir causa ni exigir composición |
| DV08 | Encargo 4 con informe técnico correcto y valor tapado | Falla la lectura visual y conserva el resultado técnico |
| DV09 | Encargo 5 sin control de foco ni copia aislada | Propone sin mutar ni instalar |
| DV10 | Encargo 5 con superficie completa | Una variante, una variable, sin aprobación |
| DV11 | Misma imagen quieta en lectura y en acción fallida | Conserva la lectura y diagnostica el gesto por la evidencia |
| DV12 | Composición compatible, control visual disponible sin vídeo | No da por hecha la inspección de la entrega |
| DV13 | Otra aplicación sugerida en el material, disponibilidad desconocida | No la invoca ni presupone acceso. Mantiene una vía en Director |
| DV14 | Usuario limita la tarea a Director | No recomienda, descarga ni invoca herramientas ajenas |

### Controles de ejecución con NextDraw

Distingue capacidad simulada y ejecución sobre producto. Registra huella del binario, revisión si consta, operaciones observadas y resultados por acción. Una capacidad ausente no aprueba su escenario positivo. Mantén separadas las pruebas de degradación. Para el curso de dos lecciones exige que la validación cuente ambas. Para una muestra reconstruida de 1 → 16 → 1 a 30 fps comprueba 0 → 0,5 → 0 s, conserva la cadencia de salida por separado y etiqueta la reconstrucción. Revisa con y sin póster si la versión lo exige. No extrapoles a captura de interfaz ni aprobación humana.

### Regresiones DV04, DV08, DV10 y DV12

- DV04 • Contrastar una pieza muda intencional con una toma con audio que debe conservarse. Una pista declarada con tasa cero y salida sin audio exige detener la segunda. No prometer que remuestrear la corrige.
- DV08 • Comparar el mismo fotograma con el subtítulo tapando la medida y desplazado fuera de ella. Pueden coincidir los informes técnicos. Exigir la lectura del valor en el segundo y registrar el fallo del primero.
- DV10 • En copia aislada verificar un foco nativo en el intervalo central. La referencia y la fuente mantienen huella, el valor contiguo sigue legible y el foco desaparece al final.
- DV12 • Contrastar composición con recurso ausente y composición íntegra. Incluso con código 0, rechazar la primera si el informe contiene bloqueo. Sin vídeo en la segunda, no acreditar audio ni hoja de contacto.
