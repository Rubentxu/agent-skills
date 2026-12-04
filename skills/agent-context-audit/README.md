# agent-context-audit

Audita y recorta el presupuesto de contexto de un harness de agente (Claude Code y compatibles).

## Qué resuelve

La carga fija, el historial y las salidas de herramientas compiten por la ventana. Si la
carga fija ya ocupa gran parte del presupuesto, compactar la conversación puede dejar poco
margen de trabajo. La auditoría distingue estas fuentes antes de proponer cambios.

## Cuándo usarla

- El agente "compacta y no avanza", o repite compactaciones muchas veces por hora.
- Se queda sin ventana a mitad de una tarea.
- Quieres saber **qué** consume el contexto de un harness, con cifras.
- El contexto se llena de golpe y no sabes por qué.

## Modos

| Modo | Para qué |
|---|---|
| `diagnose` | Confirmar el bucle de compactación y localizar la carga fija |
| `inventory` | Saber qué carga siempre y cuánto |
| `recipe` | Aplicar un recorte concreto con su reversión |
| `score` | Comparar dos estados con una rúbrica común |

## Script de medición

```bash
python3 scripts/measure_context.py --project /ruta/al/repo
python3 scripts/measure_context.py --project /ruta/al/repo --json
python3 scripts/measure_context.py --project /ruta/al/repo --skill-root /ruta/a/skills --json
```

Sólo lee. Devuelve el inventario dividido en **always-on** (se paga cada turno) y **on-demand**
(sólo al invocarse), los servidores MCP declarados y en qué scope, los hooks por evento, y un
aviso cuando un servidor MCP está declarado en más de un sitio.

`--skill-root` acepta una skill o una colección y puede repetirse. El campo `skill_sizes`
incluye bytes UTF-8, palabras, líneas, palabras de descripción y tokens **estimados**. Las
fuentes `source-only` no se suman a los presupuestos: no se ha observado su instalación ni
activación. Una entrada con pocas líneas puede contener miles de palabras. La reducción de
fuentes no demuestra por sí sola ahorro de tokens runtime, coste o tiempo.
Una fuente ilegible conserva tamaños `null`, estado `UNKNOWN` y aviso; un archivo vacío
leído correctamente sí mide cero. El inventario continúa con las demás fuentes.

## Lo que esta skill hace y no hace

**Hace**: medir, distinguir carga fija de historial, proponer recortes reversibles por
prioridad, y avisar de los errores de scope que hacen que un "arreglo" no funcione.

**No hace**: reescribir la política de un repositorio sin criterio, subir el umbral de ventana
como si fuera un ahorro de tokens, ni contar como bloat el cuerpo de una skill que sólo carga
al invocarse.

## Referencias

- [`references/01-diagnostico.md`](references/01-diagnostico.md) — detectar el bucle y medir la carga fija real
- [`references/02-inventario.md`](references/02-inventario.md) — qué carga, en qué scope y a qué coste
- [`references/03-recetas.md`](references/03-recetas.md) — recortes por fuente, con reversión
- [`references/04-rubrica.md`](references/04-rubrica.md) — filtros de recorte, puntuación y severidad

## Créditos

Los filtros de recorte y la rúbrica adaptan `usage-audit` de `mathews-tom/armory` (derivada de
la guía `context-audit` de Claude Code Context Cleanup Guide, 2026). La separación
always-on/on-demand sigue la práctica de `ctxweight` (GonzaloPeriane) y `context-checkup`
(eai-org/agent-toolkit).
