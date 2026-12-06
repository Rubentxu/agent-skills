# 02 — El contrato de la sesión

Una sesión es un **proceso nuevo** de agente. No hereda la conversación de la anterior; recibe las instrucciones aplicables y el contexto seleccionado. Una conversación nueva no garantiza que nunca necesite compactación: el host conserva el control de su ventana y el agente prepara continuidad antes de un relevo.

## Qué recibe

El prompt renderizado. Y nada más. En concreto:

| En el prompt | Qué es |
|---|---|
| `{{WORKSPACE_DIR}}` | el workspace agéntico: el cwd de la sesión, donde ve sus repos |
| `{{HOME_DIR}}` | el home repo: el repo del proyecto, el que lleva el tablero |
| `{{BOARD_DIR}}` | el tablero (la única autoridad) |
| `{{HANDOFF_PATH}}` | el documento de handoff que dejó la sesión anterior |
| `{{SKILLS}}` | catálogo de skills disponibles; se cargan según necesidad |
| `{{RUNTIME_DIR}}` | dónde está el runtime, para las esperas honestas |
| `{{RONDA}}` | si toca pagar los gates de algún repo, y de cuál |

No recibe: la conversación anterior, el transcript, el contexto de otras tareas, ni el
"estado" del supervisor. Todo eso se relee del tablero, que es donde está.

## Qué devuelve

Tres cosas, todas medibles:

1. **El tablero movido**: una tarea cerrada (o ninguna, y hay que decirlo).
2. **El handoff actualizado**: el documento de handoff con lo que se hizo, lo que quedó a
   medias y lo aprendido.
3. **El código y los recursos**: la rama, el PR, los worktrees liberados.

Y un código de salida, que es parte del contrato:

| Código | Significado |
|---|---|
| `0` | corrió y pasó |
| `1` | me negué |
| `2` | no pude medir |
| `3` | corrió y falló |

## Qué hereda

Dos cosas, y solo dos:

- **El tablero**: qué está hecho.
- **El handoff**: cómo se llegó ahí.

El handoff es un documento del tablero, escrito con su CLI, con esta estructura:

```markdown
# Handoff

## Ahora
- Tarea: PKH-XXX — <titulo>   (o "Ninguna: sin trabajo listo")

## Ultima tarea cerrada
- PKH-XXX: <que se entrego>
- Evidencia: <puerta que paso, veredicto, sha, PR>

## Que queda a medias
- PKH-YYY: <estado y por que>

## Aprendido
- <sintoma> -> <causa> -> <arreglo>

## Candidatos siguientes
- PKH-AAA (lista, valor X)
```

**Un solo escritor**: el agente. El supervisor **verifica** que cambió (`handoff_updated`) y
lo registra; no lo reescribe. Un handoff reescrito por el supervisor es un handoff que ya no
es verdad de lo que pasó.

## El clear

En el bucle, el "clear" es el fin del proceso: cada iteración es un proceso nuevo, así que el
contexto en cero está garantizado por construcción. En una sesión interactiva, el clear es
del humano: el agente escribe el handoff y el humano pulsa `/clear`.

## Contrato breve y decisiones del agente

El [prompt](../assets/agent-prompt.md) transmite objetivo, fuentes, capacidades, presupuesto y salida. Las recetas se abren cuando existe una necesidad:

- Una tarea por sesión; el encargo de relevo prevalece sobre selección automática.
- Elegir estrategia, herramientas y lectura suficiente para resolver la pregunta. No hay prohibición universal de shell ni obligación de cargar todo el catálogo de skills.
- Adoptar recursos y evidencia vigentes. Usar control nativo y deadline observado; background no depende de un umbral fijo de duración.
- Las políticas reales del repositorio gobiernan PR, publicación y limpieza.
- Escribir handoff y salir antes del soft deadline; conservar estado parcial si faltan garantías.

Las recetas para `ctx`, slices, guards y PR de un host concreto están en [guía opcional](host-guidance.md). Solo se aplican tras comprobar su disponibilidad y política.

## Continuidad del objetivo frente a salida de sesión

El supervisor exterior es la única autoridad de continuación de este workflow. Un Goal nativo activo que fuerza más turnos puede competir con ella incluso si no aparece en los settings. Observar el estado efectivo del host antes de lanzar/reanudar, resolver conflicto por interfaz real y autorización; si no se puede, dejar diagnóstico y checkpoint, no lanzar otro bucle. No atribuir el hook por nombre ni desactivar hooks de seguridad. Cuando delegated-task-loop esté disponible, aprovechar su observación de continuación y recuperación; no importar sus ficheros ni crear otro contador o journal. Una sesión parcial, bloqueada, con operación pendiente o sin acciones ejecutables termina legítimamente con handoff y motivo, aunque no haya tarea cerrada. La aceptación y el objetivo global siguen independientes; no cambiar el código de salida ni declarar PASS por haber cedido control. El supervisor conserva el reloj, adopta efectos y selecciona otra tarea autorizada o espera una condición real. No reanudar automáticamente solo porque no aumentó el contador de Done.

## Recursos entre sesiones

Un relevo puede necesitar un worktree, candidato u operación existente. Conservar identidad, estado observado y siguiente acción, reconciliar propiedad y adoptar antes de continuar. Liberar únicamente recursos propios cuya terminación y falta de necesidad se hayan confirmado. El final del proceso no prueba que una operación remota o desprendida haya terminado.

Para ejecuciones concurrentes, el host fija AGENT_EXPECTED_TASK, AGENT_HANDOFF_DOC_ID (documento existente de handoff exclusivo de ese intento, título contiene handoff) y AGENT_STATE separado. El runtime conserva la identidad en el artefacto del intento y filtra otros cambios del tablero; no usa el doc global para atribuir una entrega. El host debe asegurar exclusividad de documento, claim y ruta. La ejecución secuencial conserva el descubrimiento anterior. No interpretar el cierre de otra tarea como propio ni activar publicación implícita.

## Composición portable y entrega proporcional

El driver conserva su contrato y no sustituye el router ni la aceptación técnica de las skills instaladas. La sesión puede usar delegación nativa si el host demuestra capacidad; no crear procesos de otros agentes desde delegated-task-loop. Elegir el workflow desde la tarea, consultar el plan de verificación y adoptar evidencia/operaciones vigentes. El supervisor exterior observa el resultado, no recompila ni reevalúa código. Un handoff existente es referencia de continuidad, no una segunda autoridad ni un gate. No declarar cierre sobre una espera viva ni detener trabajo independiente por papeleo.
