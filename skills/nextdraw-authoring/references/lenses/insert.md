# Insertar contenido ya estructurado

Si la fuente ya es un flujo Mermaid o una tabla, aprovecha el conversor del editor. Localiza la acción de inserción correspondiente, revisa el recuento en la vista previa y confirma que se crearon objetos editables. Conserva la fuente para regenerar. En las versiones donde se ofrezca pegar como texto, comprueba el resultado elegido.

## Mermaid

El importador de referencia admite `flowchart` o `graph` en direcciones `LR`, `TD` o `TB`. Prueba primero el caso mínimo con sus rótulos.

```text
flowchart LR
A[Pedido] --> B{Stock}
B -->|Sí| C[Reservar]
B -->|No| D[Avisar]
```

No entregues código pegado como si fuese el diagrama. Si hay `subgraph`, secuencias u otro tipo no admitido, usa [composición explícita](diagram.md) con los límites y relaciones originales o conserva la fuente indicando lo que falta. No suprimas una agrupación sin avisar.

## Datos y curvas

En Insertar gráfico comprueba cabecera, etiquetas, unidades y número de series. Elige barras para comparar categorías o líneas para una evolución con orden significativo. Datos de ejemplo para contrastar la importación.

```text
Día,Pedidos
Lunes,8
Martes,12
Miércoles,9
```

Compara los valores originales con las marcas del gráfico. No corrijas valores ambiguos ni interpretes una ausencia como cero. Para una curva usa la herramienta de gráficas matemáticas y funciones admitidas, por ejemplo `sin` en una línea. Revisa dominio, escala y discontinuidades.

Para ilustrar el movimiento sobre una función, si el editor ofrece StoryLab, prueba una receta como esta.

```text
sin
domain=0..3.14159265
decimals=2
```

Verifica el [recorrido](motion.md) aparte del dibujo. [Entregar y reabrir](../delivery.md).
