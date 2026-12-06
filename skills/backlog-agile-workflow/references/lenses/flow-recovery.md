# Recuperación del flujo — detectar, investigar, decidir y volver a entregar

**Mantra:** ningún agente debe consumir horas repitiendo intentos sin un avance verificable o una decisión de desbloqueo. **El objetivo no es aumentar la actividad, sino completar capacidades útiles con calidad.** Esta lente se activa en una sesión de trabajo cuando el usuario declara estancamiento o aparecen señales observables; no requiere daemon, temporizador, segundo tracker ni autorización administrativa.

## Cuándo cambiar de estrategia

- **Señales inmediatas:** el mismo error reaparece sin hipótesis nueva; dos intentos consecutivos no producen nueva información ni mejoran una prueba; una dependencia externa impide avanzar; el alcance crece sin capacidad utilizable; se investiga sin responder una pregunta concreta.
- **Punto de control orientativo:** tras **20–30 minutos de trabajo activo sin evidencia de progreso** (solo si se conoce el tiempo transcurrido), detener la repetición del enfoque y elegir una alternativa. **Antes de acumular una hora sin un incremento usable**, replantear el alcance, las dependencias o la prioridad. Estos intervalos son avisos para actuar, **nunca gates, SLAs, métricas de productividad ni excusas para cerrar en falso**.
- **Progreso real:** comportamiento nuevo comprobable, fallo reproducido y reducido, test relevante que pasa, integración operativa, riesgo técnico eliminado o dependencia resuelta. Commits vacíos, cambios de estado, textos largos, logs repetidos y tareas nuevas por sí solos **no** son progreso.
- No inventar horarios ni inferir inactividad solo porque no hubo commits: un proceso largo con señales verificables o una espera técnica explícita no es automáticamente estancamiento. Evaluar en límites naturales de ejecución, tras fallos repetidos y al retomar sesiones.

## Ciclo de rescate dentro de la misma sesión

1. **Detectar y reconocer:** consultar la tarea vigente de Backlog.md y la evidencia técnica *necesaria* (diff, resultados focalizados, errores). Describir en una frase qué entrega falta y qué no avanza. No auditar todo el backlog.
2. **Investigar de forma acotada:** formular la menor hipótesis falsable y ejecutar **un** experimento o lectura decisiva. Limitar por coste/valor y revisar el resultado; no investigar sin criterio de parada.
3. **Tomar una decisión efectiva, sin prolongar la parálisis:**
   - **Terminar ahora:** si la funcionalidad ya cumple AC/DoD técnicos, verificar y cerrar la tarea existente.
   - **Reducir el slice:** elegir el mínimo recorrido útil e independiente sin recortar garantías de seguridad o compatibilidad ni alterar compromisos de alcance sin autorización.
   - **Desbloquear dentro de la tarea:** corregir el defecto/prerrequisito inseparable y continuar, sin crear tareas cosméticas.
   - **Crear tarea desbloqueante:** solo si se ha descubierto un trabajo técnico *independiente, acotado y comprobable* cuya resolución libera la original; relacionar IDs reales por CLI y priorizarla por el valor que desbloquea.
   - **Repriorizar o cambiar de línea:** si la dependencia exige espera externa o la investigación es antieconómica, registrar la condición de reanudación en Backlog.md y ejecutar otra tarea lista de alto valor. Pausar sin falsear Done.
   - **Escalar una dependencia externa real:** pedir permiso, decisión de producto o recurso únicamente cuando sea imprescindible; mientras tanto continuar trabajo independiente seguro.
4. **Ejecutar el camino elegido de inmediato:** no convertir el rescate en una ceremonia de aprobación, informe o nueva planificación extensa. Actualizar solo tareas/decisiones nativas de Backlog.md con hechos observados y enlaces relevantes.
5. **Comprobar resultado:** debe haber un slice entregado/cerrado, un experimento que elimine incertidumbre y siguiente implementación concreta, o un bloqueo técnico explícito con alternativa activa. Si tampoco funciona el nuevo enfoque, volver a decidir: **no repetir el mismo bucle**.

## Reglas de protección

- Nunca falsear Done, degradar pruebas o saltar permisos, seguridad o requisitos regulatorios reales para cumplir un plazo orientativo.
- Una investigación no necesita una tarea nueva salvo que tenga salida independiente; no crear un `ROADMAP.md`, `CHANGELOG.md` de seguimiento, recibo, gate ni diario paralelo.
- El WIP es una señal de dispersión, no un impedimento para desbloquear trabajo.
- Las nuevas prioridades, cambios de alcance, mutaciones de Backlog.md y asignaciones deben respetar la autoridad real del agente/usuario; la investigación y el trabajo técnico ya autorizado pueden continuar.
- Esta skill no supervisa procesos en segundo plano: el agente aplica la regla durante ejecuciones y revisiones con evidencias disponibles.

**Salida mínima:** `entrega pendiente | señal observable | hipótesis probada | decisión (CONTINUAR / REDUCIR / DESBLOQUEAR / CREAR_DESBLOQUEANTE / REPRIORIZAR / ESCALAR / CERRAR) | siguiente acción técnica | evidencia`. Registrarlo en la tarea actual mediante Backlog.md, no en un fichero nuevo.


## Objetivo completo: recuperación del flujo entre tareas

