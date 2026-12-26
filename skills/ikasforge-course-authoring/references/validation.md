# Lente Ensayo: validación proporcional

**Intención que la activa:** obtener evidencia suficiente sobre un cambio concreto, sin convertir el proceso en una batería fija. **Hechos que la habilitan:** el validador del binario efectivo sobre el artefacto real, y para la práctica, un sandbox autorizado. **Salida esperada:** cada dimensión como PASS, FAIL, NOT_RUN o N/A justificado. Cuando la versión efectiva ofrece un plan de preparación sin efectos, forma parte de este ensayo y de la lente [Entorno y laboratorio](environment.md): dice qué falta antes de ensayar, sin descargar ni arrancar nada.

No conviertas el proceso en una batería fija. Decide según el cambio y su riesgo; reutiliza evidencia vigente. Registra versión del Core, revisión de contenido y tecnología, entorno, comandos, resultado y límites.

**Etiquetas D1–D12 (origen declarado).** La numeración D1–D12 no venía etiquetada en esta skill: la introdujo el benchmark IKF-447 (hallazgo H-447-01) y esta revisión la adopta como referencia común, sin fingir otro origen. D1 es [Descubrimiento](discovery.md); D2–D10 son las dimensiones de esta lente en su orden; D11 y D12 son las producciones de terminal real grabada y de workflow/diagrama progresivo. No confundirlas con los casos de regresión audiovisual D1–D12 de IKF-406 en [skill-evals.md](../tests/skill-evals.md), que miden otra cosa.

