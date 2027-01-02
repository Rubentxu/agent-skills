# ¿Cómo medir el proyecto en lectura?

Ejecuta los comandos desde la raíz de la skill salvo indicación distinta.

## Inventario de solo lectura


```bash
python3 scripts/measure_context.py --project /ruta/al/proyecto --json
python3 scripts/measure_context.py --project /ruta/al/proyecto --skill-root /ruta/a/skills --json
```

`--skill-root` acepta una colección o una skill y puede repetirse. Añade `skill_sizes` con bytes, palabras, líneas, descripción y tokens estimados. Las fuentes `source-only` **no se suman** a los presupuestos de sesión: no consta que estén instaladas o activadas. El script no invoca el harness ni modifica configuración.

Para medir contexto real, usa una observación compatible del host/proveedor, con unidad y procedencia. Revisa todos los scopes relevantes antes de concluir que se retiró una fuente: configuración global, proyecto, plugins y perfiles pueden superponerse.
