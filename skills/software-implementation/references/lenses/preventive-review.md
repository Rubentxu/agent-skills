# Antes de elegir dónde escribir

Aplica las diez preguntas al cambio concreto, incluso con una tarea clara. Examina la unidad candidata, la decisión que contiene, al menos un consumidor real si existe y la prueba más próxima. Si vas a crear un fichero, busca primero quién posee ya la regla. Reutiliza evidencia vigente. Una pregunta irrelevante se descarta al instante. Profundiza solo donde la respuesta pueda cambiar el diseño.

| Perspectiva | Pregunta que debe quedar resuelta antes de editar |
|---|---|
| 1 · Responsabilidad y tamaño | ¿Cambiará este código por el mismo motivo que sus vecinos? Separa dominio, transporte o presentación cuando evolucionen de forma distinta. [Responsabilidad](responsibility-analysis.md) |
| 2 · SOLID | ¿La extensión obliga a tocar todos los consumidores, fingir métodos o arrastrar infraestructura hacia el dominio? Comprueba sustitución y contrato mínimo. |
| 3 · Clean Code | ¿El nombre expresa el efecto y el nivel de abstracción? ¿Se conserva la causa del error? Evita añadir una rama opaca o un efecto invisible. |
| 4 · Smells | ¿Aumentan los flags, los grupos de parámetros, las cadenas de acceso o los cambios dispersos? Identifica una consecuencia antes de extraer. |
| 5 · Ontología | ¿Identidad, estado, unidades y ausencia tienen una representación inequívoca? [Tipos](semantic-types.md) |
| 6 · Connascence | ¿Qué nombres, reglas, secuencias o tiempos necesitarán recordar otros consumidores? [Acoplamiento](coupling-analysis.md) |
| 7 · Duplicación | ¿Dónde se decide esto hoy? Busca también por comportamiento, casos de error y pruebas. Si la regla es la misma, reutiliza a su propietario. |
| 8 · Ciclo de vida | ¿Se amplía una ruta obsoleta, inactiva o ya sustituida? [Consumidores y migración](code-lifecycle.md) |
| 9 · Coste operativo | ¿Cuántas consultas, copias, procesos, asignaciones o recorridos añade por petición, tick o lote? Estima la frecuencia y mide si afecta a la decisión. |
| 10 · Pirámide de pruebas | ¿Qué prueba barata detecta la regresión y qué integración sigue siendo necesaria? [Coste y cobertura](test-economics.md) |

## Decidir

Compara ampliar aquí con la mejor alternativa real. Elige reutilizar, modificar en el sitio, preparar una refactorización local, separar una responsabilidad o proponer fuera de alcance. Concreta el dueño de la regla, el comportamiento que se conservará y la prueba que lo protege. Para un cambio trivial basta con reconocerlos. Si cambia un límite o hay una alternativa relevante, comunica la decisión y su evidencia en el canal de trabajo existente.

Si el lugar solicitado es inadecuado, busca otro dentro del alcance autorizado. Cuando la extracción sea necesaria y exceda permisos o reservas, devuelve el conflicto concreto. Si es opcional, conserva el cambio seguro y comunica la oportunidad aparte. Nunca abras trabajo lateral automáticamente.

Reconsidera la decisión si cambia el objetivo, el propietario, el contrato, el comportamiento observado o la revisión relevante. Una edición mecánica de varios ficheros que comparten decisión admite una sola revisión. Al terminar comprueba el diff y verifica que la nueva regla tiene un propietario y que se mantiene el contrato.

## Activación por señales

Al examinar el cambio, identifica hechos observables y contrasta sus consecuencias. El agente o el host detecta las señales. El selector puro las convierte en lecturas locales antes de editar. Sin selector, aplica la misma correspondencia.

| Indicio observado | signals | Lentes |
|---|---|---|
| Otra razón independiente para cambiar o métodos imposibles de implementar | new-responsibility, unsupported-methods | responsibility-analysis |
| Un valor con significados incompatibles o unidades intercambiables | ambiguous-state, mixed-units | semantic-types |
| Misma regla en varios sitios o dependencia de una secuencia implícita | duplicate-rule, order-dependency | coupling-analysis |
| API obsoleta o elemento aparentemente sin uso | deprecated-api, unused-candidate | code-lifecycle |
| Prueba que busca código fuente en vez de observar el efecto | source-text-test | coupling-analysis y test-economics |
| Recorridos repetidos o prueba más costosa de lo necesario | repeated-work, expensive-test | test-economics |

Incluye solo los identificadores observados. Una señal basta. Sin indicios, la revisión general es suficiente. Prioriza el riesgo sobre el tamaño. Descarta falsos positivos antes de modificar. Si aparecen señales nuevas, vuelve a placement pendiente. No actives herramientas externas por estas señales.
