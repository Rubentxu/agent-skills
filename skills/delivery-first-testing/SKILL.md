---
name: delivery-first-testing
description: "Orquesta verificación rápida orientada a entrega de valor en cambios, features, merges, integración y releases. Descubre lentes de impacto, UAT efímero, regresión, fallos, salud del harness y certificación mediante affordances HATEOAS-like; selecciona tests por riesgo y radio de impacto, dimensiona gates proporcionales (docs, acotado, global) con selectores verificados, evita duplicados y no exige full suite en cada iteración."
---

# Delivery-First Testing — una entrada, lentes bajo demanda

**Objetivo:** maximizar funcionalidades consumibles entregadas con evidencia suficiente y coste de feedback controlado. **No** maximizar número de tests, contratos, recibos o gates. Es UNA skill instalable, no un nuevo framework CI, harness, servidor REST, MCP ni motor de conocimiento.

## Adaptive Lean Delivery: política de ejecución (antes de correr gates)

Para cualquier objetivo de validación o entrega, abrir [perfiles y autorización](references/lenses/validation-policy.md), hacer [preflight](references/lenses/execution-readiness.md) y obtener elección explícita del usuario de perfil, destino, presupuesto total, reserva y política de corte. Reutilizar aprobación vigente del objetivo, no preguntar por cada check. Esta política gobierna los pasos siguientes: no ejecutar suite amplia ni revisión adicional por defecto. Gate Planner compone garantías obligatorias y opcionales; [Budget Governor](references/lenses/budget-governance.md) decide reusar, simplificar, interrumpir o continuar con la entrega dentro del presupuesto. Helper puro: `python3 scripts/budget_governor.py < examples/adaptive-delivery.json`. Un timeout no obliga a revalidar lo terminado; si solo faltan opcionales, reconciliar destino y distribuir con alcance explícito. Si faltan garantías indispensables, preservar candidato y ofrecer destino alternativo autorizado o decisión. No ampliar presupuesto por saturación; adaptar concurrencia, recursos y selección. Gate Optimizer propone tareas elegibles, nunca dependencias de release.

Para ejecución local realmente acotada, usar [slice local](references/lenses/local-execution.md) cuando el host autorice comandos propios cancelables. Para otros runners mantener control nativo. El adaptador utiliza preflight, aplica cortes reales y conserva recibos; no exige crear otro pipeline. No ejecutar todos los mecanismos: elegir la ruta más barata compatible con el proyecto.

Antes de repetir checks, proyectar recibos vigentes con evidence_delta.py; si hay exceso o duplicidad material, usar gate_optimizer.py sobre histórico existente. Consultar [delta y economía](references/lenses/evidence-economics.md). Ambos son ayudas opcionales: no crear otro veredicto ni obligar a una campaña para terminar la entrega.

## Ontología y límites

- **Capacidad**: comportamiento observable que importa al consumidor. **Garantía**: propiedad que no puede romperse. **Prueba**: instrumento para contrastarla; nunca la identidad de una garantía.
- **UAT efímero**: exploración o aceptación vinculada a una feature, descartable al cerrar el ciclo **después** de registrar el resultado y decidir si hace falta protección permanente.
- **Regresión permanente**: comprobación pequeña, determinista y discriminante de una garantía crítica o sin cobertura equivalente. No promocionar automáticamente todos los UAT.
- **Harness Base**: fixtures, drivers, perfiles, observadores y limpieza reutilizables; vive versionado en el proyecto. **Escenario efímero**: aceptación propia del ciclo, reproducible durante el bloque pero retirada tras decidir la regresión. **Evidencia**: constancia de qué se ejecutó, con qué artefacto y resultado; no equivale a conservar el script.
- **Caso data-driven**: fila con entrada, resultado esperado y partición; parametrizar reduce duplicación de código, no necesariamente ejecuciones. **Mutante**: perturbación intencional del código para comprobar el poder discriminante; un mutante superviviente es una hipótesis a investigar, no prueba automática de un defecto.
- **Lente**: pregunta especializada sobre el cambio. No es una skill instalada ni ejecutor. **Affordance**: acción que puede hacerse ahora según datos observados, con `rel` + `href` local a una guía; NO es URL HTTP ni implica ejecución.
- **Evidencia vigente**: resultado asociado a código/revisión/artefacto y alcance observados. No llamar verde a `SKIP`, caché sin contexto, binario obsoleto, falsa salida cero ni prueba no ejecutada.

