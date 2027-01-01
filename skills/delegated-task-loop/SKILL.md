---
name: delegated-task-loop
description: "Coordina tareas Backlog.md con subagentes nativos, contexto mínimo, supervisión por eventos y evidencia. Úsala para delegar trabajo acotado preservando autoridad, reservas y aceptación independiente."
---

# Delegated Task Loop

El supervisor coordina objetivo, dependencias, reservas y resultados. El worker decide la estrategia técnica dentro del alcance autorizado. Una delegación tiene una tarea; no transfiere la conversación completa.

## Contrato de entrada

Descubrir capacidades y skills mediante el host: Backlog.md conserva la autoridad de trabajo; software-knowledge aporta conocimiento; delivery-first-testing determina verificación proporcional. Leer AGENTS.md aplicables y fijar alcance, autorización, destino y presupuesto. Una ausencia se declara, no se inventa ni instala. Sin delegación nativa fresca, devolver NOT_RUN; nunca ejecutar otra instancia del agente.

Reconciliar intentos y operaciones antes de reservar o sustituir. Propiedad desconocida, recursos vivos incompatibles o presupuesto agotado impiden empezar otro escritor. En varios harnesses, usar claims globales del proveedor. No liberar reservas por silencio o timeout. Ver [capacidades](references/host-capabilities.md), [estado](references/run-state.md), [claims](references/global-claims.md) o [adopción](references/resource-adoption.md) según la duda concreta.

## Elegir la ruta mínima suficiente

Consultar `python3 scripts/affordances.py FILE` con estado observado; devuelve recomendaciones, nunca permisos. Leer solo las referencias necesarias, como máximo las dos lentes propuestas.

Con anclajes autoritativos suficientes, vigentes y sin incertidumbre material, usar **PREPARE_MINIMAL**: un mismo implementador valida/completa el handoff existente antes de escribir y continúa con implementación y comprobaciones asignadas. No necesita otro preparador ni devolver un documento al supervisor para poder trabajar. La observación `taskReadiness` es una proyección de fuentes existentes; no es otro registro que mantener. Un preflight ya preparado permite delegación directa. Para código, transmite al implementador la revisión preventiva de software-implementation si está disponible, también en modo breve. Respeta su contrato público. No asumas que estar preparado decide dónde escribir. Datos críticos ausentes permanecen desconocidos.

Si hay incertidumbre material, resolver la pregunta concreta mediante refinamiento técnico acotado; delegarlo solo con capacidad de lectura demostrada. Guidance **brief/guided** modifica el detalle de la ayuda, independientemente del perfil de workflow, nivel de validación o modelo. Las plantillas son ayudas para dudas o complejidad real, no documentos adicionales obligatorios. Ver [ruta por tarea](references/task-driven-workflow.md) y [navegación](references/workflow-navigation.md).

Para incertidumbre técnica material, consultar [composición](references/skill-composition.md#asesoría-técnica-bajo-demanda): cognicode y guard-engineering son proveedores opcionales de contexto y asesoría, no fases ni gates obligatorios.

## Ejecutar y entregar

- **Delegar:** pasar objetivo, AC/DoD, revisión, políticas, permisos, presupuesto y referencias necesarias en el handoff vigente. Validar contratos y recursos antes del primer efecto. No omitir autoridad por brevedad. [Handoff](references/handoff-engineering.md) y [contexto](references/context-policy.md).
- **Supervisar:** consumir eventos materiales; PENDING mantiene reserva y adopta la operación existente. Sin novedades, esperar resultado/notificación nativa. El medidor opcional proyecta contadores existentes, fuentes y antigüedad; no decide gates ni requiere sondeos. [Eventos](references/event-supervision.md) y [telemetría](references/telemetry.md).
- En evolutivos de riesgo aplica `evolution-review`. Entrega al verificador objetivo, restricciones y artefacto sin conclusiones del implementador. Recoge su diagnóstico antes de contrastar el acta. El supervisor comprueba el recorrido integrado y exige control positivo, defecto rechazado y mejora admitida. Si falla, devuelve el contraejemplo al responsable y repite dentro del presupuesto. Sin progreso conserva el bloqueo.
- **Verificar:** reutilizar evidencia vigente; comprobar los criterios y garantías pendientes con el plan proporcional. La revisión independiente obligatoria conserva identidad, contexto fresco y permisos de lectura. READY_FOR_REVIEW no significa aceptación; desconocido o NOT_RUN no equivale a PASS. [Verificación](references/proportional-verification.md).
- **Aceptar:** Backlog cierra solo con autoridad, AC/DoD, evidencia y destino verificados. Si una reserva excluye la interfaz o el resultado técnico contradice al producto, [preserva el recorrido y contrasta el canal](references/contracts.md#recorrido-y-destino). No imponer PR, main ni requisitos ajenos a políticas observadas.
- **Continuar:** conservar checkpoint compacto y trabajo parcial. Aprendizaje durable mediante software-knowledge, sin bloquear entrega por enriquecimiento. Ante relevo, confirmar parada, adoptar efectos y usar sucesor fresco; no reiniciar presupuesto. [Recuperación](references/recovery.md) y [Endurance Relay](references/endurance-relay.md).

Separar el objetivo global de la salida de sesión: elegir una autoridad de continuidad compatible con el host antes de lanzar; el Goal nativo no debe competir con el supervisor. Ante rechazos de parada repetidos, aplicar el filtro de [eventos](references/event-supervision.md#continuaciones-rechazadas-goals-y-hooks-de-parada), preservar checkpoint y reconciliar; no repetir una orden sin evidencia nueva. Para objetivos amplios, usar schedule-work del proveedor; avanzar trabajo independiente con reservas compatibles. Flow Resolver solo ante incertidumbre material. El supervisor no repite investigación ni suites por costumbre.

## Límites

No crear tracker, scheduler, daemon o base de conocimiento paralelos; no depender de PipelineK. No afirmar aislamiento, medición ni control de contexto no demostrados. No delegación recursiva por defecto. Un medidor o handoff no concede permisos ni elimina garantías. Parar al cumplir objetivo, agotar presupuesto, aparecer bloqueo real o recibir petición humana.
