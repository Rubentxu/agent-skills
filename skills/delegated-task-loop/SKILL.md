---
name: delegated-task-loop
description: "Coordina tareas Backlog.md con subagentes nativos, contexto mínimo, supervisión por eventos y evidencia. Úsala para delegar trabajo acotado preservando autoridad, reservas y aceptación independiente."
---

# Delegated Task Loop

El supervisor conserva objetivo, dependencias, reservas y aceptación. Cada worker elige la estrategia de una tarea autorizada. Transmite el contexto mínimo.

Antes del reparto usa technical-task-design cuando necesites resolver decisiones materiales. Transmite contrato, anclajes, ejemplo, contraejemplo y referencias relevantes mediante el handoff vigente. Evita volcar anexos comunes. El worker conserva libertad dentro de las decisiones vinculantes.

Antes de repartir extracciones hermanas contrasta símbolos movidos y escritos, no solo nombres de tareas. Si dos agentes podrían mover la misma regla, fija un único propietario y orden de integración antes de editar. Reserva la unión y prueba el consumidor conjunto aunque cada candidato haya pasado por separado.

## Preparar

Lee AGENTS.md y descubre capacidades y skills en el host. Backlog.md rige el trabajo, software-knowledge aporta contexto y delivery-first-testing orienta la verificación. Fija permisos, destino y presupuesto. Declara ausencias. Sin delegación nativa fresca devuelve NOT_RUN. Nunca lances otra instancia del agente.

Reconcilia intentos y operaciones antes de reservar o sustituir. Propiedad desconocida, efectos incompatibles o presupuesto agotado impiden otro escritor. En varios harnesses usa claims globales. El silencio o timeout no libera reservas. Consulta [capacidades](references/host-capabilities.md), [estado](references/run-state.md), [claims](references/global-claims.md) o [adopción](references/resource-adoption.md) según la duda.

Con anclajes vigentes suficientes usa **PREPARE_MINIMAL**. El implementador completa el handoff antes de escribir y continúa sin otro trámite. Un preflight preparado permite delegar directamente. Transmite la revisión preventiva de software-implementation si existe. Distingue rutas sugeridas y límites autorizados. Revalida el símbolo antes de editar. Ante incertidumbre material, resuelve la duda con lectura acotada y autorizada. Usa [asesoría opcional](references/skill-composition.md#asesoría-técnica-bajo-demanda) o Flow Resolver si procede.

`python3 scripts/affordances.py FILE` recomienda sobre estado observado, sin autorizar. Consulta hasta dos lentes pertinentes. `taskReadiness` proyecta fuentes existentes. brief/guided regula detalle. [Ruta](references/task-driven-workflow.md) y [navegación](references/workflow-navigation.md).

## Verificar una entrega

1. **Delegar.** Conserva la obligación original del consumidor en el [handoff](references/handoff-engineering.md), con AC/DoD, canal, destino, autoridad, revisión, restricciones y presupuesto. Separa mejoras opcionales. Valida contrato y recursos antes del primer efecto.
2. **Contrastar.** Compara cada paso obligatorio con evidencia vigente de su canal y revisión. Un PASS web deja pendiente el paso nativo. READY_FOR_REVIEW abre revisión. Un resultado parcial, desconocido o NOT_RUN mantiene abierta la obligación afectada. [Recorrido](references/contracts.md#recorrido-y-destino).
3. **Comprobar.** Elige la menor [prueba](references/proportional-verification.md) capaz de refutar la entrega integrada. Reutiliza evidencia válida. Si corresponde revisión independiente, preserva identidad, contexto fresco y solo lectura. En evolutivos de riesgo aplica `evolution-review`. Entrega objetivo, restricciones y artefacto sin conclusiones. Recoge diagnóstico antes del acta. Comprueba control positivo, defecto rechazado y mejora admitida.
4. **Resolver.** Devuelve el contraejemplo al responsable dentro del presupuesto. Si falta autorización, dependencia o reserva, conserva por paso evidencia, responsable y condición observable para reanudar. Retoma desde la unión pendiente. Backlog cierra con autoridad, AC/DoD, evidencia y destino verificados. Las mejoras opcionales y el aprendizaje no bloquean.

Al terminar un intento, separa fin de sesión, resultado del worker y aceptación. Si el evaluador solo ve la conversación, muestra criterio, esperado, observado, destino y límites sin secretos. Para localizar huecos en observaciones integradas v2 puedes usar el [resumen opcional](references/contracts.md#resumen-de-pendientes). Un veredicto del modelo no sustituye al verificador.

## Continuar

Elige una autoridad de continuidad compatible con el Goal nativo. Usa schedule-work del proveedor para objetivos amplios. Avanza trabajo independiente con reservas compatibles. PENDING conserva reserva y adopta la operación. Espera [eventos](references/event-supervision.md) nativos. Ante paradas rechazadas, reconcilia sin repetir órdenes sin evidencia nueva.

En [relevo](references/endurance-relay.md) conserva checkpoint y trabajo parcial, confirma parada, adopta efectos y usa sucesor fresco sin reiniciar presupuesto. [Recuperación](references/recovery.md). Evita trackers paralelos, delegación recursiva y garantías no demostradas. Detente al cumplir el objetivo, agotar presupuesto, encontrar bloqueo real o recibir petición humana.
