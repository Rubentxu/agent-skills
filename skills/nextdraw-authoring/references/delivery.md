# Comprobar y entregar

Para varias diapositivas o figuras reutilizables sigue [publicación por marcos](lenses/publish.md). Conserva el editable, el guion si existe y `regions.json` para regenerar vistas.

## Elegir la evidencia según el objetivo

| Resultado | Comprobación suficiente |
|---|---|
| Dibujo | Abrir de nuevo, distinguir el foco, comprobar capas, contraste, recortes y al menos una pieza seleccionable si hay editor |
| Diagrama | Confirmar etiquetas legibles, cantidad, sentido y extremos ligados de las relaciones, incluida una bifurcación cuando exista |
| Presentación | Comparar el orden pedido, títulos, marcos y pertenencia de sus hijos. Revisar cada vista a tamaño de lectura. Acreditar navegación solo si se recorrió |
| Edición | Contrastar cambio previsto frente a escena anterior, vínculos y elementos que debían permanecer |
| Movimiento | Reproducir o muestrear momentos distintos y verificar la asociación con la escena guardada |

El [adaptador](runtime.md) serializa y reabre en otra sesión del motor. `reopened:true` describe esa comprobación. Revisa la vista derivada o el editor además de los datos. `geometry.count` puede incluir superposiciones intencionadas y un valor cero puede coexistir con texto cortado. Si el destino es SVG, abre el SVG original en su visor de destino. Algunas versiones desplazan rótulos centrados y algunos visores pintan de negro fondos transparentes. La vista `--preview` compensa esos casos y ajusta la fuente de respaldo. Identifícala como derivada si la entregas.

## Acotar la revisión

- Consulta `geometry.count`, `sample` y `capped` para los hallazgos del motor. `actionable` conserva los pendientes. `contacts` separa únicamente avisos de arista común exacta entre rectángulos sin giro. `intentional` separa las parejas explícitas `--allow-overlap '["banda","caja"]'`. Repite la opción solo para otros solapes confirmados. Conserva los avisos originales y revisa `actionableSample` si aparece. `unsupported` o `capped` implican cobertura incompleta.
- Usa `--inspect-id cambio` para obtener solo la figura y su etiqueta vinculada en `layout`. Repite la opción para otro ID. `--inspect` lista toda la escena. La geometría sigue cubriendo el documento. `bounds` da la posición y tamaño efectivos tras reabrir. En textos compara `originalLines` y `lines` para descubrir saltos añadidos. `owner` identifica el contenedor. `boxFit` compara las cajas de una etiqueta y su rectángulo sin rotación. `outside` pide revisión, `inside` solo acredita encaje geométrico y `null` indica que no se pudo evaluar. Para texto libre revisa el resultado visualmente.
- Usa `--preview-png "$DEST/vista.png"` para inspeccionar con Inkscape. La vista derivada también aproxima el centrado vertical de etiquetas ligadas de una línea cuando detecta la desviación de 0.21.0. No altera el editable ni acredita el resultado del navegador. Evita repetir la imagen si solo ha cambiado un dato ajeno a la presentación.

## Elegir un formato

- Conserva el editable `.nextdraw`. En el editor usa Guardar y comprueba la descarga. El autoguardado del navegador no es un fichero entregado. Para PNG o SVG usa el control de exportación si está presente. Revisa si está exportando solo la selección.
- En CLI usa `nextdraw-cli export escena.nextdraw --plan` para conocer pérdidas. Si procede, `nextdraw-cli export escena.nextdraw --format svg --out escena.svg`. Para interoperabilidad selecciona `--format excalidraw` y la conversión anunciada que mejor conserve lo pedido. Explica las pérdidas y conserva la fuente.
- En MCP anuncia con `export_diagram` y `{"format":"svg","dryRun":true}`. Para obtener el documento elige `json` si lo admite. Tras confirmación y control de revisión pide la producción. Verifica `produced`, contenido y digest si se ofrece. Guarda los bytes autorizados en un destino nuevo y comprueba el archivo. Un recibo sin bytes ni fichero recuperable no completa la entrega.

## Si falla

| Observación | Acción |
|---|---|
| `stale_plan`, `revision_stale`, `revision_mismatch` | [Releer](lenses/edit.md) el estado afectado y generar un plan vigente |
| `operation_replayed` o `replayed` | Buscar el resultado existente y compararlo antes de crear más objetos |
| `key_collision` o `conflict` | Inspeccionar identidades y conservar el trabajo previo |
| Rechazo de campos, tamaño o maquetación | Consultar el detalle, corregir el campo o dividir por significado |
| `view_only`, `not_authorized` o `confirmation_required` | Respetar el límite, conservar la propuesta y aclarar el permiso pendiente |
| Importación con incidencias | Mantener el original y examinar el informe. No declarar equivalencia ni descartar información sin avisar |

Entrega el enlace o ruta del documento, cómo abrirlo y una frase con lo comprobado y lo pendiente. Usa PASS, FAIL, NOT_RUN o N/A por dimensión cuando haga falta para un informe. Detente si el objetivo está demostrado o ya no hay una acción útil permitida.

Para cruces, solapes deliberados, medición de tinta o una vista de un solo marco, consulta [revisión por ID](lenses/review.md).
