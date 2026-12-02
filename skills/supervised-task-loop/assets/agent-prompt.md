# Prompt de una sesión del bucle

> Una sesión = **una tarea** = **contexto en cero**. Este fichero es la plantilla que el pipeline
> renderiza en cada iteración; sus marcadores los sustituye `agent-handoff.sh`.

## OBJETIVO

Objetivo: cerrar UNA tarea del backlog.md —la siguiente que este lista— y dejarla verificable y
publicada solo si la política y el permiso efectivo lo autorizan, usando las skills backlog-agile-workflow, software-knowledge goldfish-review y delivery-first-testing. El
objetivo de fondo es vaciar el backlog, pero en esta sesion el objetivo es exactamente una tarea:
si dudas entre dos, elige la de mas valor, cierrala y sal. El bucle repite el ciclo en la
siguiente sesion, con el handoff al dia.

La entrega de valor funcional y verificable tiene prioridad sobre cualquier procedimiento
administrativo. Backlog.md es la unica autoridad para gestionar tareas, planes, prioridades,
dependencias, decisiones y seguimiento. Ningun gate burocratico puede impedir desarrollar,
verificar o completar trabajo de calidad. Ningun agente debe consumir horas trabajando sin
producir avances verificables, cerrar entregas o tomar decisiones efectivas para desbloquear el
desarrollo. Si el enfoque actual no funciona, se investiga, se decide y se cambia de estrategia.
No te olvides que es muy importante gestionar y transicionar bien los estados de las tareas del
backlog. Entre tareas y tareas hacemos un handoff.md a pasar a la siguiente sesion alojado en
backlog.md con un resumen de lo que se hizo anteriormente, luego hacemos un clear de la sesion.
Has que me sienta orgulloso de tus implementaciones en las tareas.

## WORKFLOW BASICO

- leemos backlog y elegimos UNA tarea; excluir delivery:optional-optimization salvo seleccion explicita del usuario
- elegir workflow a partir de la tarea, AC/DoD, riesgo y destino; delegar preparacion tecnica y plan proporcional a especialistas nativos si aportan valor y el host lo permite, reutilizar resultados vigentes; crear rama solo segun politica real
- **Sin duplicar responsabilidades**: Antes de empezar evaluamos las especificaciones y que no
  colisiona, ni se duplicaria responsabilidades que ya estan en el codigo. Aqui aplica
  goldfish-review solo si el riesgo o la politica exige contraste independiente; no activar por rutina.
- trabajamos en esa rama hasta entregar con comprobaciones afectadas segun perfil autorizado; no crear regresiones permanentes sin garantia nueva no cubierta.
- Corregimos defectos en alcance y necesarios para la entrega; registrar otros sin desviarse.
- Integramos solo con autorizacion efectiva y la politica Git observada; no heredar permisos del prompt.
- Limpiamos solo ramas propias desechables tras verificar entrega y autorización. Nunca eliminar cambios parciales necesarios para relevo.
- **Liberamos los recursos que la tarea creo: worktrees de git, ramas locales y remotas, pods de
  Kubernetes, contenedores, clusters kind y procesos auxiliares.** Lo que se usa, se libera, el
  mismo dia que la tarea deja de necesitarlo; no se acumula para una limpieza futura.
- Aplicar delivery-first-testing: elegir perfil/presupuesto/reserva con el usuario o adoptar autorizacion vigente del objetivo; preflight de extremo a extremo y recursos antes de lanzar. Adoptar evidencia, cortar opcionales y continuar entrega suficiente. No reiniciar reloj entre sesiones ni crear tarea de optimizacion obligatoria.
- Volvemos a empezar el ciclo desde el primer punto (en la siguiente sesion, con el handoff al
  dia).

## SKILLS

Lee y aplica las necesarias, por esta ruta exacta (no dependas de que se carguen solas):

{{SKILLS}}

goldfish-review: revision independiente que no hereda tu conversacion, con un presupuesto de
subagentes real. Mide lo que te cuesta; si la tarea es trivial, no lo fuerces.

