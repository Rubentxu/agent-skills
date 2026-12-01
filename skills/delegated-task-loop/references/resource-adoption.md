# Resource Adoption

Tarea = propietario lógico; intento = gestor temporal. La autoridad efectiva siempre es el host. Antes de replacement, observar handle nativo, operaciones dependientes, worktrees, procesos/servicios y resultados. Para un proceso local usar PID + identidad de arranque y máquina/boot; para Kubernetes UID+cluster+namespace; contenedor ID; workflow run ID; no buscar por coincidencia de nombre. No exigir PID a una operación interna/remota.

Registrar inventario del envelope v2 afuera de Git, sin secretos. UNKNOWN impide transferir efectos que colisionan, no impide trabajo independiente. RUNNING: adoptar por operationKey, identidad y resultado esperado; observe-only por defecto. COMPLETED: recuperar recibo original; FAILED: evaluar hipótesis y reintento explícito, no duplicar efecto. Si la identidad cambió, tratar UNKNOWN hasta reconciliar. Revalidar timestamp al usar, no inferir vida por antigüedad. Si no puede observar, explicitar.

Conservar reservation mark-pending cuando el worker espera background work. Si se terminó el handle pero el recurso sigue vivo, la reserva continúa. observe-stop registra parada del agente únicamente; observe-resources registra inventario distinto. replace con adoptionRef hereda operaciones, no crea un segundo escritor incompatible. El receptor debe evitar cualquier acción paralela con los efectos de esa ejecución hasta que termine o se coordine de forma comprobada. release únicamente inventario clear. Un handle fantasma confirmado se limpia con operación nativa autorizada; nunca matar un PID no atribuido ni inferir terminación por falta de transcript.

No hay daemon, sondeo continuo ni nuevo scheduler. Reconciliar al recuperar, al llegar una señal o en checkpoint acotado. Si se usa herramienta de espera nativa, reutilizarla; no iniciar otra espera competidora.

## Operaciones de verificación

Antes de ejecutar un gate, consultar los recibos del proveedor y las operaciones vivas observables. La equivalencia requiere repositorio, revisión/árbol efectivo, dependencias, selectores, entorno, artefacto y autoridad compatibles; el nombre del gate o el comando no bastan. Una operación equivalente autorizada se observa/adopta con su identidad nativa y resultado esperado, no se relanza. Tras terminar comprobar evidencia primaria; si el resultado no cubre una garantía, solo ejecutar lo pendiente. El supervisor conserva coordinación, no necesita investigar código para esperar una señal. Si el host no puede observar o adoptar, declarar limitación; no prometer exclusividad.


Para recursos temporales (build, namespace, entorno de certificación), separar
conceptualmente el claim de escritura de la exclusividad de la operación.
Usar un mecanismo efectivo del host/proveedor solo si está observado y protege
todos los consumidores. Registrar operación y condición de reanudación en el
checkpoint existente. No simular liberación parcial de scopes del claim v1:
si no existe exclusividad comprobable por fase, retener scopes completos.


Si todas las instancias soportan los nuevos eventos de coordinación,
el adaptador Backlog ofrece acquire-scopes/release-scopes para un lote
temporal (build, lab, certificación), conservando el claim permanente.
Adquirir todo el lote antes de iniciar efectos; si falla, no retener una
adquisición parcial ni girar en polling. Replanificar trabajo independiente
y reintentar tras un evento observado. No liberar con proceso/operación
vivos o UNKNOWN. El journal local sigue siendo dueño del intento; el
claim global y los scopes se verifican en el destino. Flota mixta: no
activar estos eventos.
