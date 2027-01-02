---
name: software-implementation
description: "Guía al implementador de software autónomo o delegado: revisa la mantenibilidad antes de elegir dónde editar y entrega cambios simples, coherentes y verificables."
---

# Software Implementation

Fija resultado observable, AC/DoD, permisos, reservas y destino. En análisis no edites. Antes de elegir dónde editar aplica siempre la revisión preventiva (primera pregunta) y sus lentes activadas, incluso en cambios triviales. Si procede análisis autorizado contrasta señales antes de editar y antes del commit. Ante cambios de referencias o gates aplica evolution-review. Respeta contratos, trabajo ajeno y dueño por símbolo.

Caracteriza la base, incluidos reloj, rechazo y orden de efectos si importan. Prueba las regresiones nuevas por separado. Implementa el recorrido mínimo completo y prueba al consumidor en destino. Tras cada hito continúa la primera obligación pendiente dentro del presupuesto. Cambia de hipótesis si falla. Respeta pausa y cancelación. Entrega evidencia, límites y condición para reanudar al responsable.

Consulta solo lo que falte.

- [¿Dónde debe vivir la regla?](references/lenses/preventive-review.md)
- [¿Cómo contrastar señales de diseño?](references/design-review.md)
- [¿Qué falta para cerrar o reanudar?](references/outcome.md)
- [¿Cómo resolver cambios de alcance o extracciones?](references/when-objetivo.md)
- [¿Cómo implementar y verificar el recorrido?](references/when-ejecucion.md)
- [¿Qué apoyo técnico necesita el cambio?](references/when-recursos.md)
