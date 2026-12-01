# Coordinación de varios agentes — frontera, claims y ámbitos

**Intents:** `coordinate-work`, `schedule-work`, `claim-task`. [Volver al navegador](../navigation.md).

## Autoridad y capacidades

- Backlog.md sigue siendo la **única autoridad** de tareas, estados, dependencias, decisiones y eventos de coordinación. No crear otro tracker ni copiar el Backlog al checkout de código. Resolver primero el Home Repo mediante `software-knowledge` si está disponible.
- `isReady` demuestra **solo dependencias**; no que la tarea esté libre. Consultar `task view --json` y comentarios de todas las tareas antes del claim. Los `coord:*` son **índices visuales**, nunca locks.
- El protocolo v1 codifica eventos `COORDINATION_EVENT_V1 {...}` en **comentarios nativos** de la tarea; `--add-label` y `--remove-label` solo proyectan el estado. Un evento confirmado en la autoridad Git compartida reemplaza la hipótesis local.
- Un **scope** es `repo://...`, `api://...`, `k8s://...`, `test://...` o `service://...`; reservar el conjunto de efectos realmente compartidos, no solo los archivos obvios. `*` cubre subárboles. Sin evidencia de los ámbitos, no conceder escritura paralela.
- Sin un **único** Git remoto/rama compartida (o coordinador equivalente), no declarar exclusividad entre clones. El adaptador Git usa push de avance rápido sin `--force`, con los cambios de la tarea escritos mediante la CLI de Backlog. Es cooperación, no un mecanismo de autenticación: proteger la rama autoritativa y las rutas de publicación.

## Navegación mínima

1. `backlog instructions overview`, `backlog task list --json` sin paginar, y `task view --json` para candidatos y ámbitos activos. Si el Home Repo no está identificado, navegar a discovery; no inicializar automáticamente.
2. Con observaciones completas, `scripts/multi_agent_scheduler.py snapshot.json` propone lotes por prioridad de producto, desbloqueos inmediatos, profundidad y compatibilidad de skills/recursos. **No** inicia workers ni guarda estado.
3. Leer `_links` del planificador, comprobar recursos y utilizar `scripts/multi_agent_cli.py claim --remote ... --task ... --actor ... --claim-id ... --harness ... --lease-until ... --resource repo://...`. Sin `CONFIRMED`, no modificar recursos compartidos.
4. Volver a validar claim/generación antes de publicar, desplegar o cerrar; la integración debe imponer la misma regla en una frontera que el worker no pueda omitir. Un agente externo que no cumple el protocolo invalida la garantía.
5. Antes de publicar, el trabajador cooperativo invoca `multi_agent_cli.py verify --remote ... --task ... --actor ... --claim-id ... --generation ...`; si pierde la generación, detiene escrituras. Es una comprobación puntual; el destino de publicación necesita validar de nuevo para cerrar la ventana TOCTOU. Para columnas personalizadas indicar `--claimable-status` y `--working-status` al adquirir; `release/recover` restaura el estado original registrado en el claim, salvo cambios externos que exigen conciliación. `--resource` es obligatorio; `--event-id` estable permite reintentos idempotentes tras un push de resultado incierto.
6. En cada checkpoint, renovar lease **sin** falsear progreso; registrar progreso `PROGRESS` solo con evidencia; cesión con el flujo de [yield-negotiation](yield-negotiation.md); recuperación tras bloqueo con [stalled-work-recovery](stalled-work-recovery.md).

**Atención:** el adaptador Git v1 usa un clon efímero de la autoridad por operación, por lo que prioriza corrección sobre rendimiento y no reemplaza un backend de claims transaccionales de Backlog.md. Los timestamps locales no prueban parada; el remote de Git tampoco ofrece aislamiento para efectos externos. No publicar tokens, paths privados o credenciales en comentarios.

## HATEOAS: seguir solo enlaces relevantes

