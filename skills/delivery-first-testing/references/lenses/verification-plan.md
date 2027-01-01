# Plan de verificación transferible

Propietario: delivery-first-testing. El planificador técnico autorizado (el propio agente o un subagente delegado) observa el harness y el radio real; el supervisor coordina el handoff sin reanalizar código. Consultar primero recibos vigentes y operaciones equivalentes en curso. Usar garantías observables (AC/DoD) y candidatos de ejecución reales; cada candidato representa una invocación agrupada, no un test individual. Un comando no se ejecuta desde el compilador. Agrupar pruebas que comparten build; coste observado o null. Selección greedy ponderada por garantías nuevas/coste, no óptimo ni prueba de cobertura. Tras la selección, retirar una a una las invocaciones opcionales cuyas garantías ya cubren las demás de la misma etapa. Conservar los recibos vigentes seleccionados aunque una prueba pendiente cubra también sus garantías. Ejecutar solo remainingChecks tras resolver bloqueos. Conservar pruebas obligatorias, oráculos independientes y garantías de seguridad. No diferir garantías de aceptación a integración. Unknown o selector no verificado requieren resolver alcance. Global requiere un candidato real con globalGate=true, mandatory=true y etapa de aceptación; no inferir cobertura ni reducir un gate obligatorio. No inferir PASS.

Entrada: verification-plan-input v1 con taskId, repository, baseRevision, scope, impactRef, selector (manual/verified/unverified), budgetMs, guarantees (id,statement,stage acceptance/integration) y candidates (id,argv,cwd,covers,stage worker/supervisor/integration,mandatory,independent,costMs,sourceRef). argv es un vector observado, no shell generado, cwd relativo sujeto a validación del host. El supervisor comprueba permisos, selectores, inventario y equivalencia; un coste superior al presupuesto exige decisión, no omisión.

```bash
python3 scripts/verification_plan.py < examples/verification-plan-input.json
```

El campo opcional `destination` del input identifica el destino de aceptación (por ejemplo `merge` o `release`). El compilador lo conserva en el plan y su digest. Si cambia, aparece o desaparece, replan no arrastra recibos. Sin el campo se conserva el formato v1 anterior y el host debe verificar la equivalencia del destino. Incluso con el campo, ligar el artefacto y la configuración concretos a environmentDigest. Dos releases pueden tener distinto binario.

El plan incluye exclusiones, cobertura pendiente, coste conocido y checks desconocidos. Transferir solo las invocaciones relevantes y referencias; si cambia impacto, emitir plan nuevo. El worker ejecuta pruebas afectadas, comunica ampliación por riesgo real, evita full suite por costumbre. El supervisor contrasta todas las garantías mediante evidencias y reejecuta solo oráculo decisivo cuando el riesgo/política lo requiere.

Para reutilizar, enviar objeto {plan,observations}, observations kind verification-observations v1 con planDigest, treeDigest, environmentDigest y receipts (id,treeDigest,environmentDigest,outcome,runnerRef,executed,failed,skipped,role worker/supervisor/ci). Digest canónico SHA-256 de JSON ordenado compacto UTF-8. TreeDigest representa árbol real incluido dirty state; environmentDigest incluye configuración, dependencias y artefacto. No reutilizar ante cambio o incertidumbre. Candidatos no acreditan que se ejecutó el runner ni que el recuento esperado se corresponde con la selección: comprobar evidencia original, número esperado, skips y oráculo. Cero casos nunca PASS. Una ejecución en vuelo compatible se adopta por referencia nativa; no relanzar durante espera. No añadir un ledger.

Las pruebas globales obligatorias conservan su autoridad CI. Diferir únicamente controles no necesarios para esa aceptación y con destino de integración acordado. No declarar entrega publicada cuando falta un gate obligatorio. Los casos sintéticos solo comprueban selección y contratos.

## Evidence Relay

No reconstruir el plan por cambio de agente. El assessment devuelve planDigest, remainingChecks y reuseCandidates con recibo original. Son candidatos, no PASS. Reutilizar exacto tree/environment por defecto. Opcional scopeProofs [{id,checkDigest,fromTreeDigest,toTreeDigest,previousDependencyDigest,currentDependencyDigest,complete,proofRef}] permite candidato de check local no obligatorio/no independiente sobre plan bounded, mismo fingerprint de check, mismo entorno y cierre completo de dependencias observado e idéntico. Los digests capturan fuentes, consumidores, fixtures, configuración y runner; si alguno es desconocido, complete=false y repetir. Global/mandatory/independent no cruzan cambio de árbol mediante este atajo. No inventar proofRef ni número esperado de ejecución; supervisor contrasta resultado original y recuentos. No omitir plan original ni AC/DoD en successor: ejecutar remainingChecks y aportar recibos vigentes de los demás; reevaluar todo impacto si modifica código.

## Evidence first y replanificación

