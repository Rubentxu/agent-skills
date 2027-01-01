# Delta de evidencia y economía del gate

No introducir un almacén ni otro veredicto. Usar los recibos de CI y verification-plan v1 ya existentes, además de los datos de ejecución observados. Estos helpers se ejecutan **solo cuando hay evidencia aprovechable o señales materiales**, no como nuevos gates.

## Reutilizar antes de ejecutar

`python3 scripts/evidence_delta.py < packet.json` proyecta recibos v1 en las observaciones del governor. Entrada {verificationPlan, observations, governor, commands, confirmed}. El proyecto del governor debe ser la identidad repository del plan de verificación. verificationPlan y observations son los mismos que consume verification_plan.py; utilizar su operación replan para cambios de árbol y scopeProofs existentes. commands es el mapa ID→instrumento autorizado, incluyendo argv/cwd y oráculo. confirmed son referencias verificadas por el host: [{id,runnerRef,verificationRef,scopeDigest,planDigest,checkDigest,commandDigest,treeDigest,environmentDigest}]. checkDigest y commandDigest son SHA-256 canónicos de verification_plan.digest. El host valida evidencia primaria, contrato de destino, entradas, dependencia, rol/independencia, árbol efectivo, entorno, proofRef, artefacto y autorización, no solo el hash de un JSON.

Si verificationPlan incluye `destination`, debe coincidir con policy.destination. Sin ese campo, el host sigue verificando el destino mediante scopeDigest y la evidencia primaria. Si el destino exige ahora un instrumento en mandatoryCheckIds, una prueba de alcance de otro árbol no lo acredita aunque en origen fuese opcional.

Sin confirmaciones se devuelve la lista de candidatos, no PASS. Una confirmación no vigente, comando/cobertura distintos o check obligatorio degradado se rechaza; los recibos con cero casos, skips, fallos o base stale no se reutilizan. Se preserva la restricción v1 de no llevar global/mandatory/independent a otro árbol; no inventar una prueba de equivalencia de un test obligatorio. Una dependencia nueva debe estar satisfecha antes de aplicar el recibo. FAIL/BLOCKED original exige TRIAGE_SOURCE; no lanzar nueva slice que oculte ese resultado. RECONCILE_OBSERVATION contiene el payload actualizado y decisión del governor, aún sin autorización ni certificación. Revalidar fuentes antes de ejecutar o entregar; usar el payload proyectado para evitar que el mismo check se lance de nuevo.

## Optimizar solo si aporta valor

`python3 scripts/gate_optimizer.py < history.json` lee {schemaVersion:1,project,gateRef,profile,destination,budgetMs,mode,comparableKey,runs}. Cada run: {runRef,comparableKey,pressure,elapsedMs,complete,checks,latePrerequisiteRefs}. elapsedMs usa siempre la misma frontera que budgetMs; complete significa medida completa, no que todos los checks sean PASS. comparableKey liga hardware/cuotas, toolchain, caché, perfil, destino, alcance y clase de ejecución, no solo el nombre del gate. No generar runs para obtener estadísticas: aprovechar históricos ya existentes. checks son ejecuciones distintas [{id,status,optional,elapsedMs (null si desconocido),evidenceRef,fingerprint,setupFingerprint}]. optional indica solo comprobaciones opcionales elegibles por el perfil autorizado. fingerprint es una identidad de equivalencia **completa** observada (entradas, oráculo, cobertura, rol, entorno, dependencias, efectos); null si no demostrable. setupFingerprint liga preparación compatible. No deducirlo de nombres, comandos o tiempos parecidos. latePrerequisiteRefs contiene referencias a fallos tardíos detectables que ya se han investigado.

El analizador detecta ejecuciones equivalentes duplicadas, preparación componible, prerrequisitos tardíos, corte de al menos dos y ≥30% de opcionales en condiciones normales, o excesos >25% en dos ejecuciones comparables completas sin presión. p95 orientativo solo con ≥5 muestras. Los tiempos duplicados son ejecución agregada, no ahorro de wall time garantizado. Carga aislada se reporta aparte, sin generar deuda estructural. Un plan saturado puede sugerir optimizar recursos/concurrencia, no eliminar garantías. Toda oportunidad exige contrastar equivalencia, valor y efecto en escapes. No ejecutar automáticamente ninguna prueba para verificar la propuesta.

## Backlog y continuidad

proposal es una propuesta con dedupeKey proyecto/gate/perfil/destino, etiqueta delivery:optional-optimization, AC de ahorro y garantías y blocking=false. mode disabled no propone; suggest pide selección sin mutar; auto-optional/campaign puede ofrecer creación bajo política previamente autorizada, tras corroborar señal material y deduplicar por la clave en el tablero real. Si hay tarea abierta, enriquecerla, no duplicarla. Usar CLI nativa de Backlog.md y reglas de autoridad; no escribir ficheros de tareas a mano. La propuesta no es una orden de ejecución ni una dependencia; selectedOptionalTaskIds sigue siendo elección explícita del usuario. Entregar primero, no hacer de este análisis un gate de release.

Si backlog-agile-workflow está instalada y existe creación autorizada, su optimization_task.py materializa y deduplica por CLI real en un checkout local autorizado sin efectos Git/callback; otros casos usan autoridad existente. No invocarlo como requisito de entrega.

Para una comparación elegida por el usuario, consultar [piloto de entrega ligera](delivery-pilot.md). No relanzar gates para conseguir baseline ni certificar por estadísticas.

## Composición opcional con Begira

Begira puede aportar evidencia de sesión y replay si coinciden revisión, garantía y cobertura. Descubre la skill `begira` solo si aporta valor; no añade gates ni sustituye oráculos independientes.
