# ¿Qué fuentes y unidades son comparables?

## Contrato de medición

- Separa **carga fija**, **contenido bajo demanda** y **tamaño de fuentes**. La activación depende del harness y su versión; tener una skill en disco no demuestra que se cargue en cada petición.
- Registra bytes UTF-8 y palabras del texto, además de líneas. Los tokens del inventario son **estimaciones**; los contadores del proveedor requieren su semántica y cobertura. Los tokens recuperados de caché no equivalen a todo el contexto.
- Compara antes y después con el mismo método, alcance y versión. No presentes menos texto como ahorro de tiempo, dinero o tokens observados sin medirlo.
- Conserva políticas, permisos, aceptación, fuentes y trabajo pendiente. Si una regla parece redundante, verifica dónde seguirá disponible cuando aplique; un presupuesto no autoriza a eliminarla.
- Los cambios respetan la autorización existente y el alcance solicitado. Conserva respaldo al tocar configuración y un diff revisable de instrucciones. No actualices el harness, retires herramientas o desactives hooks como paso automático de diagnóstico.

## Selecciona la pregunta

| Situación | Referencia que cargar |
|---|---|
| Compactaciones repetidas o ventana agotada | [Diagnóstico](01-diagnostico.md) |
| Localizar carga fija y contenido bajo demanda | [Inventario](02-inventario.md) |
| Aplicar un recorte identificado con reversión | [Recetas](03-recetas.md) |
| Priorizar y comparar intervenciones | [Rúbrica](04-rubrica.md) |

Carga la referencia necesaria para la siguiente decisión. Si ya hay diagnóstico vigente, continúa desde él. La falta de un contador runtime se declara; no obliga a instalar herramientas ni bloquea un inventario estático útil.