| Dimensión | Evidencia mínima |
|---|---|
| Descubrimiento (D1) | Hechos de [descubrimiento](discovery.md) en esta sesión: versión y hash del binario, capacidades y bindings por transporte; sin hechos, modo diseño y NOT_RUN |
| Estructura (D2) | `ikasforge author validate <id> --dir <raíz> --json` o `ikasforge validate <dir> --json`; salida y código |
| Fidelidad (D3) | API y ejemplos contrastados con versión/revisión; ejecutar ejemplos representativos cuando sea posible |
| Práctica (D4) | Sandbox autorizado: estado inicial incorrecto produce FAIL con pista, respuesta correcta produce PASS; error de entorno separado. En notebook lee el `status`/`evalue` por celda, nunca solo el rc del proceso: una celda en `status:error` puede cerrar con rc 0 (IKF-447, H-447-05) |
| Experiencia (D5) | Vista previa o VS Code: código visible, navegación, editor/terminal y acciones comprensibles; UI real si se afirma UI real. Una superficie retirada (p. ej. el 410 `web_ui_sunset` del Studio web observado en IKF-447) es FAIL de esa superficie, nunca experiencia acreditada ni evidencia de otra superficie |
| No regresión (D6) | Hash/diff de lecciones previas no afectadas, revisar solo contratos y rutas modificados |
| Preparación (D7) | Plan sin efectos de la versión efectiva, si existe: dependencia presente, ausente o con remedio, sin descargar ni arrancar nada |
| Transporte (D8) | Paquete, identidad y digest; importación en perfil desechable y lectura |
| Publicación (D9) | Índice/artefactos HTTPS desde consumidor sin credenciales e instalación real; sin destino autorizado, NOT_RUN |
| Jerga no presentada (D10) | Pasada local sobre el texto antes de sintetizar: avisos con término, capítulo, segmento y sugerencia; ver [comprobación «jerga no presentada»](#comprobación-jerga-no-presentada) |
| Terminal real grabada (D11) | Sesión real grabada (asciicast/PTY) importada e inspeccionada en al menos tres instantes —inicio, cuerpo y resultado—, nunca solo la cola ni una tarjeta estática (IKF-406 aplicado en IKF-447) |
| Workflow gráfico y diagrama progresivo (D12) | Captura real de la superficie objetivo con acción, control y cambio de estado; diagrama progresivo con etapas verificadas. Sin superficie abierta, NOT_RUN con motivo, sin atribuir una captura a otra GUI |

La forma anunciada de `validate` es el contrato vigente desde IKF-449: `ikasforge validate <dir> --json` se acepta tal cual (las formas legadas `-json <dir>` se conservan por compatibilidad, no como redescubrimiento obligado). Si tu binario responde un error de uso (rc=2), ese error ya trae siguiente acción, precondición y permiso (`agent`/`read`, solo lectura): sigue lo impreso en esa sesión en vez de ensayar formas a ciegas, y si tu binario es anterior al arreglo decláralo por su hash (ver [Descubrimiento](discovery.md)) en lugar de enseñar la forma antigua como vigente.

Para un cambio audiovisual que dependa de distinguir dos estados, usa el [contraste de la escena](direccion-visual.md#contraste-de-la-escena) dentro de las dimensiones aplicables. Distingue lo medido por Director, lo observado en pantalla y lo que pudo reproducir un alumno. No transfieras el veredicto entre ellas. Mantén los controles bloqueantes de [Director](director.md).

## Recuperación ante errores tipados (referencia compacta)

Los nombres siguientes son los observados en las revisiones IKF-448/451; si tu sesión emite otros, manda tu sesión y declara la discrepancia. Nunca conviertas un error tipado en un PASS ni en un reintento a ciegas:

| Error observado | Lectura | Recuperación |
|---|---|---|
| `expect_sha_required` (CAS ausente) | Falta la revisión base observada; nada se guardó | Inspecciona, toma el `revisionSha`/SHA vigente de esa salida y repropone con él |
| `stale_revision` (CAS obsoleto, p. ej. 409) | La huella ya no es la vigente; nada se aplicó | Relee la revisión actual y repropone sobre ella; no fuerces la huella humana ni edites índices a mano |
| `reserved_to_person` / 403 `operation_not_allowed` | Operación de propietario pedida como agente | Derívala al canal humano (CLI/propietario); el agente propone, la persona aplica |
| 501 `unsupported_operation` en una vía pese a estar anunciada o en el SDK | Anunciada ≠ servida en ese transporte (IKF-448, H1: solo binding CLI) | Usa la vía que sí la sirve en tu `discover`, o declara NOT_RUN de esa vía con el motivo; no afirmes soporte por el método del SDK |
| `proposal_not_authorized` (ajena) / propuesta inexistente indistinguible | Sin vínculo raíz+proyecto, o no existe | Verifica raíz y proyecto de la sesión; no enumeres propuestas ajenas |
| 403 `broker_denied` tras revocar / 401 `unauthorized` con token falso | Sesión muerta o credencial inválida; revocada ni valida el lote | Inicia sesión nueva solo con autorización; no reutilices el token revocado |
| 429 `budget_exceeded` | Presupuesto de ejecución agotado, con el límite en el detalle | Reduce el lote o espera nueva sesión autorizada; no trocees para evadir el límite |
| Revisión cancelada por el llamante (`ErrReviewCancelled`) | Contexto cancelado: sin informe y sin hallazgo de corrupción | Relanza solo con contexto vivo y registrándolo como cancelación, nunca como defecto del artefacto |
| Revisión con plazo agotado (`ErrReviewTimeout`) | Plazo del llamante vencido: sin informe, distinto de cancelada y de corrupta | Amplía el plazo solo si el contrato lo permite y repite la revisión completa |
| Corrupción de decodificación (hallazgo bloqueo) | La decodificación falló con el contexto vivo | Trata el artefacto como corrupto: rehace la fuente/toma; no lo confundas con cancelación ni plazo (IKF-451) |
| Ejecución en `running` (estado desconocido) / replay de clave | Reejecutar duplicaría el efecto | Conserva la reserva hasta conocer el estado terminal; misma clave e identidad = mismo resultado sin reejecutar. Misma clave con otro script: error tipado de mismatch, sin ejecutar |
| Parcial emitido y luego cancelación/plazo a mitad (IKF-461) | El fragmento ya emitido no es un resultado completo; devolverlo como éxito certifica un parcial | Descarta el parcial con causa tipada tras cerrar el proceso; relanza solo con contexto vivo si el contrato lo permite. Parcial ≠ éxito, y sin informe no hay hallazgo |
| `intent_conflict` / `deduplicated=true` (IKF-462) | Misma `intent_key` con contenido distinto, o reintento idéntico ya guardado | Idéntico: reutiliza la misma `proposalId` sin duplicar. Distinto con la misma clave: no guardes nada; corrige a una clave nueva solo si es una intención nueva de verdad, declarada |

Registra cada dimensión como PASS (evidencia observada), FAIL (defecto reproducido), NOT_RUN (sin ejecución o sin infraestructura) o N/A (justificado). Un draft, mock, fixture, validador o importación no acreditan un laboratorio real. Un error de entorno no es un fallo del alumno.

**Evidencia parcial no es aceptación (IKF-465).** Aplica la taxonomía de [Descubrimiento](discovery.md) —capacidad ≠ ejecución ≠ evidencia ≠ aceptación ≠ aprobación— al cerrar cada ensayo: un PASS de script acredita solo la dimensión corrida; una muestra, un parcial descartado, un `NOT_RUN` y un «sin frame o con hueco» se reportan en su capa y nunca se agregan como aceptación. En particular, los hitos de un recorrido guiado se contrastan con la evidencia entre al menos dos instantes (IKF-452): un gesto sin efecto bloquea, una tarjeta estática legítima pasa sin acreditarse como vivo, y sin frame el veredicto es `not_run`, jamás ok por ausencia. Convertir ausencia de error en PASS, una aprobación de muestra en final o una parcial en éxito son los tres fallos que esta lente debe detectar en su propio informe antes de entregarlo.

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
