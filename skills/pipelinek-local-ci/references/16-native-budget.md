# Adopción acotada del control nativo PipelineK

Para una comprobación que ya corre como **un run completo, propio, cancelable y aislado**, usar scripts/pipelinek_budget.py. No inicia runs ni cancela etapas individuales: el protocolo real pipelinek.service/2 observado en PipelineK 80c5dd3e572fb3d9ea11004900fc2c40eec593f7 expone version, run.state y run.cancel por socket Unix. No usarlo para un run mixto con publicación, otras garantías o efectos irreversibles. No sustituir el control de Fabric remoto ni usar runs cancel sobre un proceso activo.

Antes de lanzar, el host reserva recursos, configura deadline nativo y autoriza cancelación del run entero, verifica scope/artefacto y obtiene la identidad exacta (runId, attempt, ownerId, fencingToken). El servicio cancela por runId, **no ofrece CAS por fencingToken**: es imprescindible exclusión efectiva de quien pueda reanudar/cambiar ese run; comprobar observaciones no sustituye esa exclusión. Si no puede asegurarla, no usar este helper. La sesión debe ser privada, sin compartir credenciales ni socket no confiable.

Paquete privado: governor (payload vigente), checkId (único RUNNING con operationRef pipelinek:<runId> y cancelSafe=true), runId, ownerId, attempt, fencingToken, productVersion, clock (bootId,startedMs del objetivo), cleanupMs (100..30000), runDeadlineMs (monotónico, límite nativo observado), authorityRef, exclusiveRunControl=true, socket (ruta absoluta observada), peerUid (UID esperado del servidor). La autoridad se verifica fuera del JSON; el digest fija el paquete autorizado, no concede permisos. Usar governor instalado y credencial mediante variable de entorno, nunca valor en argv. Para calcular el digest canónico puede reutilizarse adaptive_local.py digest del delivery-first-testing.

```bash
python3 scripts/pipelinek_budget.py PACKET.json DIRECTORIO_NUEVO --governor RUTA/budget_governor.py --approved-digest DIGEST --credential-env NOMBRE_VARIABLE
```

El helper usa el reloj original, la reserva de entrega y de limpieza, llamadas Unix acotadas y observación nativa cada 500 ms como fallback cuando el host no proporciona suscripciones. No sondeo del modelo. El host puede seguir usando eventos nativos y el governor puro en cambios materiales; este adaptador no suscribe el stream ni recopila CPU de workers remotos. Antes de iniciar actualizar presión/estimaciones desde telemetría real. La operación debe tener su propio deadline nativo por si el watcher cae o se devuelve HANDOFF_REQUIRED. No usar un watcher nuevo para esquivar checkpoint incierto.

CANCEL_REQUESTED se registra antes de enviar mutación; terminal cancelado solo cuando coinciden recibo y run.state durable. Pérdida/refusal/identidad cambiada devuelve RECONCILE_OPERATION y conserva reserva (también si cancelRequested=true). HANDOFF_REQUIRED devuelve decisión/handle sin relanzar y requiere que host preserve timer. TERMINAL_OBSERVED no es PASS, no libera reservas: confirmar salida, cardinalidad, artefactos, garantías y limpieza/effects clearance con autoridad original; entonces actualizar observación del governor y continuar entrega. No volver a enviar cancel por timeout; inspeccionar journal y control nativo. No registra valor de credencial ni raw error. Para Fabric usar su contrato de control y recibos, nunca inferirlo del protocolo Unix local.

Prueba focal: tests/test_pipelinek_budget.py con un servicio de prueba sobre socket Unix real, no el runtime de producción. La certificación del adaptador con una instalación PipelineK/Fabric real es un piloto elegible, no un gate universal.

## Fabric: control gRPC remoto

Para Fabric usar scripts/fabric_budget.py, no el socket PipelineK local. Contrato observado en Rubentxu/pipelinek-fabric a41b6504dd33c34fe6ca98630d653d5599c6f893, adapters/control-api/proto/src/main/proto/fabric_control.proto: pipelinek.fabric.control.v1.FabricControl/GetRun y /CancelRun. CancelRun devuelve CommandReply.accepted_run_id o rechazo, **no terminal**. GetRun devuelve RunSummary.state (incluyendo lost/awaiting_capacity) y Terminal.outcome. No convertir un run lost, espera humana ni interrupción en PASS.

Preferir el cliente FabricClient autenticado ya instalado; watch admite un adaptador rpc(method,request,deadline) que devuelva JSON protobuf camelCase del contrato real. Para uso CLI opcional, un grpcurl existente con descriptor del release comprobado y mTLS, sin instalar nada ni reflexión necesaria. El paquete lleva governor (único RUNNING cancelSafe con operationRef fabric:<runId>), checkId, runId, exclusiveRunControl=true, authorityRef, clock original, cleanupMs, runDeadlineMs, transport={executable,endpoint,descriptor,descriptorSha256,ca,cert,key}. Rutas de credenciales, nunca valores. El host verifica identidad del endpoint, descriptor, principal, autorización efectiva y que el run entero es exclusivo y no mezcla publicación u otros efectos; el protobuf GetRun no ofrece fencing CAS, no inventar propietario o token. El run debe tener límite nativo independiente del watcher.

```bash
python3 scripts/fabric_budget.py PACKET.json CHECKPOINT_NUEVO --governor RUTA/budget_governor.py --approved-digest DIGEST
```

El reloj es el del objetivo, no del watcher. Registra CANCEL_REQUESTED antes del RPC y CANCEL_ACCEPTED si la respuesta nativa coincide; observa hasta terminal o deadline sin reenviar la cancelación. GetRun usa cadencia acotada de hasta un segundo (SDK/eventos existentes preferibles si disponibles). lost/waiting o respuesta incierta requieren reconciliación; conservar reservas y no lanzar sustituto. Incluso terminal interrumpido requiere confirmación de efectos/limpieza en Fabric, logs y recibos del consumidor antes de actualizar la observación del governor. No ejecutar release desde el adaptador. Las estimaciones y presión del worker las aporta telemetría real del host, no el cliente gRPC. No usar plaintext ni insecure.

Las pruebas focalizadas ejercitan proyecciones JSON y cancelación asíncrona con RPC simulado, no acreditan un servidor Fabric real ni el transporte TLS instalado. El piloto con runtime real es opt-in.
