# ¿Cómo preparar tareas hermanas y elegir el contexto?

Ejecuta los comandos desde la raíz de la skill salvo indicación distinta.

El supervisor conserva objetivo, dependencias, reservas y aceptación. Cada worker elige la estrategia de una tarea autorizada. Transmite el contexto mínimo.

Antes del reparto usa technical-task-design cuando necesites resolver decisiones materiales. Transmite contrato, anclajes, ejemplo, contraejemplo y referencias relevantes mediante el handoff vigente. Evita volcar anexos comunes. El worker conserva libertad dentro de las decisiones vinculantes.

Antes de repartir extracciones hermanas contrasta símbolos movidos y escritos, no solo nombres de tareas. Si dos agentes podrían mover la misma regla, fija un único propietario y orden de integración antes de editar. Reserva la unión y prueba el consumidor conjunto aunque cada candidato haya pasado por separado.

## Preparar

Lee AGENTS.md y descubre capacidades y skills en el host. Backlog.md rige el trabajo, software-knowledge aporta contexto y delivery-first-testing orienta la verificación. Fija permisos, destino y presupuesto. Declara ausencias. Sin delegación nativa fresca devuelve NOT_RUN. Nunca lances otra instancia del agente.

Reconcilia intentos y operaciones antes de reservar o sustituir. Propiedad desconocida, efectos incompatibles o presupuesto agotado impiden otro escritor. En varios harnesses usa claims globales. El silencio o timeout no libera reservas. Consulta [capacidades](host-capabilities.md), [estado](run-state.md), [claims](global-claims.md) o [adopción](resource-adoption.md) según la duda.

Con anclajes vigentes suficientes usa **PREPARE_MINIMAL**. El implementador completa el handoff antes de escribir y continúa sin otro trámite. Un preflight preparado permite delegar directamente. Transmite la revisión preventiva de software-implementation si existe. Distingue rutas sugeridas y límites autorizados. Revalida el símbolo antes de editar. Ante incertidumbre material, resuelve la duda con lectura acotada y autorizada. Usa [asesoría opcional](skill-composition.md#asesoría-técnica-bajo-demanda) o Flow Resolver si procede.

`python3 scripts/affordances.py FILE` recomienda sobre estado observado, sin autorizar. Consulta hasta dos lentes pertinentes. `taskReadiness` proyecta fuentes existentes. brief/guided regula detalle. [Ruta](task-driven-workflow.md) y [navegación](workflow-navigation.md).
