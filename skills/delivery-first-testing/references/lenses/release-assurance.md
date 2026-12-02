# Lente: release y artefacto consumible

**Pregunta:** ¿la distribución exacta se instala, arranca, actualiza y cumple el producto público? Exigir artefacto identificable (commit/digest), lista completa esperada de assets, integridad de checksums, instalación limpia, CLI/API real, upgrade/rollback cuando aplica, compatibilidad y seguridad relevante. Validez de checksums de lo publicado NO demuestra que falten cero assets: verificar completitud además de integridad.

Certificación diferencial por garantías y candidato: reutilizar evidencia vigente de desarrollo/integración, comprobar solo lo pendiente y ejecutar smoke real del consumidor. Release no implica perfil profundo. Una certificación exhaustiva es excepcional, con presupuesto y riesgo explícitos. Proteger las claims del consumidor; diferenciar test que ejecuta aplicación empacada vs test que solo llama clases desde src. No publicar si falta el artefacto, la procedencia o un escenario crítico.

**Cierre:** artefactos usados, prueba de consumidor, evidencia de cobertura, resultado y riesgos residuales. No proclamar GA a partir de tests de desarrollo.

La [política adaptativa](validation-policy.md) reserva tiempo y recursos para entregar. Ante corte conservar bytes, resultados y alcance. Si el host reconcilia garantías obligatorias y permisos, continuar publicación aunque falten checks opcionales; distinguir distribución, validación suficiente y certificación de alcance limitado. Nunca presentar CANCELLED/DEFERRED como PASS ni publicar una garantía indispensable desconocida. Si falta, ofrecer otro destino previamente autorizado con su propio contrato.
