# Contratos mínimos de intento

El envelope transporta identidad de proyecto/run/intento/tarea, criterios AC y DoD efectivos, repositorios y revisión base completa, paths relativos orientativos, políticas observadas y referencias a handoff y context-pack. No reemplaza contratos de autoridad ni implementa permisos. El host revalida política, revisión, rutas reales (incluidos symlinks) y capabilities; los paths son alcance declarado, no sandbox. El envelope no contiene secretos, transcripts ni el contenido del corpus. Si no hay knowledge pack, null con limitación explícita en el informe del supervisor.

```bash
python3 scripts/delegation_contract.py envelope examples/envelope.json
python3 scripts/delegation_contract.py result examples/envelope.json examples/result.json
```

El resultado incluye todos los criterios, incluso not-run/unknown, referencias de evidencia por criterio que declara pass, todas las revisiones de repos asignados y pendientes. READY_FOR_REVIEW no equivale a Done ni PASS. Una entrega parcial puede tener criterios pendientes. El checkpoint particiona criterios y enlaza estado recuperable; una referencia no garantiza que el artefacto exista.

Ver [envelope](../examples/envelope.json) y [resultado](../examples/result.json). El validador comprueba estructura, atribución y tamaño UTF-8 compacto; no inspecciona Git, Backlog, permisos, evidencia ni resultados de herramientas. No acepta SHA abreviados ni resultados de otro intento. El receptor contrasta fuentes reales. Los presupuestos por bytes son orientativos y se informa overBudget; no se cercena evidencia para satisfacer una cifra. El límite técnico de entrada es 256 KiB por documento.

Usar estos contratos únicamente como sobres operativos. Mantener Ghost Context, context-pack y review_contract en sus proveedores originales. No copiar los payloads completos entre agentes; enviar solo campos indispensables y referencias permitidas.

El [envelope v2](handoff-engineering.md) aporta cierre de contexto y atribución por briefRevision/digest, receipt, amendment y PENDING. v1 sigue validándose para artefactos existentes, pero no demuestra readiness ni permite PENDING. Nuevas delegaciones deben usar v2. Verificador estructural no ejecuta ni autoriza.

Envelope v2 acepta pacing (schedule de journal) y continuity {previousAttemptId,batonRef,batonDigest}; el amendment no puede reiniciar estos campos. [Endurance Relay](endurance-relay.md) valida continuidad y reusa checkpoint/result existentes. No interpretar la versión legacy como plazo garantizado.

## Recorrido y destino

Delegar el efecto consumible de extremo a extremo. Si otra reserva impide conectar la interfaz o falta la capacidad de una dependencia, conservar en el mismo handoff el paso pendiente, responsable y condición de reanudación. Respetar la reserva, continuar solo el trabajo independiente y retomar al disponer de autorización y dependencia verificadas. Reutilizar resultados vigentes y comprobar la unión desde el consumidor. Integrar una parte mantiene abierta la obligación.

Cuando importe el canal, fijar por paso `deliveryTarget.consumerJourney[].surface` (por ejemplo `native-studio`). Reutilizar el identificador de la observación real en `checkResults[].surface` para `project-acceptance` o en `journey[id].surface` para `accept`. Usar un check distinto por canal. Un PASS web o sin canal deja el paso nativo en NOT_RUN. Una revisión contradictoria se rechaza. Si el host informa `targetRef`, transmitirlo sin copiar el esperado.

En ambas rutas trasladar a `globalVerdict` el dictamen existente del producto para el alcance solicitado. NOT_VERIFIED, PARTIAL o NOT_RUN impiden aceptación, FAIL y BLOCKED conservan prioridad. PASS o PASS_VERIFIED nunca compensan filas pendientes. Si solo existe un resultado técnico, dejar los pasos sin observar en NOT_RUN. El código de salida cero del proyector indica que procesó la entrada. Consumir el campo `status` y contrastar la fuente antes de decidir. Los campos nuevos son opcionales para entradas anteriores. El proyector no lee informes externos ni puede detectar omisiones del adaptador.

### Leer la entrega por identidad

Conserva el recorrido comprometido aunque el implementador solo pueda entregar una parte. Mantén fuera de los criterios y pasos exigibles las mejoras opcionales. Si la reserva cubre solo el motor, prueba la unión pendiente al quedar libre la interfaz. Por ejemplo, abre desde la aplicación nativa un documento creado por el motor y comprueba el valor persistido. Una falla reproducible basta para devolver el contraejemplo.

En `accept` y `project-acceptance`, el host puede aportar `authorityRef` observado junto a `targetRef`. Si difiere del mandato, se rechaza. En `accept`, un `journey[id].checkId` explícito debe coincidir con la asignación. Las observaciones admiten `resumeWhen` opcional para describir la condición real, por ejemplo «reserva de la interfaz liberada y dependencia instalada». Evita inventar condiciones en ausencia de datos.

Lee `deliveryTarget` para recuperar autoridad, pasos y checks del supervisor. Cruza `criteria` y `journey` por sus respectivos identificadores con `pendingCriteria` y `pendingJourney`. Las filas conservan el estado observado y su evidencia. Un PASS de otro canal queda visible en `journey`, con su ID en `surfaceMismatches` y `pendingJourney`. En `project-acceptance`, guarda en privado la entrada original de comprobaciones junto al resultado. `sourceChecksDigest` identifica esa entrada completa mediante `digest(checks)`. Para recuperar una prueba válida oculta por un fallo del mismo criterio, compara esa huella antes de consultar `checkResults` por ID en la fuente. `observationDigest` sigue identificando solo la observación agregada. Comprueba por separado `targetEvidence`, `globalVerdict` y `status`. Un dictamen global favorable incompatible con el estado resultante marca `verdictConflict`. Listas vacías de pendientes por sí solas no acreditan el destino ni la entrega.

## Resumen de pendientes

Desde esta skill, con observaciones integradas v2 de un repositorio, ejecuta opcionalmente `python3 scripts/outcome_gaps.py envelope.json result.json checks.json`. Usa los mismos documentos que project_acceptance. El tercero debe ser acceptance-check-observations. El ejemplo v1 del directorio examples no sirve para aceptación integrada.

La salida local conserva el estado calculado y distingue comprobaciones ausentes, fallidas o bloqueadas, criterios y pasos pendientes, superficie esperada y observada, destino y veredicto global. El código de salida 0 solo indica que se produjo el resumen. Una lista vacía de controles pendientes puede coexistir con un destino fallido. Un PASS dentro de pendingJourney puede provenir de la interfaz equivocada. Consulta la fuente antes de actuar, filtra identificadores sensibles y añade al diálogo la observación concreta. No uses este resumen como gate, autorización, prueba de ejecución ni orden de reintento.
