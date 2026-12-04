---
name: agent-context-audit
description: "Audita el contexto de un harness: carga fija, skills, herramientas, memoria y compactación. Úsala cuando se agota la ventana, se repiten compactaciones o se quiere reducir contexto con mediciones comparables."
metadata:
  version: "1.0.0"
---

# Auditoría del presupuesto de contexto

Localiza qué consume la ventana y propone el recorte reversible de mayor utilidad. La carga fija, el historial y las salidas de herramientas pueden contribuir; confirma la causa antes de modificar instrucciones o configuración.

## Contrato de medición

- Separa **carga fija**, **contenido bajo demanda** y **tamaño de fuentes**. La activación depende del harness y su versión; tener una skill en disco no demuestra que se cargue en cada petición.
- Registra bytes UTF-8 y palabras del texto, además de líneas. Los tokens del inventario son **estimaciones**; los contadores del proveedor requieren su semántica y cobertura. Los tokens recuperados de caché no equivalen a todo el contexto.
- Compara antes y después con el mismo método, alcance y versión. No presentes menos texto como ahorro de tiempo, dinero o tokens observados sin medirlo.
- Conserva políticas, permisos, aceptación, fuentes y trabajo pendiente. Si una regla parece redundante, verifica dónde seguirá disponible cuando aplique; un presupuesto no autoriza a eliminarla.
- Los cambios respetan la autorización existente y el alcance solicitado. Conserva respaldo al tocar configuración y un diff revisable de instrucciones. No actualices el harness, retires herramientas o desactives hooks como paso automático de diagnóstico.

## Selecciona la pregunta

| Situación | Referencia que cargar |
|---|---|
| Compactaciones repetidas o ventana agotada | [Diagnóstico](references/01-diagnostico.md) |
| Localizar carga fija y contenido bajo demanda | [Inventario](references/02-inventario.md) |
| Aplicar un recorte identificado con reversión | [Recetas](references/03-recetas.md) |
| Priorizar y comparar intervenciones | [Rúbrica](references/04-rubrica.md) |

Carga la referencia necesaria para la siguiente decisión. Si ya hay diagnóstico vigente, continúa desde él. La falta de un contador runtime se declara; no obliga a instalar herramientas ni bloquea un inventario estático útil.

## Inventario de solo lectura

Desde el directorio de esta skill:

```bash
python3 scripts/measure_context.py --project /ruta/al/proyecto --json
python3 scripts/measure_context.py --project /ruta/al/proyecto --skill-root /ruta/a/skills --json
```

`--skill-root` acepta una colección o una skill y puede repetirse. Añade `skill_sizes` con bytes, palabras, líneas, descripción y tokens estimados. Las fuentes `source-only` **no se suman** a los presupuestos de sesión: no consta que estén instaladas o activadas. El script no invoca el harness ni modifica configuración.

Para medir contexto real, usa una observación compatible del host/proveedor, con unidad y procedencia. Revisa todos los scopes relevantes antes de concluir que se retiró una fuente: configuración global, proyecto, plugins y perfiles pueden superponerse.

## Elegir y verificar el recorte

Prioriza carga observada, frecuencia y reversibilidad frente al riesgo de perder información. Una entrada con pocas líneas puede contener miles de palabras; las líneas sirven para navegación, no como prueba de ligereza. El cuerpo de una skill cuesta cuando se activa; su descripción puede formar parte del catálogo habitual.

Mueve recetas extensas a referencias locales y deja en la entrada el objetivo, los invariantes, la selección y el cierre. Escoge ayuda breve cuando baste; amplía solo para resolver una duda o error concreto. No conviertas una autoauditoría, una puntuación o una longitud orientativa en un gate previo al trabajo solicitado.

Entrega alcance, método, hallazgos con evidencia, recortes aplicados o propuestos y comparación verificable. Si solo mediste fuentes, dilo. La ausencia de evidencia de carga no significa consumo cero.