## Router: observar, descubrir, actuar, volver a observar

1. Reconocer intención `feature | merge | integration | release | audit | catalog`, garantías afectadas, riesgo, consumidor y política real del proyecto. Leer primero wrappers reales de Cargo/Gradle/Vitest/Playwright/PipelineK; no inventar comandos ni un segundo orquestador CI.
2. Usar [lens-registry.json](references/lens-registry.json), el [descubrimiento de skills disponibles](references/related-skills.md) y [navegación](references/navigation.md) para seleccionar lenses `ready` según señales y precondiciones. `planned` no es ejecutable. Helper **puro** opcional: `python3 scripts/affordances.py examples/session-feature.json` (solo calcula enlaces, nunca ejecuta tareas).
3. Leer únicamente el playbook de la lente anunciada y los archivos productivos realmente necesarios. El catálogo sugiere; el agente contrasta código, dependencias, riesgo y evidencias. Si el helper no está disponible, aplicar las mismas reglas manualmente sin inventar estados.
4. Primero diseñar pruebas compactas: particiones de equivalencia, límites, parámetros, propiedades/invariantes y combinaciones t-way si existe interacción. Reducir pruebas redundantes solo tras demostrar una garantía sustituta, nunca por porcentaje de reducción.
5. Ejecutar **solo pruebas afectadas y contratos críticos relacionados** en desarrollo. Los cambios transversales, seguridad, persistencia, identidad, despliegue y compatibilidad pueden exigir más fidelidad. No usar selección heurística para afirmar que un riesgo desconocido está cubierto. Un selector que reduce pruebas **es parte del harness y se prueba** (dirección del radio, fallo cerrado, cobertura frente a un oráculo independiente) y tiene red: red de seguridad proporcional al selector y autorizada por el proyecto (campaña periódica elegible si aporta valor); cada escape se analiza para ajustar la selección, sin crear regresiones permanentes por reflejo ([impacto](references/lenses/change-impact.md#fitness-del-selector)).
6. Para una feature, crear y usar escenarios UAT **temporales** si requieren demostración real; reutilizar primero el Harness Base del proyecto o la [plantilla portable](assets/test-harness-base/README.md), sin imponer un runner nuevo ni generar una suite histórica. Preferir herramienta existente o exploración CLI/browser a crear E2E permanente. Confirmar observabilidad: asserts sobre comportamiento, timeout limitado, entorno aislado y fallo discriminante. Nada de sleeps fijos, snapshots globales ni readme-tests para justificar una feature.
7. Al cerrar feature, decidir `promote | replace | retire`: conservar la menor prueba que proteja una garantía sin cobertura; registrar por qué un UAT se descarta y qué evidencia de aceptación produjo. Nunca borrar tests legacy automáticamente ni perder protección de fallos críticos.
8. En merge usar [impacto](references/lenses/change-impact.md) y verificación selectiva [merge](references/lenses/merge-assurance.md): el **nivel** lo decide el radio del cambio (`docs` · `bounded` · `global`) y **un PR paga un solo veredicto**, no una batería local completa más el gate. Suite completa en integración o RC solo si las garantías/política la exigen y el presupuesto está autorizado; certificación de instalación/publicación solo sobre artefacto real. **La integración puede fallar y requerir revert o arreglo antes de release**.
9. Reinspeccionar después de cada acción; no declarar `PASS` por una intención o un plan. Informe final mínimo: capacidad, revisión/artefacto, garantía, comprobación ejecutada/no ejecutada, resultado, UAT retirados/promovidos, riesgos residuales, siguiente acción para entregar.

## Contratos no negociables

- Ninguna prueba que observe fugas de secretos, pérdida de datos, integridad, aislamiento, persistencia o concurrencia se elimina sin cobertura equivalente demostrada y decisión justificada.
- Priorizar refactor-safe: prueba pública/dominio antes que estructura privada. No cristalizar rutas, número exacto de archivos, textos de logs, DOM interno o implementación salvo que formen parte explícita del contrato.
- Un test rojo se clasifica: defecto real, contrato intencionadamente cambiado, test acoplado, infraestructura, dato/fixture, flaky, stale/missing evidence. **No cambiar el producto para satisfacer tests obsoletos** ni desactivar el gate para obtener verde.
- Repetición de un mismo fallo no habilita retries ilimitados. Reportar coste, hipótesis y solución mínima. No prolongar el ciclo exclusivamente para aumentar cobertura sin nuevo riesgo.
- Mantener CI existente como autoridad única; esta skill no crea nuevos pipelines, catálogos normativos ni archivos de estado dentro del repositorio por defecto. Scripts temporales/evidencias sensibles fuera de Git, bajo directorio temporal aislado de la sesión (y con limpieza explícita tras comprobación). Hacer **proporcional** esa autoridad no es crear otra: carriles que publican el mismo veredicto requerido, elegidos por un único clasificador que falla cerrado y que nombran el carril en el veredicto, pueden **proponerse** con medición y autorización.
- Registrar evidencia no cuesta un gate. El recibo viaja con el cambio (cuerpo del commit/squash, tarea del gestor) o por el carril de documentación; un PR que solo añade un recibo no paga la batería completa.
- **No borrar, instalar, publicar, hacer push ni merge sin la autorización correspondiente.** El helper no ejecuta acciones. No transmitir datos privados a servicios externos.
- Si falta herramienta/artefacto, una prueba queda `BLOCKED`/`NOT_RUN`, nunca aprobada por defecto. Todo `SKIP` relevante requiere razón.
- Objetivo de diseño: suite automatizada aplicable <=15 min como guardarraíl de crecimiento, nunca excusa para borrar garantías críticas. Medir p50/p95, flakiness, escapes y costes antes de afirmar mejoras, y el coste **por capacidad entregada**: veredictos de gate y minutos de espera por cambio que llega al consumidor, y fracción de cambios que solo mueven proceso.
- No ejecutar mutation testing completo por defecto. Aplicar mutación focalizada en código crítico, regresiones promovidas o consolidaciones dudosas, con presupuesto y análisis de mutantes equivalentes/inviables.
- La base reutilizable persiste, pero las sesiones de aceptación nunca comparten estado mutable, puertos fijos ni procesos huérfanos. El ciclo es PREPARE → EXECUTE → ASSERT → EVIDENCE → CLEANUP; limpieza incluso al fallar y artefacto/HEAD identificable.
- No obligar a `--rerun-tasks --no-build-cache` en el inner loop. Usar caché correcta y procedencia verificable; escalar sólo cuando la identidad o el contexto invalidan la evidencia.

## Rutas disponibles (leer solo la necesaria)

| Intención | Lente primaria | Condición de cierre |
|---|---|---|
| Feature | [impacto](references/lenses/change-impact.md) → [UAT efímero](references/lenses/ephemeral-uat.md) → [promoción](references/lenses/regression-promotion.md) | comportamiento aceptado + evidencia afectada + decisión de regresión |
| Merge | [merge](references/lenses/merge-assurance.md) | chequeos seleccionados realmente ejecutados + resultado inequívoco |
| Integración | [integración](references/lenses/integration-assurance.md) | suite/contexto de integración ejecutados; corregir/revertir si rojo |
| Release | [release](references/lenses/release-assurance.md) | artefacto de distribución realmente instalado/ejecutado y verificado |
| Fallos repetidos | [triaje](references/lenses/failure-triage.md) | causa clasificada + corrección o cuarentena controlada |
| Harness pesado | [economía](references/lenses/harness-economics.md) | duplicidades/tiempos medidos + eliminación o reubicación justificada |
| Casos repetidos | [data-driven](references/lenses/data-driven-design.md) | particiones/límites e invariantes con aserciones discriminantes |
| Eficacia dudosa | [mutación selectiva](references/lenses/mutation-guidance.md) | mutantes relevantes observados y analizados con presupuesto |
| Diseñar nuevas lentes | [extensión](references/extend-lenses.md) | preguntas, señales, contraejemplos y tests de routing |

## Definición de valor entregado

- El usuario/consumidor puede usar la capacidad, o se declara claramente el impedimento.
- Se observaron los tests baratos adecuados; los fallos y skips no se ocultaron.
- Las pruebas temporales tienen cierre: usadas, evidenciadas, decididas, retiradas o promovidas.
- El gate no se volvió más grande por defecto; las nuevas comprobaciones permanentes tienen justificación y coste medible. Lo que vigila el proceso (documentos, roadmap, la propia CI) corre fuera del camino de cada PR salvo que el cambio lo toque.
- Para RC, la comprobación se hizo sobre distribución y artefactos reales, no solo árbol fuente.

[Ejemplos](examples/session-feature.json) · [Criterios de evidencia](references/evidence.md) · [Evaluaciones de la skill](tests/skill-evals.md)

## Colaboración opcional con backlog-agile-workflow

Si `backlog-agile-workflow` está realmente disponible, recibir como contexto IDs de tarea, bloque ROADMAP y ADR/SPEC y devolver garantías, instrumentos, resultado `PASS/FAIL/NOT_RUN` y recibos ejecutados. La skill de testing no crea ni cierra tareas ni publica documentos de gestión, Backlog.md o ZIP de planificación en Git; el commit de aplicación enlaza esos IDs y resume la evidencia. Un resultado de caché no debe llamarse test ejecutado.


## Procedencia inter-agente y Ghost Context

Relacionar decision-id → garantía → instrumento → resultado/revisión. AC/DoD y rúbricas son criterios verificables, pero no permisos de cambiar política. Una prueba que contradice una decisión aprobada exige revisión del contrato; el agente puede proponer tests, no extender autoridad humana ni declarar PASS documental.

Si `backlog-agile-workflow` está disponible, enlazar IDs de tarea/decisión y su origen. Si no, conservar la incertidumbre sin crear otra autoridad.

## Delegación con plan proporcional

Cuando un supervisor delega, usar [plan de verificación transferible](references/lenses/verification-plan.md) antes de abrir el worker. El mismo plan sirve a agente único. No volver a seleccionar ni repetir pruebas si la revisión, entorno, alcance y evidencia siguen vigentes; ampliar solo por impacto descubierto. Un presupuesto nunca elimina garantías obligatorias.

## Gate Planner bajo demanda

Usar la lente de impacto y el [plan transferible](references/lenses/verification-plan.md) como un rol técnico delegable de solo lectura. AC/DoD y destino autorizado son entradas; identificar garantías nuevas, adoptar recibos originales y operaciones vivas antes de proponer ejecuciones. No abrir un agente adicional para cada cambio conocido. Gate Optimizer es la lente [economía](references/lenses/harness-economics.md) fuera del camino de entrega, no otra puerta. El supervisor coordina el resultado, no repite el análisis técnico.

## Piloto opt-in

Solo cuando el usuario elija medir una mejora, consultar [piloto de entrega ligera](references/lenses/delivery-pilot.md), usar históricos comparables y pilot_summary.py. No añadir una campaña al camino crítico ni ejecutar suites para medirlas por defecto.
