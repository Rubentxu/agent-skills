# Dependencias reales y desbloqueo continuo

1. Leer `backlog task view <id> --json` y el grafo cuando haya dependencias; determinar qué capacidad concreta falta.
2. **Dependencia válida:** sin el resultado de otra tarea no se puede implementar o comprobar el comportamiento. Orden deseado, WIP, ADR, ROADMAP, recibos o gates burocráticos **no son dependencias**.
3. Retirar por CLI, con permiso, aristas ficticias; conservar las que realmente protegen contratos, integraciones o seguridad.
4. Evitar ciclos e IDs ambiguos. Una tarea archivada sin completar no satisface una dependencia técnica auténtica.
5. Si el trabajo está bloqueado de verdad, investigar la causa con [flow-recovery](flow-recovery.md) y decidir **sin prolongar el bloqueo**: corregir dentro de la tarea, crear un desbloqueante técnico independiente verificable, acotar el slice o repriorizar. Registrar relación y reanudación en Backlog.md. No simular Done.

**Salida:** desbloqueo técnico o eliminación de dependencia artificial registrada solo en Backlog.md.

Distinguir contrato de implementación utilizable en una revisión candidata de entrega en destino. El planificador y claim bloquean dependientes de una entrega coordinada todavía pendiente aunque isReady sea true. Para trabajar sobre una base intermedia antes de Done, crear un slice explícito de implementación con base y destino autorizados y comprobados; no falsear Done para saltar el DAG. No habilitar por defecto excepciones ambiguas a isReady.


## Condiciones por fase, no excepciones implícitas al DAG

Distinguir la capacidad requerida para preparar, construir, verificar, integrar
o publicar: contrato, candidato inmutable, integración, artefacto exacto,
evidencia o release. Registrar únicamente la condición real en la tarea y
decisiones nativas. Si una actividad independiente de solo lectura puede
adelantarse, proponerla sin adquirir otro claim; para código, usar un slice
explícito autorizado y el claim normal. No alterar isReady ni retirar
dependencias por conveniencia.

Una alternativa temporal (por ejemplo un RC publicado para verificar un
consumidor) debe estar respaldada por una decisión humana verificable:
propósito, identidad/digest, efectos permitidos y prohibidos, condición de
expiración y reconciliación. Una autorización de compilar/verificar no
autoriza publicar, retaggear ni promover. Si cambia un límite o falta
evidencia, escalar; no inventar una aprobación.


Para verificar el encaje estructural de una alternativa temporal, añadir
alternative al registro aprobado de authority-records: taskId, purpose,
coordinate, artifactDigest (sha256:...), allowed, forbidden, expiresWhen,
reconciliation. Incluir taskId en scope. Ejecutar authority_context.py con
los tres snapshots originales y --alternative-request REQUEST.
temporary-alternative-request v1 contiene authorityRecordId, taskId,
purpose, coordinate, artifactDigest, operation, expiryState
(active/expired/unknown), conditionRef y bindingRef del revisor que contrastó
la semántica con la fuente humana. REVIEW_CANDIDATE no concede permiso.
Operaciones de publicación nunca se aceptan por esta ruta; ante condición
desconocida, bytes distintos o permiso no corroborado, reconciliar.
