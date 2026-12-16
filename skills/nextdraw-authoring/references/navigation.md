# Siguiente enlace por estado observado

Desde el directorio de la skill, `python3 scripts/affordances.py -` lee JSON de stdin o acepta una ruta en lugar de `-`. Solo lee la observación y el [registro](lens-registry.json). Sin Python usa la [tabla de entrada](../SKILL.md). No hace falta pasar por el router en cada acción.

```sh
node scripts/nextdraw.mjs probe | python3 scripts/affordances.py - --intent deck --layout free
node scripts/nextdraw.mjs probe | python3 scripts/affordances.py - --intent deck --layout components
node scripts/nextdraw.mjs probe | python3 scripts/affordances.py - --intent diagram --layout free
echo '{"schema_version":1,"intent":"diagram","target":"live","available":["compose_diagram"],"anchor":true}' | python3 scripts/affordances.py -
```

| Campo | Hecho aportado por el host |
|---|---|
| `schema_version` | Entero 1 |
| `intent` | `draw`, `diagram`, `deck`, `component`, `insert`, `motion`, `edit`, `export`, `review` o `catalog`. La opción `--intent` lo fija al encadenar la sonda |
| `target` | `new` por defecto, `file` para un original existente o `live` para la sesión abierta |
| `available` | Si se omite, descubrir. Lista vacía si se comprobó la ausencia. Usar la salida de `probe`, nombres reales de herramientas y URI presentes, `cli.compose` si figura en la ayuda, `ui.canvas` o `ui.library` si se observaron. `build` es informativo |
| `anchor` | `true` solo si se inspeccionó un elemento apto en esa escena |
| `layout` | `free` para medidas fijas y textos independientes. En una presentación enlaza [marcos](lenses/deck.md) y [maquetación](lenses/precision.md). `components` con `deck` nuevo propone [plantillas](lenses/layout.md). Por defecto `auto` |
| `stage` | `start` por defecto. Tras observar el resultado, enviar `previewed`, `stale`, `refused`, `produced`, `verified` o `blocked` |
| `review` | Señal opcional de una comprobación pendiente. Elige una de las tres que se describen abajo |
| `need` y `available_skills` | Para [transferencia](handoff.md), necesidad concreta `architecture`, `course` o `ux` y lista de nombres instalados |

Lee `decision` y sigue solo el `href` relativo a la raíz de la skill de cada enlace `read-lens` pertinente. `consider-skill` usa el nombre descubierto. La recomendación es consultiva. Un enlace jamás concede permiso, acredita una ejecución o significa que haya que consumir el catálogo entero.

Con `intent=export` y `target=file`, `inspect-frames` abre [publicación](lenses/publish.md) si el motor ofrece las operaciones comunes. Comprueba después si hay marcos y las dependencias de los formatos pedidos. La sonda no comprueba Pillow, Inkscape ni Poppler. Un original abierto sigue en el host, incluso con `layout=components`.

## Elegir una comprobación pequeña

Envía el hecho observado, sin incluir la escena ni el informe de geometría completo.

```sh
echo '{"schema_version":1,"intent":"review","stage":"produced","review":"edgeThroughNode"}' | python3 scripts/affordances.py -
```

| Señal | Decisión | Siguiente comprobación en un archivo local |
|---|---|---|
| `edgeThroughNode` | `inspect-edge` | Repite `--inspect-id` para la flecha y el obstáculo del hallazgo. Revisa el trayecto además de los extremos |
| `free-text` | `verify-text` | Si falta comprobar la legibilidad del texto independiente, revisa su vista a tamaño de lectura. `boxFit: null` deja el ajuste sin evaluar |
| `oversize-preview` | `preview-frame` | Si la vista excede el límite de píxeles, usa `--frame ID --preview-png vista.png` para aislar el marco o `--max-width 1200 --preview-png mini.png` para reducir el conjunto |

Conserva el destino elegido. Las etapas `blocked`, `refused` y `stale` tienen prioridad. Mientras haya una señal pendiente, el router evita dar el trabajo por terminado. Tras comprobarla retira la señal y vuelve a indicar la etapa real.

Las tres señales enlazan a [revisión por ID](lenses/review.md). Para extender el registro añade la lente, enlázala desde la entrada, define la condición de selección y prueba disponibilidad, ausencia y fallo. [Evaluaciones](../tests/skill-evals.md).
