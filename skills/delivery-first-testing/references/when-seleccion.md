# ¿Cómo decidir qué falta?

Elegir la comprobación más pequeña que pueda refutar la entrega en el destino autorizado. Mandan el runner y la política del proyecto. Los helpers son opcionales y sus recomendaciones no acreditan ejecuciones.

## Decidir qué falta

1. Conservar AC/DoD, revisión o artefacto, destino, autorización y presupuesto vigentes. Inspeccionar diff, consumidores y comandos reales. Ante impacto incierto, ampliar el análisis. Preservar obligaciones, oráculos independientes y garantías de seguridad, integridad, privacidad, aislamiento, persistencia, recuperación y concurrencia.
2. Adoptar operaciones en curso y evidencia primaria vigente aunque cambie el agente. Contrastar contrato, entradas, instrumento, entorno y destino. Ejecutar solo lo pendiente. En desarrollo observar la capacidad afectada, en merge o integración su frontera sobre el resultado combinado y en release el artefacto distribuible desde el consumidor. Reutilizar esa comprobación si ya existe.
3. Distinguir `PASS`, `FAIL`, `BLOCKED`, `NOT_RUN` y evidencia obsoleta. Contrastar veredicto global y casos requeridos. Exit 0 con `NOT_VERIFIED`, cero casos, caché sin procedencia, `SKIP` o timeout dejan la garantía pendiente. Clasificar antes de repetir.
4. Si cambia un criterio o una gate limita la evolución, aplicar `evolution-review`. Probar que el instrumento acepta una mejora compatible y rechaza una regresión relevante. Invalidar solo evidencia afectada y separar diagnóstico de aceptación.