- `select-ready` → [dependency-management](dependency-management.md) y [technical-readiness](technical-readiness.md).
- `claim` → esta lente + `scripts/multi_agent_cli.py`.
- `yield` → [yield-negotiation](yield-negotiation.md).
- `recover` → [stalled-work-recovery](stalled-work-recovery.md).
- `delegate` → `delegated-task-loop` **solo si** figura en `available_skills`; el router ajeno sigue siendo dueño de su journal y relay.
- `supervise` → `supervised-task-loop` **solo si** está instalada y dispone de una señal/host observados.
- `observe-harness` → [bridge de eventos](../harness-interop.md), sin lectura de transcripciones ni liberación automática.
- `protect-publication` → [gate del destino](../harness-interop.md); `verify` es solo preflight.
- `verify` → [verification](verification.md) y `delivery-first-testing` si disponible.

**Nunca** confundir el claim de Git con un permiso del host ni suprimir gates de seguridad funcional del proyecto.

## Entrega recuperable e integración coordinada
El mismo protocolo de comentarios v1 añade DELIVER, ADOPT, COMPLETE. Actualizar todas las instancias cooperativas antes de usar estos eventos; versiones antiguas los rechazan. Al claim se fija el digest semántico del task-view completo cuando está disponible. DELIVER requiere candidato Git preservado (repository, baseCommit, candidateCommit, candidateRef, targetRef, scope, contractDigest), inventario clear y evidencia; pasa a AWAITING_INTEGRATION sin liberar el código ni marcar Done. ADOPT reserva ámbitos de integración con nueva generación; release/recover conserva el candidato. COMPLETE usa una observación independiente, el target remoto efectivo, ancestro candidato y AC/DoD completos para cambiar la columna y liquidar claim en el mismo CAS Home. Los comandos exigen --generation. Preparar --candidate-file y --assessment-file mediante observaciones existentes; no asumir que una proyección autentica al revisor. Ver [integration workflow](integration-workflow.md). Los candidatos no ocupan un slot de escritura; no borrar la última ref. La publicación sigue siendo responsabilidad autorizada de Git y su gate de destino.

## Routing del workflow sin otra autoridad

El scheduler proyecta workflowHint desde una etiqueta workflow:* explícita del task-view; una sola conocida propone perfil, varias o desconocidas requieren selección. No deduce riesgo de texto ni concede autorización; una tarea sin dependencias satisfechas, claim vigente o recursos compatibles sigue sin ser asignable. El supervisor de una skill de delegación puede usar ese hint para elegir ruta y pedir al especialista solo las decisiones pendientes. La etiqueta no cambia la precedencia de prioridades ni satisface AC. Registrar cambios materiales mediante CLI/CAS existente; no añadir un comentario por llamada de herramienta.

## Economía de lectura de la autoridad

El cliente conserva clone aislado y push fast-forward no forzado en cada mutación. Dos opciones deliberadamente opt-in: --shallow-authority limita la descarga al tip (solo cuando la versión de Backlog, sus hooks y la política no requieren historial); --read-jobs N (1..8, por defecto 1) paraleliza las vistas nativas de tareas en claim/adopt/triage cuando el host confirma lecturas concurrentes seguras. No se omite ninguna vista ni se confía en etiquetas para probar ausencia de propietario. En caso de fallo, diagnosticar y usar el camino completo autorizado; no relanzar una mutación de resultado indeterminado con otro eventId. No usar shallow para afirmar ancestralidad de candidatos de producto; esos repos siguen sus comprobaciones originales.

--measure añade timing al JSON, con checkoutMs, operationMs, elapsedMs medidos mediante reloj monotónico (no incluye limpieza final del clone), readJobs y shallowRequested. Comparar lecturas dry-run/triage sobre la misma autoridad y entorno antes de activar aceleradores. No inferir ahorro a partir de la configuración. Sin nueva caché compartida, sin desactivar CAS, sin modificar configuración de Backlog.

