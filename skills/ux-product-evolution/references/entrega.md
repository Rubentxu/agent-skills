# De una interacción a una entrega verificable

## Una intención, distintos accesos

Inventaría las superficies requeridas y las realmente disponibles. Si el proyecto es Agent First, incluye GUI, CLI, SDK, Code Mode, MCP y WebMCP cuando correspondan. Una capacidad requerida ausente queda como brecha. Para cada par de intención y superficie registra lo siguiente.

| Intención y entrada | Contrato real y versión | Permiso y entorno | Resultado o error esperado | Evidencia y estado |
|---|---|---|---|---|
| Ejemplo hipotético · cambiar duración de un clip | Localizar comando y unidad en código | Copia editable | Tras reabrir, misma duración y claves válidas | Pendiente |

Repite con datos idénticos desde copias independientes. Compara semántica, unidades, identidad, validaciones, permisos, errores, persistencia y resultado final. Normaliza únicamente diferencias justificadas, por ejemplo rutas temporales. Prueba una entrada rechazada sin mutación. Un listado de herramientas solo acredita descubrimiento. No inventes comandos. Para gestos locales como mover un divisor, explicita si hay un resultado de usuario automatizable o una preferencia local. Justifica cada exclusión.

## Reutiliza y protege

- Localiza el propietario de cada regla. Reutiliza el caso de uso y adapta entrada y representación. Evita duplicar estado de dominio, políticas o cálculos en vistas. Aísla estado efímero por espacio de trabajo.
- Antes de editar, revisa responsabilidades, tipos y unidades, acoplamiento por orden, lógica duplicada, contratos públicos y pruebas cercanas. Si está disponible, aplica software-implementation. Elige entre extender, extraer o conservar y explica el motivo.
- Prueba invariantes con casos de dominio baratos, formatos y errores en adaptadores y solo los recorridos críticos de extremo a extremo. Incluye reapertura de un documento anterior y reversión del cambio cuando afecte compatibilidad. Compara tiempos en condiciones equivalentes antes de prometer ahorro.

## Handoff opcional

Consulta primero el tablero autorizado por el proyecto. Con backlog-agile-workflow o la CLI/MCP oficial de Backlog.md busca coincidencias por objetivo y aceptación. Propón ampliar, crear, descartar o aplazar. Si falta acceso, entrega propuestas sin IDs inventados. Conserva el tablero como fuente de seguimiento.

Cada tarea cubre un resultado vertical. Incluye objetivo, evidencia inicial, alcance y exclusiones, contrato reutilizado, dependencias, aceptación positiva y negativa, prueba del flujo protegido, recuperación y evidencia de cierre. Comparte enlaces a las pruebas disponibles. Separa un bloqueo de motor cuando pueda verificarse por sí mismo.

Si se autoriza delegar, usa delegated-task-loop cuando esté disponible. Asigna una tarea por agente con permisos, límites de escritura y condición de parada. Paraleliza solo ámbitos independientes. El supervisor contrasta el resultado por separado y resuelve conflictos antes del cierre. Un prototipo aceptado permite decidir el diseño. Para cerrar la implementación exige evidencia sobre el producto real.
