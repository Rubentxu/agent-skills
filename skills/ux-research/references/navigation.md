# Navegación por señales observadas

Si conoces el siguiente paso, sigue la [entrada](../SKILL.md). Para una integración programática, ejecuta desde la skill `python3 scripts/affordances.py -` y pasa una observación JSON por stdin. También admite una ruta. Solo lee esa entrada y el [registro local](lens-registry.json). Sin Python, usa la tabla de la entrada.

| Campo | Valores |
|---|---|
| schema_version | 1 |
| intent | explore, sessions, handoff, adapters, background, campaign o catalog |
| surface | unknown por defecto, interactive, recording, static o unavailable |
| stage | first por defecto, attempted o checked |
| medium | general por defecto o canvas |
| budget | exhausted cuando no queda tiempo. La omisión no certifica presupuesto ni autoriza gastos |
| need | Solo para handoff. regression, diagnosis, implementation, planning, fresh-context, review o decision |
| available_skills | Lista opcional de nombres verificados por el host |

La salida contiene decision, advisory y _links. Seguir un enlace local read-lens cuando resuelva la duda actual. consider-skill sugiere un proveedor disponible ante una transferencia expresa. Nunca abre herramientas ni escribe en el proyecto. catalog enumera los recursos y no corresponde al recorrido habitual.

Para el [primer intento](../examples/first-use.json) la salida propone journey. Tras interactuar, cambia stage a attempted para contrastar el lienzo. Con evidencia suficiente o un límite documentado, checked sugiere report. Son observaciones del llamador, no certificaciones. Sin superficie, desconocido dirige a descubrimiento y ausencia constatada a declarar el límite. Una grabación no activa acciones en vivo.

Para elegir o instalar un conector, pasa `{"schema_version":1,"intent":"adapters"}`. El router devuelve [adaptadores locales](lenses/adapters.md) sin abrir navegador, consultar servicios ni leer la solución de la tarea. La ejecución es explícita y opcional.

Para una prueba autónoma sin ocupar el escritorio, pasa `{"schema_version":1,"intent":"background"}`. En el primer paso con superficie desconocida o interactiva, sigue [laboratorio](lenses/background.md). Un lanzamiento no cuenta como intento. Tras observar acciones usa `stage: attempted` con `surface: interactive` y, para gestos en lienzo, `medium: canvas`. Las grabaciones y las capturas conservan su ruta de evidencia. Con el presupuesto agotado solo se ofrece el informe. El descubrimiento nunca arranca el laboratorio.

Para una prueba integral de NextDraw usa `{"schema_version":1,"intent":"campaign"}`. Sigue solo [campaña](lenses/campaign.md). Al terminar la ejecución, incluso si queda bloqueada, `stage: attempted` dirige a [revisión](lenses/campaign-review.md). Solo tras contrastar y documentar, `checked` dirige al informe. La cola, el diagnóstico y la demo no prueban el producto. Las restricciones de superficie y presupuesto prevalecen.

## Resumir un recorrido

Para una traza ya autorizada y minimizada, `python3 scripts/journey.py -` o [ejemplo sintético](../examples/observations.json). Procesa una sesión por entrada. source indica human, agent, fixture o unknown. assisted marca si hubo ayudas. Cada evento significativo incluye id único, action (open, close, click, key, drag, scroll, type u other), target, before y after como identificadores opacos. Usa caracteres ASCII alfanuméricos, guion o guion bajo, hasta 48 caracteres. ms es opcional, entero relativo y no decreciente. Omite campos sensibles, texto tecleado, enlaces, imágenes y contenido del documento. Los identificadores opacos los elige quien prepara la traza. La herramienta no anonimiza datos.

El intervalo entre primer y último evento queda desconocido si falta un extremo. El recuento excluye todo lo no registrado. Dos clics sucesivos sobre el mismo destino sin diferencia de estado y un regreso A→B→A son **candidatos** con referencias a eventos. Pueden corresponder a un doble clic, una tarea deliberada o estados demasiado gruesos. Verifica los fotogramas antes de atribuir un problema. No deducir emociones, satisfacción, duración humana, éxito o defecto a partir de estas señales.
