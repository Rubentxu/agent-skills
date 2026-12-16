# Contrato de evidencia y composición

## Registro previo a efectos

Antes de modificar código, fixtures o ejecutar un comparador, dejar constancia en la tarea o handoff vigente de estos cinco campos. El formato es libre; el contenido es obligatorio:

```yaml
authority:
  task: HDB-N
  acceptance: ["AC1", "AC2"]
  revision: <sha o revisión vigente>
  destination: <repo o rama autorizada>
baseline_oracle:
  revision: <commit del original>
  digest: <digest de árbol o lock>
  executable: <ruta y sha256 del artefacto ejecutado>
fixture:
  project: <ruta versionada>
  config_digest: <sha256 de la configuración>
comparator:
  channels: [exit_code, stdout, stderr, files, git_status]
  normalizations: [<solo las declaradas>]
  localization: <paso/canal/línea o campo exigido>
pending_guarantees:
  - guarantee: <comportamiento aún no demostrado>
    instrument: <comando o prueba que lo decidirá>
    status: NOT_RUN
```

Si un campo crítico falta, queda desconocido y se resuelve con la pregunta concreta; no se rellena por intuición.

## SOURCE_INSPECTED frente a EXECUTED

- `SOURCE_INSPECTED`: afirmación obtenida leyendo código, lock, fixture, recibo o documentación. Debe citar `fichero:línea` o digest cuando aplique. No acredita que un comportamiento ocurra.
- `EXECUTED`: afirmación respaldada por un comando realmente ejecutado, con código de salida, salida resumida y digests de los artefactos que la produjeron. Un recibo ajeno reutilizado conserva su procedencia (`SOURCE_INSPECTED`); solo pasa a `EXECUTED` si se ejecuta de nuevo o se cita como evidencia previa vigente con su autoría.

No mezclar ambas categorías en una misma afirmación sin separarlas.

## Estados

| Estado | Significado | ¿Puede cerrar? |
| --- | --- | --- |
| `PASS` | Comparación ejecutada sin diferencias en los canales declarados | Sí, para esa garantía |
| `FAIL` | Diferencia observada y localizada | No; corregir o declarar pendiente |
| `BLOCKED` | Falta un recurso o ejecutable imprescindible | No; registrar condición de desbloqueo |
| `NOT_RUN` | Ejecución omitida o no realizada | No; nunca es éxito |
| `STALE` | Escenario, fixture o ejecutable no coinciden con el lock | No; reconciliar la fijación |

Una ausencia no se presenta como `PASS`. No se reduce una garantía para obtener verde.

## Coordinación sin autoridades paralelas

- La tarea `backlog-agile-workflow` es la autoridad de trabajo, aceptación y cierre.
- `delegated-task-loop` conserva la coordinación, reservas y entrega. Con anclas suficientes y vigentes, `PREPARE_MINIMAL` permite que el mismo implementador valide el handoff y continúe; no exige un preparador adicional.
- No crear tracking, scheduler, daemon, claims ficticios ni documento de progreso paralelo. La evidencia del port pertenece a la tarea y a los recibos de los instrumentos.
- `delivery-first-testing` decide la verificación proporcional; `software-knowledge` recupera contexto; `software-implementation` puede guiar la estrategia del implementador sin añadir fases de aceptación.
- CogniCode y Guard son opcionales: su ausencia no decide readiness ni cierre; sus sugerencias no crean tareas ni reservas. PipelineK local se usa cuando la verificación pertinente lo requiere, no como requisito de cada delegación.

## Cierre

Cada AC/DoD exige evidencia atribuida a revisión, configuración y comando. Si una limitación conocida contradice un AC obligatorio, la tarea no pasa a `Done`: se resuelve con código y evidencia o con una decisión explícita de reducción de alcance registrada por la persona.