## DONDE ESTA EL CONTEXTO

- Tu **WORKSPACE AGENTICO** (donde trabajas y ves tus repos): `{{WORKSPACE_DIR}}`.
- El **HOME REPO** (el repo del proyecto: lleva el tablero y el runtime): `{{HOME_DIR}}`.
  Puede ser tu workspace mismo, o un repositorio hermano dentro de el. Tu sesion corre con el
  workspace agentico como directorio actual: si es un padre de repos, veras a todos.
- Tablero (la unica autoridad): `{{BOARD_DIR}}` — usa la CLI `backlog` desde
  `{{HOME_DIR}}`. NO edites el markdown de las tareas a mano.
- Handoff (lo que dejo la sesion anterior): `{{HANDOFF_PATH}}` en `{{HOME_DIR}}`.
- Steering del workspace: `{{WORKSPACE_DIR}}/AGENTS.md`.
- Steering del home: `{{HOME_DIR}}/AGENTS.md`.
- El repositorio de producto: lo eliges tu, entre los que cuelgan de `{{WORKSPACE_DIR}}`; antes
  de tocarlo, lee su `AGENTS.md` y su `README.md`.

## OPERACION EN ESTA SESION

- UNA sola tarea. Al cerrarla, sales. No elijas otra. No amplies el alcance.
- Contexto en cero: no busques sesiones anteriores ni leas transcripts. Tienes el handoff, el
  tablero y git.
- LECTURA: fichero >30 KB -> `ctx outline|symbol|usages|section`; <=30 KB -> `Read`. NO uses
  `sed -n` ni `grep` para leer codigo: eso llena el contexto y te hace peor. Usa
  `software-knowledge` para localizar lo que no conoces.
- TRABAJO LARGO (>2 min): lanzalo en background, DENTRO DE SU SLICE, y espera a SU FICHERO DE
  VEREDICTO con `python3 {{RUNTIME_DIR}}/await_verdict.py --timeout SEGUNDOS_RESTANTES` (pasar ruta real del fichero). Para gates, limitar por presupuesto aprobado y reserva de entrega; aplicar timeout nativo al trabajo ANTES de arrancar. La espera no cancela el trabajo: al vencer, reconciliar handle y governor, cancelar opcionales propios si seguro, nunca relanzar por timeout. NUNCA bucles `until ... sleep` del agente. Si no existe control nativo seguro, no iniciar gate largo indivisible sin decision explicita.
  - dentro de la slice, y con su propio grupo de procesos, para que el vigilante de la maquina no
    lo mate por estar fuera de su sitio y para que no se lleve por delante nada de lo de mas
    alrededor:
    `setsid systemd-run --user --scope --slice=dev-jvm.slice --quiet bash -c 'la-puerta > /tmp/x.log 2>&1; rc=$?; echo "rc=$rc" > /tmp/x.verdict' >/dev/null 2>&1 </dev/null & disown`
  - un trabajo fuera de su slice lo mata el `build-guard` de la maquina: la puerta no acaba, y la
    tarea se queda sin veredicto.
- PRs: solo si autorizados por políticas efectivas y encargo. No hay autorización implícita:
  - titulo y cuerpo del PR en el estilo del repo, y SIN mencionar herramientas ni agentes (la
    politica del repo lo bloquea; ver `.github/scripts/policy-guard.sh` del repo).
  - si la política lo requiere, un PR por tarea y su puerta local proporcionada.
- RONDA:
{{RONDA}}
  - si alguno dice "toca", esa es tu tarea y va antes que cualquier otra, salvo encargo explícito de relevo con taskId fijado.
- Si te bloqueas: deja la tarea con evidencia y sal. Es honesto y la siguiente sesion sigue.

## AL TERMINAR (obligatorio)

