# Presupuestos según riesgo

- **none / KEEP_AS_IS**: modificación trivial, actualización localizada sin impacto de contrato. No iniciar revisores.
- **lite**: incertidumbre de comprensión; un revisor, una ronda, no más de un reporte persistido si es reutilizable.
- **focused**: cambios de contrato, ownership o API; elegir dos o tres rúbricas relevantes, máximo dos rondas. No imponer todas.
- **deep**: seguridad, estado durable, breaking change o migración irreversible. Incluir crítico de fallos y readiness; hasta cinco rondas solo si la evidencia justifica el coste y hay aprobación humana del presupuesto.

Priorizar defectos falsables. Parar en KEEP_AS_IS, REMEDY, EXPERIMENT, NEED_EVIDENCE o BLOCKED. Los nits no abren rondas. Una ronda limpia no certifica seguridad, y una ronda ausente nunca es limpia.

Registrar costo medido (segundos/tokens cuando el host los facilita), número de revisores terminados, defectos confirmados, falsos positivos y retrabajo evitado. No extrapolar desde fixtures.

## Brief y salida rápida

Una pregunta falsable por incertidumbre material, target fijado, fuentes autorizadas y evidencia primaria; no heredar razonamiento, conclusiones ni respuestas del implementador. El host mide coste cuando puede. Parar al resolver la pregunta o agotar presupuesto; no abrir rondas por nits, informes administrativos ni cobertura de rúbricas irrelevantes. Si el riesgo exige una revisión y no hay capacidad confirmada, NOT_RUN y decisión del supervisor; no verde implícito.

## Relevo y Fresh Eyes

Fresh Eyes del sucesor es inspección operativa de 2–5 minutos, no Goldfish por defecto. Invocar Goldfish solo si detecta premisa arquitectónica contradictoria, seguridad, contrato público u otra incertidumbre material; pregunta falsable, target fijado y fuentes autorizadas, sin razonamiento heredado. No exigir una revisión adicional al cambiar de agente; conservar evidencia independiente vigente. Si ya se agotó el presupuesto, resolver en supervisor o elevar bloqueo; no esconder sobrecoste creando más revisores.

## Composición con entrega adaptativa

Si delivery-first-testing ha fijado presupuesto, mapear V0/V1 a none salvo revisión obligatoria; V2 a lite, V3 a focused y V4 a deep solo por pregunta crítica. Perfil no es autorización para todas las rúbricas. Usar presupuesto restante y reserva del objetivo (no uno nuevo por revisor o ronda). Si review es assurance/advisory y no cabe, diferir/cancelar por handle nativo autorizado; no declarar ronda limpia si incompleta. Si es obligatoria, mantener pendiente y solicitar decisión/destino válido. Un hallazgo confirmado relevante sigue necesitando triaje. El supervisor adopta informes originales, no exige nueva Goldfish por cambio de agente.
