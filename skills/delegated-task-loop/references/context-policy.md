# Contexto mínimo bidireccional

Presupuestos iniciales experimentales de transferencia (tokens estimados, no ventana total): estado del supervisor 3000, brief worker 4000, resultado 700, checkpoint 1000, solicitud Goldfish 2000, summary de revisión 500. Si el host no mide tokens, usar bytes observados y declarar la unidad; no convertir bytes a tokens exactos. Límites blandos: nunca omitir políticas, AC o evidencia indispensable para cumplirlos.

- Supervisor: objetivo, binding, tarea/attempt activos, revisión, presupuesto, referencias de decisiones, próximo paso. No importar transcripts, código completo, logs ni todo el tablero.
- Worker: objetivo y AC efectivos, DoD, alcance, políticas por repo, revisión completa, referencias del handoff y pack. Recuperar just-in-time a partir de anclas; usar quick/normal/deep del proveedor. Sin permisos implícitos.
- Goldfish: solicitud independiente según su contrato; target, digest, revisión, rúbrica y fuentes autorizadas, sin razonamiento del autor.
- En respuesta: campos estructurados y referencias a evidencia recuperable; no repetir el brief.

Al finalizar cada tarea: sustituir la proyección operativa del supervisor (rolling checkpoint), no concatenar resúmenes. Si hay presión de contexto, guardar checkpoint antes de usar compactación/reanudación del host. Un fichero no reduce por sí solo el contexto ya cargado. No cargar métricas por defecto ni prometer control de tokens si el host no lo ofrece.

Aprendizaje durable solo mediante software-knowledge: contrastar fuente, aplicabilidad y duplicados antes de persistir. No registrar cada evento como nota.

Los presupuestos son máximos orientativos, no cuotas a rellenar. El contexto se amplía por incertidumbre material; no añadir pack si anclajes/hechos bastan. [Handoff Engineering](handoff-engineering.md) evita transferir prosa y permite deltas con versión/digest. El worker entrega hechos nuevos, no catálogo; el Steward autorizado destila mediante proveedor.

Lap checkpoints: preferir progreso material, presión observada o relevo; compactos y recuperables. No añadir una llamada solo por transcurrir un intervalo fijo. Pit Stop del supervisor usa rolling checkpoint y capacidad host observada; no nace un supervisor recursivo ni se reinician plazos. Double buffering: como máximo una tarea independiente preparada; invalidar al cambiar autoridad, dependencias o revisión. No iniciar otro implementador.

La memoria de trabajo puede retirar logs o investigación ya resuelta conservando
referencias a evidencia durable. Nunca retirar objetivo, políticas efectivas,
autorización, reservas, decisiones vigentes o criterios pendientes por reducir
contexto. Un resumen no modifica esa autoridad. Sin capacidad nativa de editar
contexto, usar checkpoint y sucesor fresco cuando proceda; no afirmar que escribir
un archivo reduce la ventana del host.

El [medidor](telemetry.md#medidor-compacto-opcional) proyecta contexto actual solo
cuando el host lo observa: los tokens acumulados de uso no miden contexto actual.
Fuente, unidad y antigüedad acompañan cada observación; null permanece desconocido.
Consultar al tomar una decisión material de espera, relevo o presupuesto, no cada
turno. Mantener el contrato estable y cargar conocimiento adicional por necesidad;
no reescribir todo el brief para ahorrar unos tokens ni cargar otra skill completa
porque aparezca en una referencia.

## Composición opcional con Begira

Una cápsula Begira puede transferirse como referencia acotada con sujeto, revisión, cobertura y vigencia. Descubre `begira` si aporta contexto material; no transfiere autoridad ni sustituye claims.
