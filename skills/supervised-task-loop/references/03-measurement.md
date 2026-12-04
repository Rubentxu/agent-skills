# Medición y aceptación

El informe compara snapshots del tablero, artefactos de sesión y evidencia externa atribuida. La telemetría permite diagnosticar consumo; el estado Done y una métrica favorable no acreditan el producto.

## Procedencia de los campos

| Campo | Fuente y alcance |
|---|---|
| `task_closed`, `task_started` | diff de snapshots Backlog; filtrar tarea fijada en concurrencia |
| `duration_s`, `session_id`, coste y usage agregado | `session.json`; conservar ausencia cuando no se exponga |
| `files_changed`, `lines_changed`, `code_changed` | PR atribuido a la tarea o Git local según disponibilidad |
| `handoff_updated` | cambio observado de la marca del documento de continuidad |
| `read_calls`, `bash_read_calls`, `read_ratio` | categorías heurísticas de llamadas en transcript |
| `poll_calls`, `sleep_calls` | patrones de espera repetida y pausas, respectivamente |
| `input_tokens_max` | máximo de entrada de una petición con esquema de usage declarado |
| `cache_read_input_tokens_max` | máximo del contador de entrada cacheada observado, separado del total |
| `usage_measurement` | esquema, base de medida y cobertura de registros |
| `sessionVerdict`, `verdict` | continuidad operativa y aceptación técnica, por separado |

Un PR ajeno no cuenta para la tarea; un `main` local desfasado no invalida por sí solo evidencia del PR correcto. Nunca inferir autoría a partir de una ventana temporal solamente.

## Usage por contrato explícito

El operador configura `AGENT_USAGE_SCHEMA` después de observar el contrato del proveedor/adaptador. El runtime fija `usageSchema` en `launch-intent.json`; al recuperar usa ese valor, no el entorno actual. Un intento anterior sin ese dato se mide como `unknown`. Para analizar artefactos explícitos, el informe admite `--usage-schema`.

| Esquema | Entrada de una petición | Caché leída |
|---|---|---|
| `unknown` (defecto) | `null`, incluso si existe `input_tokens` | campo literal `cache_read_input_tokens` si es válido |
| `anthropic-messages` | suma de `input_tokens`, `cache_read_input_tokens` y `cache_creation_input_tokens`, solo si están los tres | `cache_read_input_tokens` |
| `openai-responses` | `input_tokens`; ya incluye entrada cacheada | `input_tokens_details.cached_tokens` si existe |
| `openai-chat` | `prompt_tokens`; ya incluye entrada cacheada | `prompt_tokens_details.cached_tokens` si existe |

No sumar los detalles de caché al total OpenAI ni volver a sumar desgloses de creación de caché de Anthropic. No inferir el esquema por nombre de modelo, ejecutable o presencia de una clave. Los perfiles de un CLI pueden usar gateways con contabilidad diferente. Estos adaptadores interpretan usage dentro de registros assistant/message del transcript del driver; no son parsers universales de transcripts nativos de esos proveedores.

Contadores inválidos, ausentes o esquemas desconocidos no producen cero. Un cero explícito válido sí es una observación. En Anthropic, faltar un contador impide calcular el total. En OpenAI, faltar el detalle de caché no impide usar el total reportado. Un detalle de caché mayor que el total se rechaza.

`usage_measurement.schema_version=1` declara `basis=request-input-tokens`. `OBSERVED` significa que todos los registros assistant leídos aportaron entrada interpretable; `PARTIAL` indica huecos o filas inválidas; `UNKNOWN` indica que no se pudo interpretar ningún total. Los registros repetidos no se suman: la métrica es un máximo observado. Con cobertura parcial, ese máximo no acredita el pico completo de la sesión. No es el tamaño de toda la ventana disponible ni incluye salida generada, razonamiento oculto o memoria no expuesta.

### Compatibilidad

Se conserva `context_tokens_max` como alias nullable de `input_tokens_max`. Antes era el máximo de `cache_read_input_tokens`, presentado incorrectamente como contexto completo. La presencia de `usage_measurement` distingue la semántica nueva; los informes anteriores permanecen inmutables y no se comparan como si midieran lo mismo. La versión exterior de informe sigue en 2: no cambia el contrato de aceptación. Consumidores deben tolerar `null` y consultar cobertura. No repetir ejecuciones ni reescribir informes aceptados para migrar una métrica.

## Diagnóstico sin premiar herramientas

`read_ratio = Read / (Read + Bash que lee código)` describe llamadas, no bytes, tokens, relevancia, calidad ni coste. Un valor mayor no es universalmente mejor. `regression_guard` conserva sus claves históricas para consumidores, pero ahora declara `diagnostic_only=true`; no decide PASS ni bloquea entrega.

Un bucle con espera se clasifica como sondeo; un `sleep` aislado no. La detección por forma no demuestra que un bucle interno genere contexto del LLM: una espera nativa o silenciosa puede ser adecuada. Investigar repetición de consultas del modelo sin evidencia nueva, no prohibir shell por su nombre. Comparar tiempo hasta resultado aceptado, consumo observado, lecturas redundantes y trabajo perdido bajo condiciones equivalentes.

Los ratios y recuentos del piloto histórico de noviembre solo describen aquel host. Las cifras históricas llamadas contexto no prueban contexto total mediante el antiguo contador de caché; no usarlas como garantía portable ni como umbral universal.

## Veredicto y reanudación

`PASS` exige sesión correcta, cierre atribuible y observación técnica externa completa. Un handoff pendiente afecta a continuidad; no prueba un defecto del producto. `FAIL`, `BLOCKED` y `NOT_RUN` conservan sus significados operativos. Sin observación de aceptación, un cierre administrativo es `NOT_RUN`; el host debe aportar evidencia real, no el worker. [Contrato de aceptación](delivery-observation.md).

El informe es reproducible desde artefactos y esquema fijados. Si ya existe un informe válido, reutilizarlo. Si la sesión terminó sin informe, medir la sesión existente; si quedó incompleta, reconciliar antes de repetir. No contar trabajo ajeno, ocultar intentos fallidos ni transformar desconocimiento en éxito.