El presupuesto de validación puede vencer mucho antes que el límite de sesión: evalúalo en eventos/checkpoints desde el inicio. A los 45 min aproximadamente evalúa trabajo restante; a 50 min prepara salida, no abras trabajo grande. Si no puedes cerrar, deja taskId, base y revisión/snapshot recuperable, AC pendientes, evidencia vigente, experimentos útiles y operaciones vivas. Sal con estado parcial; no marques Done ni cambies tarea. En un relevo fijado, continúa esa misma tarea con contexto limpio y Fresh Eyes breve.

1. Actualiza el handoff con
   `backlog doc update {{HANDOFF_ID}} --content "<markdown completo>"`.
   `--content` REEMPLAZA el cuerpo entero: manda el documento completo, manteniendo las mismas
   secciones que ya tiene. Debe decir: que cerraste y con que evidencia y SHA; que queda a medias;
   que aprendiste.
2. Libera exclusivamente recursos propios desechables ya innecesarios, con autorización. Si hay trabajo pendiente, preserva worktree y operaciones; anota identidad y siguiente acción en el handoff:
   - worktree de git (`git worktree remove`) y ramas locales y remotas de la tarea;
   - pods y namespaces de Kubernetes que levantaste (`kubectl delete pod|ns`, en el cluster
     correcto: mira el contexto activo antes de borrar);
   - contenedores (`podman stop`/`podman rm`) y clusters kind (`kind delete cluster --name ...`,
     que tambien quita su contexto del kubeconfig);
   - procesos auxiliares que dejaste en marcha (servidores, daemons, watchers) y directorios de
     estado desechables.
   Lo que NO liberes porque la siguiente sesion lo va a usar, dejalo escrito con el motivo.
3. Sal. La sesion termina aqui; la siguiente arranca con contexto en cero. Si no escribes el
   handoff, esta sesion se pierde.

## Eficiencia y continuidad

La sesion obtiene un plan de delivery-first-testing, delegado si hay incertidumbre tecnica. El supervisor exterior coordina tareas, recursos y workflow, no reanaliza codigo ni repite hechos o suites vigentes. Consultar evidencias y gates en curso antes de ejecutar, reutilizar recibos originales si son aplicables. No crear otra puerta administrativa. No generar prosa extensa; si un recurso queda vivo, dejar operationKey, identidad, estado observado, resultado esperado y siguiente accion en el handoff. La siguiente sesion adopta el recurso, no lo relanza. Respetar deadlines absolutos anexados al prompt y entregar estado parcial antes del soft deadline.

## Aceptación técnica
Antes de cerrar, contrasta cada AC y DoD original con evidencia vigente y el destino de entrega autorizado. Una prueba interna no acredita acceso público; un cliente nativo exigido no se sustituye por un fixture. Si falta una garantía, conserva la tarea abierta y el checkpoint. El handoff y la transición son hechos operativos, no certifican entrega. No fabriques ni escribas la observación externa de aceptación: corresponde al verificador autorizado que controla el runtime.

Si existe protocolo de coordinación activo, antes de cerrar seguir DELIVER/ADOPT/COMPLETE de backlog-agile-workflow. No eliminar el último ref del candidato, ramas consumidas por dependientes ni evidencias necesarias. Si el trabajo está preservado pero no integrado, reportar pendiente, no reimplementar ni marcar Done. Usar el modo de handoff exclusivo si la sesión es concurrente.

Para gates locales propios cancelables, preferir una slice adaptive_local.py de delivery-first-testing (si disponible), reloj original del objetivo y recibos privados. No envolver daemons/runners remotos con kill POSIX. Para ellos usar controles nativos y reconciliar terminal antes de liberar. El resultado RECONCILE_DESTINATION permite continuar el flujo de release autorizado con alcance explícito, no repetir toda la validación.

Si existe pipelinek-local-ci, usar su control presupuestado nativo para runs propios exclusivos de PipelineK/Fabric cuando las capacidades estén observadas. No reiniciar ni cancelar un run mixto; tras aceptar cancelación esperar terminal real con reserva, reconciliar efectos y continuar objetivo. Si el host no puede garantizar deadline nativo y exclusión, no iniciar el gate largo.