Antes de elegir candidatos nuevos, adoptar operaciones compatibles y comprobar recibos originales. Cuando cambie el plan, el mismo compilador acepta por stdin {input,previousPlan,observations}: input es verification-plan-input v1 actual, previousPlan es el plan original, observations contiene su digest y árbol/entorno actuales observados por el host. Replanificar prefiere instrumentos ya medidos si el check completo, garantías cubiertas, tarea, repositorio, árbol y entorno coinciden. Devuelve plan, observaciones reatribuidas al nuevo digest, assessment de candidatos reutilizables, y unresolvedFailures que requieren triaje. Transporta scopeProofs únicamente con las restricciones de replanificación entre revisiones descritas abajo; no cambia el rol de un oráculo independiente; no sustituye un gate obligatorio. Si un coste o candidato cambia, la coincidencia exacta es conservadora. Un resultado sigue siendo candidato: contrastar runner original, autoridad, cardinalidad y vigencia. Los fallos no se silencian por replanificación. No almacenar un segundo ledger.

Identificar invocaciones equivalentes por comando, cwd, inputs relevantes, configuración, entorno y autoridad; la etapa o el nombre del agente no justifican una repetición. Conservar ejecuciones en distinto destino o independientes si la política las requiere. Agrupar garantías en una invocación cuando se demuestre equivalencia; no inferirla solo por coincidencia de argv. Diferenciar ejecución, preparación y espera al medir coste; presupuesto desconocido no es fallo técnico ni autoriza omitir checks.

## Replanificación entre revisiones

El contrato replan existente acepta scopeProofs en observations. Si ambos planes son bounded y el instrumento y todas sus garantías son idénticos, conserva el recibo original y la prueba de alcance vigente; no cambia el treeDigest histórico. La prueba debe ligar checkDigest, árbol origen/destino y huella completa de dependencias del check (fuentes, tests, fixtures, configuración, toolchain, resolución y artefactos); debe provenir de un proveedor autorizado y cubrir también entradas nuevas/eliminadas. Un nombre de módulo, diff parcial o huella de archivos conocidos sin inventario completo no constituye prueba de equivalencia. El compilador valida estructura/coherencia, no autentica el origen ni observa el repositorio. Mandatory/globalGate/independent siempre se reejecutan al cambiar árbol, y un cambio de entorno invalida reutilización. Si existe FAIL/BLOCKED anterior, requiresFailureTriage exige resolverlo explícitamente antes de aceptar, aunque el assessment de cobertura tenga candidatos suficientes. No promover recibos de otro plan a PASS ni usar replan para retirar garantías obligatorias.


Para planificar un objetivo de varias tareas, transmitir al coordinador solo
referencia al assessment original, IDs de remainingChecks y coste restante
observado (null si desconocido), con contrato y generación de la tarea. La
proyección de flujo puede recomendar VERIFY_REMAINING antes de reimplementar;
no transforma recibos en PASS, no cambia el plan ni autoriza ejecución.
Compartir preparación o descargas por digest solo si son realmente equivalentes
y el aislamiento y las políticas lo permiten; preservar cada AC y destino.


El compilador existente acepta también {plan, observations, flowContext}
por stdin; flowContext contiene taskId, generation, contractDigest
(sha256:...), evidenceRef del assessment observado. Devuelve observation
compatible con flowObservations del planificador Backlog y conserva
planDigest, treeDigest, environmentDigest, failures y referencias.
Coste restante null cuando algún check no tiene coste observado.
FAIL/BLOCKED se proyecta como stalled para triaje, no se oculta en una
selección posterior. Sin checks pendientes, ready-to-close significa
reconciliar aceptación, nunca Done ni permiso. El host valida identidad,
generación, contrato y evidencia primaria antes de enviar/usar la proyección.

## Composición adaptativa y presupuesto total

El compilador v1 se conserva como selector de instrumentos y evidencias. knownAcceptanceCostMs no es coste total ni límite ejecutable. Antes de ejecutar, derivar un plan explícito según [política](validation-policy.md) y [governor](budget-governance.md): separar REQUIRED, ASSURANCE, ADVISORY y CAMPAIGN; mapear todas las garantías del destino y conservar mandatory/independent exigidos. Si el radio es global, investigar composición proporcional antes de fijar un gate integral; las reglas v1 de global y reutilización siguen siendo conservadoras mientras el proyecto no autorice un cambio de contrato. No reutilizar un global/mandatory/independent entre árboles por simple heurística. Presupuestar integración, espera, preflight, revisiones y distribución con un reloj compartido. El helper de decisión no cambia recibos ni autorización.

La [proyección de delta](evidence-economics.md) conecta los recibos de verification_plan.py con el Budget Governor sin inventar otro sistema de evidencias. Solo aplica candidatos confirmados por el host y respeta dependencias/contratos/rol. Si se ha modificado el árbol, utilizar replan y scopeProofs existentes; no convertir confirmación de estructura en autorización.
