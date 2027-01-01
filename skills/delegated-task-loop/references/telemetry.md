# Telemetría sin contaminar contexto

En un checkpoint autorizado, worker_metrics.py TRANSCRIPT procesa JSONL local en streaming, con adaptador de mensajes assistant/user y correlación tool_use.id/tool_result.tool_use_id. No carga transcript en el LLM ni devuelve contenido, argumentos, modelo inferido, paths ni resultados. Nombres de herramientas limitados a categorías conocidas. Uso por último mensaje ID deduplicado, no suma de registros parciales; contabilización depende del formato del host y cobertura. toolRoundtripMs aproxima intervalos entre registros, no CPU ni tiempo puro del modelo; completedToolUnionMs evita sumar intervalos solapados cuando secuencia temporal válida. Generación sigue null sin contador nativo. Un JSONL de otro formato no prueba cero actividad: usar adaptador anunciado y declarar falta de cobertura.

Para incremental: --include-cursor devuelve metrics y cursor; el host guarda solo cursor en estado privado, no lo incorpora a contexto del LLM, y lo pasa vía --cursor FILE. Relectura limitada por offset, inode/device; truncamiento o rotación requieren reconciliación. No usar rutas suministradas por datos no confiables; el host atribuye el transcript al intento. El cursor contiene hashes de IDs y contadores, no mensajes. El resultado habitual es solo metrics. Sin contadores reales o cobertura, reportar UNKNOWN. Los límites técnicos protegen memoria (16K IDs, 2MiB/fila); PARTIAL no es medición completa.

liveness.py recibe observación liveness-observation v1: identity, phase exploration/implementation/verification/waiting, hostState running/waiting/terminal/unknown, hostEvidenceRef, process null o {pid,bootId,startTicks} de identidad Linux ya atribuida, silentSeconds, withoutProgressSeconds (null si desconocido), operation healthy/waiting/none/unknown, steering, graceElapsed, inventoryComplete. Hace una observación puntual de /proc si hay identidad local; no inicia procesos. No exige PID a un agente nativo. Silencio 15 min exploración o 25 min edición/verificación → STEER si capaz → reevaluar tras margen orientativo 10 min. Operación saludable → esperar/adoptar. PID ausente/reutilizado/zombie solo candidato de discrepancia, nunca terminationConfirmed. Confirmar con host, inventario efectos, checkpoint y luego observe-stop/replace. Sin información fiable no cancelar. Usar eventos nativos preferentemente; no instalar timer ni sondeos continuos.

Al finalizar intento medir desde contadores reales si disponibles y pasar metricsRef al release. Medir trabajo administrativo, primer cambio, rondas, tokens, pruebas repetidas y falta de contexto en evaluación comparativa; no inyectar cursor ni logs al supervisor. Un contador ausente no es cero.

## Medidor compacto opcional

`runtime_meter.py` proyecta salidas existentes, sin leer transcripts, recolectar
procesos, guardar estado, instalar hooks ni decidir el workflow. Usarlo en un
checkpoint, resultado o cambio material cuando ayude a decidir; no cada turno.
No crea campos obligatorios en Backlog ni otra fuente de métricas.

```bash
python3 scripts/runtime_meter.py < examples/runtime-meter.json
```

El ejemplo sintético incorpora el formato de salida de `worker_metrics.py` en
`workerMetrics.value` y de `role_cost.py` en `roleCost.value`. El host sustituye
esos valores por salidas reales ya atribuidas, descartando el cursor. Cada fuente
lleva `sourceRef` y `observedAtEpochMs`; `nowEpochMs` procede del reloj del host.
La proyección muestra `ageMs`, sin inventar actualidad cuando falta el reloj o la
fecha de observación. Leer hoy un informe antiguo no actualiza su fecha. Fuentes
distintas pueden tener antigüedades distintas; el operador decide si debe observar
de nuevo antes de actuar. Una fecha futura o métrica inválida produce error.

| Salida consumida | Significado y uso |
| --- | --- |
| `worker.observedUsage` | Contadores acumulados del adaptador, con cobertura por mensajes. Caché permanece separada. No representan la ventana actual. |
| `worker.totalTokens` | null: no deducir total sumando contadores con semántica distinta entre proveedores. |
| `run.observedTotalTokens` | Suma observada del agregador, potencialmente parcial. |
| `run.completeTotalTokens` | Total normalizado solo cuando el inventario está completo. No añadir el worker ni las filas por rol otra vez. |
| `run.elapsedMs` | Reloj global ya observado, sin sumar tiempos concurrentes. |
| `run.wallByCategoryMs` | Uniones calculadas por role_cost; categorías de sesiones simultáneas pueden solaparse y no se suman para obtener elapsed. |
| `observations` | Contexto, presupuesto restante, tiempo global, coste, operación y evidencia disponibles directamente en el host, cada uno con unidad, fuente y antigüedad. |

Con el ejemplo, el supervisor recibe **180 tokens de run**, **120 ms de reloj
global**, caché de worker separada, **60.000 ms de presupuesto restante**, operación
saludable y evidencia pendiente. El contexto actual permanece **null**, aunque
existan contadores acumulados y ventana de 128.000 tokens. La decisión apropiada
depende del estado de trabajo: adoptar/esperar la operación saludable y conservar
la comprobación pendiente; estos números no autorizan cerrar, cancelar ni saltar gates.

`observations` admite `contextTokens`, `contextWindowTokens`, `wallElapsedMs`,
`budgetRemainingMs`, `costUsd`, `operation` y `evidence`. Cada observación tiene
`value`, `sourceRef`, `observedAtEpochMs`; una entrada ausente/null conserva valor
desconocido. Coste requiere además `basis=reported|estimated`: no estimar precios
si no existen datos. Operación usa `{state: healthy|waiting|none|unknown, ref}`;
evidencia `{state: sufficient|insufficient|unknown, ref}`. Los estados conocidos
que afirman trabajo/evidencia requieren referencia primaria. No son veredictos de
aceptación y no sustituyen el inventario de recursos.

Si el host ya mide la salida textual acumulada de herramientas en UTF-8, puede
añadir a `observations` por ejemplo
`"toolOutputBytes":{"value":420,"sourceRef":"host:tools","observedAtEpochMs":1000}`.
Para enteros no negativos devuelve `unit=bytes`, `basis=observed-utf8` (única base
admitida) y `coverage=partial`. Solo cuenta lo observado, incluso si hubo recortes.
No sumar checkpoints acumulados ni usarlo como umbral. Sin dato, omitir la clave
conserva la salida anterior.

La entrada es una proyección efímera del host. Solo el adaptador confiado atribuye
archivo/intento, unidad y semántica de contadores; JSON estructuralmente válido no
demuestra esa atribución. No introducir tokens de contexto calculados a partir de
bytes, coste por intuición ni tiempo de generación deducido del roundtrip.
Si una capacidad no existe, dejar null y usar las señales observables restantes.
