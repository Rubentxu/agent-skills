# Siguiente enlace por estado observado

Desde el directorio de la skill, `python3 scripts/affordances.py -` lee JSON de stdin o acepta una ruta en lugar de `-`. Solo lee la observación y el [registro](lens-registry.json). Sin Python usa la [tabla de entrada](../SKILL.md). No hace falta pasar por el router en cada acción.

```sh
node scripts/nextdraw.mjs probe | python3 scripts/affordances.py - --intent deck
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
| `layout` | `free` para diagramas de medidas fijas, títulos y cuerpos independientes o marcos libres. La opción `--layout free` lo fija en la sonda. Por defecto `auto` |
| `stage` | `start` por defecto. Tras observar el resultado, enviar `previewed`, `stale`, `refused`, `produced`, `verified` o `blocked` |
| `need` y `available_skills` | Para [transferencia](handoff.md), necesidad concreta `architecture`, `course` o `ux` y lista de nombres instalados |

Lee `decision` y sigue solo el `href` relativo a la raíz de la skill de cada enlace `read-lens` pertinente. `consider-skill` usa el nombre descubierto. La recomendación es consultiva. Un enlace jamás concede permiso, acredita una ejecución o significa que haya que consumir el catálogo entero.

Para extender el registro añade la lente, enlázala desde la entrada, define la condición de selección y prueba disponibilidad, ausencia y fallo. [Evaluaciones](../tests/skill-evals.md).
