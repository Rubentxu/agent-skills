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
