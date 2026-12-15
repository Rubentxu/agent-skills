# Campaña local de NextDraw

Objetivo predeterminado de «Prepara y prueba NextDraw en segundo plano» en Linux. Instala solo lo necesario dentro del alcance autorizado, prueba el producto como usuario nuevo, comprueba el laboratorio y entrega mejoras priorizadas. Para otras webs, una acción concreta o una ejecución con un único proveedor, pasa al [laboratorio](background.md). Para sesiones aportadas usa [evidencia humana](sessions.md).

## 1. Identificar sin dirigir el recorrido

- Trabaja desde la carpeta de esta skill. Ejecuta `python3 scripts/campaign.py doctor`. Si el usuario reserva la GPU, añade `--cpu` al diagnóstico y a la ejecución. Identifica el proyecto del usuario, su origen, revisión y cambios pendientes con Git y metadatos de construcción. Evita leer tutoriales, incidencias, selectores y pruebas de la aplicación antes del primer intento. No abras su navegador ni captures el escritorio.
- Usa como `SOURCE` la ruta absoluta de un paquete local de confianza o del repositorio. La detección automática sin `--source` busca solo en el proyecto actual, sus padres e hijos o hermanos llamados NextDraw, incluidos los del repositorio de skills al lanzar desde esta carpeta. Si hay varias copias, prioriza la que corresponde al trabajo actual. Si no se distingue, pregunta solo por la ruta. No pruebes la web pública en su lugar.
- Para probar cambios sin confirmar necesitas una distribución de esa copia. El modo repositorio utiliza el commit, deja intactos los cambios y los excluye del alcance. Para un ZIP o directorio con manifiesto confirma revisión y procedencia. No pases todo el repositorio al servidor web.

## 2. Preparar solo lo pedido

La orden «prepara» incluye descargar dependencias locales del laboratorio y, si falta el paquete, compilar el proyecto de confianza. Comunica el coste de disco y red antes de la primera descarga. Sin esa petición o con «sin descargas» omite `--prepare`. Si faltan herramientas abre solo [preparar NextDraw](../installation.md#preparar-y-probar-nextdraw) y resuélvelo en el entorno de usuario. No uses sudo, cambies el sistema base, instales controladores, modifiques el producto ni publiques resultados.

Exige Podman rootless con cgroups v2. Usa la sesión de systemd del usuario. Devbox es opcional y no aísla el escritorio. Sin systemd usa la ejecución síncrona dentro de una tarea en segundo plano del agente si el host ofrece esa capacidad. Sin NVIDIA operativa, conserva la prueba en CPU y declara la carencia. No cierres otros procesos para liberar recursos.

## 3. Lanzar y seguir hasta el final

Usa el mismo intérprete de Python 3.10+ y las rutas de la skill instalada. Guarda el directorio absoluto que devuelve el lanzador.

```bash
OUT="$(python3 scripts/campaign.py run --source "$SOURCE" --prepare --background)"
python3 scripts/campaign.py wait "$OUT"
```

- Sin systemd ejecuta `python3 scripts/campaign.py run --source "$SOURCE" --prepare` como tarea de fondo del host. Conserva la ruta impresa, usa `status` y espera al proceso de esa tarea. Reserva `wait` y las órdenes de systemd para el modo `--background`.
- El lanzamiento encola una unidad temporal con prioridad reducida. Consulta `python3 scripts/campaign.py status "$OUT"` si necesitas retomar. `QUEUED` y `RUNNING` requieren seguimiento. En caso de error de envío, comprueba `status.json` y el gestor de usuario. En `UNKNOWN` verifica la unidad y sus registros. Nunca dupliques una campaña activa.
- El orden es preparación, controles en la demo, prueba inicial a ciegas, recorridos independientes y contraste asistido. Se ejecuta una sesión cada vez. Playwright controla un Chromium aislado. Qwen3-VL 4B decide en CPU. Dexter-1 0.8B usa la GPU para gestos cuando hay margen. No abras otros servicios ni añadas Holo salvo petición expresa y capacidad local verificada.
- Presupuesto predeterminado de 14 decisiones por recorrido, configurable con `--steps` entre 1 y 20. Respeta un límite menor si se pide. La admisión de GPU exige tres lecturas favorables antes de cada sesión. La carga puede cambiar después. Si el primer intento de un modo falla pero hubo interacción real, conserva ese fallo y recoge evidencia del producto. Si la GPU se bloquea, omite las sesiones restantes de Dexter y sigue con el modo CPU previamente comprobado. Deja constancia de la cobertura real de cada modo. Si interfiere, detén solo esta unidad con `systemctl --user stop "$(basename "$OUT").service"`. Verifica su cierre y conserva la evidencia parcial.
- Los resultados quedan en `${XDG_STATE_HOME:-$HOME/.local/state}/ux-research/campaigns/`. No entregues los registros en bruto. Al terminar, incluso con salida distinta de cero, abre solo la [revisión de campaña](campaign-review.md). La tarea del agente termina al revisar y comunicar resultados, nunca al lanzar la unidad.
