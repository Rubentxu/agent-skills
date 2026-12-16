# Preservar el resto del trabajo

1. Confirma la identidad del documento, el objetivo y la revisión vigente. Localiza objetos concretos por nombre, texto, grupo, marco o relación. Si hay homónimos, usa el vecindario o aclara la selección. Respeta bloqueos, grupos y trabajo concurrente.
2. Guarda un punto de comparación autorizado. En un archivo usa una copia nueva. Para ampliarlo con nodos, `compose --base` en el [adaptador](../runtime.md) o `nextdraw-cli compose` con `--out`. Para modificar texto o estilo prefiere las acciones del editor. En una copia JSON sencilla conserva IDs, enlaces, recursos, elementos desconocidos y metadatos. No reconstruyas todo ni edites un original complejo a ciegas.
3. En [MCP](../mcp.md) previsualiza acciones compatibles con el esquema observado. `relabel` edita metadatos como `name` o `alt`. Para cambiar el texto visible identifica la etiqueta ligada y usa una operación de texto real o edítala en la UI. Para una punta o un codo identifica antes la flecha y su extremo o segmento en la revisión actual.
4. Si el usuario pidió solo una vista previa, entrega el plan y detente. Antes de aplicar controla que propuesta, documento, permisos y revisión sigan vigentes. No inventes confirmaciones. Si cambió la revisión, invalida el plan, vuelve a identificar solo los objetos afectados y previsualiza de nuevo.
5. Tras un rechazo parcial de un lote, inspecciona el estado antes de reintentar. No ejecutes un deshacer global sobre una escena compartida. En CLI, si está disponible, `nextdraw-cli diff base.nextdraw resultado.nextdraw` acota las diferencias. Reabre y compara también los objetos que debían permanecer intactos.

[Revisión y entrega](../delivery.md) · [Diferencias entre superficies](../discovery.md)
