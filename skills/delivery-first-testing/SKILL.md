---
name: delivery-first-testing
description: "Selecciona verificación proporcional para features, merges, integración y releases. Úsala para reducir gates lentos o duplicados, elegir validación V0–V4, reutilizar evidencia, operar con presupuesto o decidir qué UAT conservar."
---

# Delivery-First Testing

Entregar capacidades consumibles con evidencia suficiente y coste controlado. Elegir el método según garantías, impacto y observaciones; cargar únicamente las referencias que resuelvan la decisión actual. El runner y la política del proyecto conservan la autoridad. Los helpers son opcionales y sus recomendaciones no acreditan ejecuciones.

## Contrato de trabajo

- Identificar capacidad, AC/DoD, revisión/artefacto, destino y garantías indispensables. Inspeccionar wrappers reales; no inventar comandos ni otro CI. Una garantía describe comportamiento; un test es un instrumento.
- Reutilizar la autorización vigente del usuario y del objetivo, incluidos perfil, presupuesto y publicación cuando estén cubiertos. Si falta una decisión material, presentar opciones concretas. No pedir permiso por cada check ni convertir perfiles en formularios.
- Adoptar operaciones compatibles y evidencia primaria vigente incluso al cambiar de agente. Antes de suites costosas, priorizar y reutilizar la acción mínima que pueda refutar la entrega en destino.
- Conservar garantías de seguridad, integridad, privacidad, aislamiento, persistencia, recuperación y concurrencia. Reducir pruebas solo con protección equivalente demostrada; preservar oráculos independientes y obligaciones del proyecto.
- Distinguir `PASS`, `FAIL`, `BLOCKED`, `NOT_RUN` y evidencia obsoleta. Contrastar salida, veredicto global y casos obligatorios del mismo alcance. Un exit 0 con `NOT_VERIFIED` deja la aceptación pendiente. Cero casos, caché sin procedencia, `SKIP` o timeout tampoco acreditan el caso. Clasificar antes de repetir.

Si cambia un criterio o una gate impide evolucionar, aplica `evolution-review`. Exige que el instrumento rechace una mutación y admita una mejora compatible. Invalida evidencia si cambia el contrato, artefacto pertinente o instrumento. Separa el diagnóstico de la aceptación.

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

Para descubrir otras rutas, consultar [catálogo](references/lens-registry.json) y [navegación](references/navigation.md). Usar solo lentes `ready`; el catálogo no implica que deban ejecutarse todas.

## Autonomía dentro del presupuesto

V0–V4 acotan profundidad y presupuesto; no son listas de pruebas o agentes obligatorios. Añadir revisión independiente, UAT o mutación cuando una garantía, incertidumbre o política lo justifique. El apoyo al modelo puede ser breve o guiado según errores observados, sin cambiar garantías ni permisos.

Mantener un reloj total del objetivo con reserva para entregar. El timeout de un comando limita su ejecución; la espera de la interfaz solo devuelve control. Preferir eventos y handles nativos para trabajo largo, sin relanzarlo al agotarse una espera. Cancelar únicamente operaciones propias con capacidad comprobada; reconciliar terminal y efectos antes de liberar reservas. Si faltan solo opcionales, continuar hacia el destino autorizado con alcance explícito. Si falta una garantía indispensable, preservar el candidato y resolverla o plantear una alternativa autorizada. Comunicar al supervisor el resultado existente (BLOCKED/NOT_RUN o operación pendiente), evidencia, referencias recuperables y condición de reanudación; no iniciar otra ejecución para satisfacer un Goal de sesión. El presupuesto y la aceptación del destino siguen vigentes tras ceder control; no añadir una validación de Goals como gate del producto.

## Cierre y composición

Registrar [evidencia mínima](references/evidence.md): capacidad, revisión/artefacto, garantías, comprobaciones ejecutadas y omitidas, resultado, riesgos y siguiente acción de entrega. Conservar evidencia antes de retirar UAT; decidir `promote | replace | retire` sin crear regresiones permanentes por defecto. Usar el registro existente, mantener logs sensibles fuera de Git y limpiar recursos propios incluso al fallar.

Descubrir [skills disponibles](references/related-skills.md) por capacidad. Backlog recibe referencias y resultados; el supervisor coordina sin repetir análisis ni gates. Ningún digest, recibo o handoff amplía autoridad. Optimizar gates o medir el workflow es opt-in y no añade una dependencia de release.