El canario existente `python3 scripts/smoke_real_backlog.py` contrasta triage secuencial y shallow/paralelo con la CLI instalada sobre dos tareas de una autoridad bare temporal; exige igualdad de la proyección y tip Git intacto. También prueba rechazo por conflicto entre tareas y claim tras liberación mediante el modo optimizado. Reporta tiempos observados sin umbral de rendimiento. Esto acredita ese recorrido y versión, no la seguridad de todas las versiones/hosts ni un ahorro general en tableros grandes. La activación en producción sigue siendo opt-in tras observar el host. No ejecutar el canario en el tablero de trabajo ni usarlo como puerta por tarea.


## Planificación por objetivo (opt-in)

El mismo `multi-agent-plan-v1` acepta `goal`:
`{mode, taskIds, terminalStatuses, unlockFirst?}`. Modos: task, milestone,
drain-backlog, unblock, release, continuous. Enumerar IDs autorizados de la
instantánea completa y columnas terminales realmente observadas; no inferir
permiso para tareas upstream. Por defecto conserva la prioridad de producto;
`unlockFirst: true` solo cuando el usuario autoriza prioridad de ejecución por
desbloqueo. No modifica prioridades. El modo es intención, no una política de
publicación. Se excluyen del dispatch los ciclos y todos sus descendientes,
manteniendo los componentes independientes; el modo anterior no cambia.

El resultado añade `flow.remaining`, `flow.actions`, `dependencyBlockers`
y `frontierDigest`. Las asignaciones conservan todas las comprobaciones de
claims, scopes, isReady y entregas pendientes. `integrationCandidates`
sigue siendo la vista global compatible; actuar solo sobre IDs autorizados.
El impacto transitivo deduplica diamantes y la profundidad no estima tiempo.
El mejor encaje prefiere menos capacidades sobrantes, no garantiza un óptimo.
`previousFrontierDigest` opcional devuelve `frontierChanged`.

`flowObservations` opcional por ID del objetivo:
`{kind, generation, contractDigest, evidenceRef, resumeWhen, operationRef?,
remainingChecks?, remainingCostMs?}`. El digest usa `multi_agent.contract_digest`
sobre el task-view completo. El host aporta evidencia primaria y generación
observada; desajuste o contrato incompleto exige reconciliación, nunca nuevo
escritor. Tipos: operation-pending (requiere operationRef), external-wait,
authority-required, artifact-unavailable, alternative-available,
remaining-verification, evidence-stale, ready-to-close, stalled, yield-needed.
No enviar secretos ni datos de logs. Una observación no autentica al productor,
no acredita PASS y no concede claims. Las observaciones apartan la tarea del
lote de nueva implementación para que se reconcilie el trabajo existente.

Acciones: RECONCILE_INTEGRATION → integración existente; RECONCILE_ACCEPTANCE /
VERIFY_REMAINING → aceptación y verificación existentes; ADOPT_OPERATION /
RECONCILE_OWNERSHIP → adopción y recuperación; REQUEST_YIELD → negociación;
RECONCILE_ALTERNATIVE → autoridad y dependencias; IMPLEMENT → claim normal;
INVESTIGATE_BLOCKER → flow-recovery; AWAIT_CONDITION / OBSERVE_OWNER → observar
y continuar trabajo compatible; ESCALATE → recuperar autorización. No
interpretar la lista como permiso para liberar scopes ni como ejecución en
orden obligatorio. Revalidar antes de cada efecto.


### Frontera causal y tareas de cierre

`rootBlockers` agrupa los bloqueos de dependencias observados hasta la
primera condición no explicada por otra espera. `blockedTargetCount`
deduplica tareas afectadas por un diamante; no demuestra que todos los
dependientes estarán listos tras resolver una sola raíz. Si la raíz queda
fuera del objetivo o no se observa, RECONCILE_DEPENDENCY pide investigar
sin reclamarla. No se inventan aristas por recursos ni se elimina el
fail-closed del claim.

Si una instrucción humana exige que una release u otra tarea se ejecute
al final, añadir `finalTaskIds` (subconjunto explícito de taskIds) al
goal. Solo se ofrecen nuevas asignaciones para esas tareas cuando no
quedan otras tareas objetivo pendientes. No añadir aristas por orden de
ejecución ni inferir esta regla del nombre de una tarea. Si ya hay
operaciones o candidatos de cierre, observar y reconciliar sin publicar
ni liberar por la proyección. Esta es una restricción de planificación;
la autorización y las precondiciones de publicación conservan su propio gate.