Cuando el usuario pide completar un objetivo o vaciar un ámbito del backlog, el
supervisor no debe detener el flujo por una tarea ocupada. Leer el objetivo y
los límites autorizados; usar la proyección `goal` del planificador existente
([coordinación](multi-agent-coordination.md)). Primero adoptar operaciones,
integraciones y evidencias válidas; después resolver los bloqueos causales y
ejecutar trabajo independiente. Un bloqueo de recurso, propiedad, autoridad,
artefacto, evidencia o entrega no es automáticamente una arista del DAG.

La proyección `flow.actions` es una lista ordenada de **propuestas**, no una
autorización ni un lote de efectos ejecutables. Cada acción debe pasar la
frontera que ya le corresponde. `dependencyBlockers` agrupa referencias
directas; `unlockImpact` cuenta descendientes objetivo únicos y expresa
impacto potencial, no tareas inmediatamente listas. Investigar desde la
entrega final hasta encontrar la condición realmente faltante. No reclamar
una tarea fuera del objetivo sin autoridad explícita.

Una espera conocida debe indicar evidencia, condición de reanudación, operación
nativa si existe y recursos que siguen reservados. No confundir PENDING con
RELEASE. Cuando el host confirme capacidad independiente, replanificar sin
reiniciar la operación. Si el mismo frontierDigest reaparece, evitar repetir
análisis semántico sin información nueva; seguir observando cambios reales
y respetar presupuesto. El digest no demuestra vigencia del tablero, del
contrato, de permisos ni de la ejecución.

Dos continuaciones equivalentes rechazadas sin evidencia material nueva son también estancamiento, aunque duren segundos. Reconciliar qué mecanismo de continuidad está activo; no repetir la solicitud de acceso humano ni el mismo diagnóstico. Una frontera sin acciones ejecutables o ya reconciliada sin cambio material permite finalizar la sesión con pendientes y condición de reanudación, sin modificar terminalStatuses, AC/DoD o prioridad. Si existe trabajo independiente autorizado y compatible, usar schedule-work; si no, esperar notificación nativa o intervención del operador, no otro turno ni polling. No convertir la pausa en un fallo del producto ni en una tarea nueva por defecto.

Si la causa requiere razonamiento técnico (dos intentos estériles, arista
sospechosa o alternativa material), delegar un Flow Resolver de solo lectura
si el host y la skill de delegación lo permiten. No exigirlo para esperas
conocidas, ni crear una tarea nueva por cada bloqueo.


Usar rootBlockers para elegir una investigación de causa compartida
antes de repetir diagnósticos por cada dependiente. Las raíces fuera de
alcance o de una instantánea observada requieren recuperar autoridad y
evidencia; no se consideran satisfechas. Las tareas finales explícitas
se difieren en el plan sin modificar el DAG. Las esperas por recursos
indican la condición de reanudación, no una hora inventada.

## Incumplimientos de validación: opción elegible, no dependencia

Cuando delivery-first-testing comunique corte o exceso, continuar entrega si garantías del destino están satisfechas y autorizadas; no reabrir por opcionales diferidos. Una propuesta de optimización puede incluir perfil/presupuesto objetivo, gateRef, coste comparable, presión CPU/RAM/I/O/locks, cobertura actual, oportunidades concretas, AC de ahorro y garantías a preservar. Dedupe por proyecto/gate/perfil/destino en el tablero existente, enriquecer tarea abierta. Modos disabled (nada), suggest (mostrar opción sin mutar), auto-optional/campaign (solo si usuario autorizó explícitamente y señal material corroborada; agrupar). Crear únicamente por CLI nativa autorizada, estado To Do y prioridad elegible, sin asignación automática a worker ni dependencia desde la entrega. No convertir una saturación aislada en tarea de adelgazamiento. Si falta una garantía realmente indispensable, tratar la causa técnica por workflow normal, no confundir con optimización. Las tareas opcionales solo entran al objetivo si el usuario las selecciona; el objetivo de vaciar backlog no amplía por sí solo esa selección.

Las tareas creadas con selección/auto-optional llevan la etiqueta nativa delivery:optional-optimization. ready_candidates.py y multi_agent_scheduler.py excluyen esa etiqueta por defecto incluso en drain-backlog; el host pasa selectedOptionalTaskIds (IDs explícitamente elegidos) en el snapshot/plan solo tras decisión del usuario. La etiqueta es una clasificación, no autoridad de claim. El planificador conserva candidatos de integración vivos y no libera reservas por excluir una tarea del objetivo. Si el resumen task-list omite labels, consultar task-view antes de escoger; no inferir selección. No añadir aristas de dependencia artificiales; una arista existente se investiga y se elimina solo con autoridad, no se ignora en el grafo.

Si existe delivery-first-testing, gate_optimizer.py puede producir proposal con dedupeKey, etiqueta, AC de ahorro, referencias y creationCandidate. Contrastar histórico comparable y autoridad del modo. No introducir un segundo tracker ni crear tarea si mode=suggest hasta elección; auto-optional/campaign solo si previamente autorizado. Crear o actualizar por CLI real y conservar fuera del objetivo de entrega hasta selectedOptionalTaskIds explícitos.

Para una materialización local realmente autorizada, usar [adaptador de optimización opcional](optional-gate-optimization.md), solo después de entrega y bajo exclusión del escritor existente. No ejecutar el resultado automáticamente.
