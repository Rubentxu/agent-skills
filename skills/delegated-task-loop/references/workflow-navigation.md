# Router de affordances

Entrada JSON explícita, observada por el host; no accede a Backlog, Git, al filesystem del proyecto ni al agente. No es un motor transaccional. El estado no sustituye el tablero.

Campos: schemaVersion=1; kind=delegated-loop-state; phase (discover, ready, running, verify, review, accept, learn, release, interrupted, stopped); availableSkills (nombres confirmados); capabilities (booleanos observados: fresh, background, notify, progress, steer, cancel, resume, reviewReadOnly); budgetRemaining (entero no negativo); taskId (ID o null); signal (normal, repeated-failure, stalled, budget-exhausted, context-pressure, scope-drift, question, result); ownership (unknown, clear, active, terminated); evidence (unknown, sufficient, insufficient); review (none, required, resolved, not-run); outcome (unknown, accepted, blocked). Los booleanos ausentes son capacidades no confirmadas. El estado no concede autoridad.

```bash
python3 scripts/affordances.py examples/ready.json
```

El resultado devuelve decision, hasta dos lenses y _links con operaciones simbólicas. El host comprueba de nuevo precondiciones antes de actuar y aporta un nuevo estado observado. No ejecutar valores como comandos. No convertir un cambio de estado del router en transición Backlog.

- discover: descubrir skills/host y reconciliar intentos.
- ready: seleccionar tarea con Backlog; preparar contexto y delegar solo con ownership clear, capacidad fresh y presupuesto.
- running: observar por eventos si disponible, esperar resultado nativo o activar flow-recovery; no inferir capacidad de intervenir.
- verify/review: comprobar evidencia y revisión con el proveedor competente.
- accept: ofrecer cierre solo si evidencia suficiente, revisión no requerida o resuelta, y Backlog disponible; es una recomendación, no certificación.
- learn/release: aprendizaje opcional y limpieza segura; interrupted: reconciliar y recuperar, nunca relanzar un escritor de estado desconocido.

La señal se puede obtener del [reductor de eventos](event-supervision.md). Goldfish requiere fresh y reviewReadOnly observados. La capacidad no concede permiso ni verifica un revisor concreto.

Ready reutiliza anclajes, authority-handoff con taskDigest, plan de verificación y facts; validar el [brief v2](handoff-engineering.md) y permisos antes de escribir. `delegate-after-preflight` consume uno ya preparado; la ruta mínima puede completar el preflight en el mismo implementador. No es un gate administrativo ni prueba semántica, y la estructura no permite omitir una obligación.

Signals pending, silence y resource-drift indican espera/reconciliación, no liberación ni cancelación. En interrupted se recomienda adopción de operaciones vivas antes de resume/replace. El journal exige inventario observado; las affordances siguen sin ejecutar nada.

Campos observados opcionales (ausencia = unknown): preflight unknown/needs-refinement/prepared, preflightRef obligatorio al prepared (referencia de brief validado y permisos revalidados), resourceState unknown/clear/live/adoptable. Con preflight desconocido, preflightRef puede apuntar al handoff existente que el implementador debe validar antes de escribir. Ready conserva recursos claros como precondición. Interrupted requiere clear o adoptable (inventario y adopción comprobados), verify/accept/release requieren clear (sin efectos pendientes incompatibles). Estas observaciones no conceden permisos ni sustituyen CAS del journal. Las entradas anteriores siguen válidas pero conservadoras.

Endurance añade señales relay-assess, relay-checkpoint, relay-deadline. En interrupted, relayRequired=true evita resume; relayReady=true significa baton y sucesor validados contra estado vigente, no permiso ni reserva. Solo con preflight prepared, recursos claros/adoptables, presupuesto y fresh confirmado se ofrece delegate-successor, siempre tras replace CAS. Ver [Endurance Relay](endurance-relay.md).

## Routing por tarea

Opcionales: workflowProfile (fast, standard, critical, research, release, recovery), capability explorationReadOnly (booleano observado). Con perfil, ready puede ofrecer delegate-technical-preparation antes del brief escritor; verify/accept con evidencia insuficiente puede ofrecer delegate-technical-verification con fresh y reviewReadOnly. Son recomendaciones de lectura, no permisos ni veredictos. Con brief preparado no se añade preparación. Sin perfil se conserva navegación anterior. Ver [task-driven-workflow](task-driven-workflow.md).

`taskReadiness` opcional: objeto con `state=unknown|sufficient|needs-refinement`,
`taskId`, `taskDigest` (`sha256:` + 64 hex), `authorityCurrent` booleano/null,
`materialUncertainty` booleano/null y `evidenceRef`. Solo la observación completa,
vigente y sin incertidumbre permite `PREPARE_MINIMAL`; una proyección parcial
queda en `PREPARE`. No inferir flags ausentes. `needs-refinement` o incertidumbre
true prioriza refinamiento, incluso si un preflight antiguo decía preparado.
El host obtiene estos datos de fuentes existentes y vuelve a comprobarlos al actuar.

`prepare-and-implement` consume `preflightRef` en un único worker fresco. Su campo
`beforeWrite` exige validar autoridad, handoff y recursos propios antes del primer
efecto; no implica devolver la preparación al supervisor. Sin permisos/contrato
suficientes, el worker conserva el trabajo de lectura y devuelve la duda. La salida
permanece `authorized=false`. La misma ruta no elimina revisión ni aceptación.
`guidanceMode=brief|guided` solo varía el detalle de ayuda, independiente de perfiles,
modelos y niveles de validación. Ver el [ejemplo mínimo](../examples/ready-minimal.json).