### Snapshot autoritativo y dependencias archivadas

`multi_agent_cli.py snapshot --remote ... --ref ...` obtiene una única revisión
Git, task-list y task-view, y consulta con la CLI los IDs directos ausentes.
Devuelve authorityRevision, taskList, details, dependencyViews,
unresolvedDependencies, authorized=false. Combinar esa salida con kind
multi-agent-plan-v1, goal, resources y agents observados; no reutilizar como
permiso. El planificador acepta vistas archivadas terminales sin reservas,
asignatarios ni candidato pendiente solo con terminalStatuses explícito.
En claim, repetir `--dependency-terminal-status` por columna terminal
observada; vuelve a consultar el padre en el clon CAS. Sin opción, sin vista,
con estado no terminal o con coordinación no resuelta, sigue fail-closed.
No inventar soporte de archivo en versiones CLI que no devuelvan la vista.


### Reservas de operación por fase (opt-in)

Después de actualizar **todas** las instancias cooperativas, el propietario
vigente puede usar `acquire-scopes` / `release-scopes` con task, actor,
claimId, generation, eventId, resource (repetible) y evidenceRef. El segundo
exige resources-clear. ACQUIRE_SCOPES y RELEASE_SCOPES son nuevos eventos
v1: clientes anteriores los rechazan (fail-closed); no activarlos en flotas
mixtas. El claim permanente de escritura sigue intacto; solo se permite
un lote temporal completo a la vez, sin hold-and-wait incremental. CAS
comprueba conflictos con todos los propietarios antes de adquirir. La
liberación debe coincidir exactamente con el lote, exige evidencia real de
cese/adopción de efectos y no libera la tarea. Quarantine conserva ambas
reservas; recover exige inventario completo. Deliver/complete/release
requieren reconciliar primero los scopes temporales. Un scope de fase es
exclusión cooperativa, no un semáforo del sistema operativo: el host/destino
debe imponerla y observar el final de cada operación antes de liberar.


### Coste restante y espera sin inanición dentro de prioridad

Opcionalmente aportar executionHints por tarea objetivo con generation,
contractDigest, evidenceRef, readyWaitMs? y remainingCostMs?. Solo
observaciones del host (no estimaciones del LLM); las obsoletas se ignoran.
Con readyWaitLimitMs explícito en goal, un candidato que ha esperado al
menos ese tiempo obtiene preferencia dentro de su prioridad de producto;
unlockFirst explícito permite variar esa precedencia. No se convierte en
SLA ni garantiza ausencia de inanición entre prioridades humanas distintas.
Entre candidatos de igual impacto y profundidad se prefiere menor coste
restante conocido; desconocido no equivale a cero. Nada modifica prioridades
del tablero ni elude restricciones, recursos o claims.


El canario real existente incluye snapshot/replan de una operación local
viva, exclusión temporal y selección independiente; tras observar el fin
del proceso, verifica cambio de frontera. También intenta la consulta
y claim de una dependencia archivada contra la versión de CLI instalada.
Un CLI que no observe la vista o readiness se registra como
NOT_RUN_NATIVE_VIEW_OR_READINESS y conserva denegación. El canario no
simula una ejecución de LLM ni mide productividad. La activación en
proyectos reales exige capacidades y políticas observadas.


La proyección de objetivo incluye goalTaskIds, goalDigest y authorityRevision
(si el snapshot aportó revisión Git completa). frontierDigest incorpora hechos
materiales de contrato, propiedad, generación, reservas, progreso y
checkpoint de tareas objetivo y sus dependencias directas. Un heartbeat
o cambio del tip sin cambio de esos hechos no dispara por sí solo otro
análisis. El digest no autoriza efectos; un contrato parcial sigue siendo
parcial y no habilita aceptación. No equiparar frontera sin cambios con
trabajo ya ejecutado: el host conserva solo la última frontera reconciliada
en su checkpoint existente.
