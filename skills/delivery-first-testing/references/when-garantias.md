# ¿Qué recorrido exige cada destino?

## Elegir una ruta

| Decisión pendiente | Referencia |
|---|---|
| Alcance y pruebas afectadas | [impacto](lenses/change-impact.md) |
| Perfil, garantías y autorización | [política](lenses/validation-policy.md) |
| Dependencias o recursos inciertos | [preflight](lenses/execution-readiness.md) |
| Selección, delegación o evidencia ya disponible | [plan transferible](lenses/verification-plan.md) y [delta](lenses/evidence-economics.md) |
| Tiempo restante, corte o continuación | [presupuesto](lenses/budget-governance.md); [ejecución local](lenses/local-execution.md) solo para procesos propios cancelables |
| Aceptación de feature y regresión | [UAT efímero](lenses/ephemeral-uat.md) y [promoción](lenses/regression-promotion.md) |
| Merge, integración o release | [merge](lenses/merge-assurance.md), [integración](lenses/integration-assurance.md) o [release](lenses/release-assurance.md) |
| Fallo o pruebas costosas | [triaje](lenses/failure-triage.md) o [economía](lenses/harness-economics.md) |
| Casos repetidos o protección dudosa | [data-driven](lenses/data-driven-design.md) o [mutación focal](lenses/mutation-guidance.md) |
| Comparar una mejora elegida | [piloto](lenses/delivery-pilot.md) |

Consultar el [catálogo](lens-registry.json) y la [navegación](navigation.md) bajo demanda. Elegir solo lentes `ready`.

En el resultado existente enlaza cada garantía con lo esperado, lo observado, el candidato, la superficie y la fuente primaria. Si el runner devuelve 0, comprueba selección, casos ejecutados, omisiones y veredicto del producto. Un filtro vacío no demuestra el comportamiento. Si cambian entradas relevantes, revalida solo lo afectado. Expón al evaluador un resumen saneado de lo observado sin volcar logs.
