---
name: delivery-first-testing
description: "Selecciona verificación proporcional para features, merges, integración y releases. Úsala para reducir gates lentos o duplicados, elegir validación V0–V4, reutilizar evidencia, operar con presupuesto o decidir qué UAT conservar."
---

# Delivery-First Testing

Elegir la comprobación más pequeña que pueda refutar la entrega en el destino autorizado. Mandan el runner y la política del proyecto. Los helpers son opcionales y sus recomendaciones no acreditan ejecuciones.

## Decidir qué falta

1. Conservar AC/DoD, revisión o artefacto, destino, autorización y presupuesto vigentes. Inspeccionar diff, consumidores y comandos reales. Ante impacto incierto, ampliar el análisis. Preservar obligaciones, oráculos independientes y garantías de seguridad, integridad, privacidad, aislamiento, persistencia, recuperación y concurrencia.
2. Adoptar operaciones en curso y evidencia primaria vigente aunque cambie el agente. Contrastar contrato, entradas, instrumento, entorno y destino. Ejecutar solo lo pendiente. En desarrollo observar la capacidad afectada, en merge o integración su frontera sobre el resultado combinado y en release el artefacto distribuible desde el consumidor. Reutilizar esa comprobación si ya existe.
3. Distinguir `PASS`, `FAIL`, `BLOCKED`, `NOT_RUN` y evidencia obsoleta. Contrastar veredicto global y casos requeridos. Exit 0 con `NOT_VERIFIED`, cero casos, caché sin procedencia, `SKIP` o timeout dejan la garantía pendiente. Clasificar antes de repetir.
4. Si cambia un criterio o una gate limita la evolución, aplicar `evolution-review`. Probar que el instrumento acepta una mejora compatible y rechaza una regresión relevante. Invalidar solo evidencia afectada y separar diagnóstico de aceptación.

## Elegir una ruta

| Decisión pendiente | Referencia |
|---|---|
| Alcance y pruebas afectadas | [impacto](references/lenses/change-impact.md) |
| Perfil, garantías y autorización | [política](references/lenses/validation-policy.md) |
| Dependencias o recursos inciertos | [preflight](references/lenses/execution-readiness.md) |
| Selección, delegación o evidencia ya disponible | [plan transferible](references/lenses/verification-plan.md) y [delta](references/lenses/evidence-economics.md) |
| Tiempo restante, corte o continuación | [presupuesto](references/lenses/budget-governance.md); [ejecución local](references/lenses/local-execution.md) solo para procesos propios cancelables |
| Aceptación de feature y regresión | [UAT efímero](references/lenses/ephemeral-uat.md) y [promoción](references/lenses/regression-promotion.md) |
| Merge, integración o release | [merge](references/lenses/merge-assurance.md), [integración](references/lenses/integration-assurance.md) o [release](references/lenses/release-assurance.md) |
| Fallo o pruebas costosas | [triaje](references/lenses/failure-triage.md) o [economía](references/lenses/harness-economics.md) |
| Casos repetidos o protección dudosa | [data-driven](references/lenses/data-driven-design.md) o [mutación focal](references/lenses/mutation-guidance.md) |
| Comparar una mejora elegida | [piloto](references/lenses/delivery-pilot.md) |

Consultar el [catálogo](references/lens-registry.json) y la [navegación](references/navigation.md) bajo demanda. Elegir solo lentes `ready`.

En el resultado existente enlaza cada garantía con lo esperado, lo observado, el candidato, la superficie y la fuente primaria. Si el runner devuelve 0, comprueba selección, casos ejecutados, omisiones y veredicto del producto. Un filtro vacío no demuestra el comportamiento. Si cambian entradas relevantes, revalida solo lo afectado. Expón al evaluador un resumen saneado de lo observado sin volcar logs.

## Presupuesto y cierre

V0–V4 orientan la profundidad. Reservar tiempo de entrega dentro del reloj total. Una espera agotada no cancela el comando. Recuperar el handle, cancelar solo operaciones propias cancelables y reconciliar efectos antes de liberar reservas. Si faltan solo opcionales, continuar al destino autorizado. Si falta una garantía indispensable, conservar el candidato y resolverla o plantear una alternativa autorizada. Pedir solo decisiones materiales.

Registrar [evidencia mínima](references/evidence.md) antes de retirar UAT y limpiar recursos propios incluso al fallar. Mantener logs sensibles fuera de Git. Decidir `promote | replace | retire` según riesgo de repetición y cobertura existente. Si hubo un escape, corregir el selector o conservar el caso discriminante donde aporte protección.

Compartir con Backlog y supervisor el resultado existente, referencias, pendientes y condición de reanudación. Un Goal de sesión o handoff no amplía autoridad ni exige repetir gates. Consultar [skills relacionadas](references/related-skills.md) por capacidad. Optimizar o medir es opt-in.
