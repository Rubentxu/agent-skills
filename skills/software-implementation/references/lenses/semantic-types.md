# Tipos y lenguaje del dominio

Enumera ejemplos válidos y uno que debería ser imposible. Rastrea dónde se crea el valor, en qué unidad viaja y qué decide su consumidor. Busca primero el tipo canónico del contexto.

- Si una cadena puede ser ID, alias o ruta, resuelve la ambigüedad en la entrada y entrega una identidad validada al dominio.
- Si se mezclan ticks y órdenes de usuario, distingue unidades y centraliza la conversión versionada.
- Si una respuesta rota borra el último resultado, distingue datos válidos vacíos, inválidos y ausentes. Si dos booleanos se contradicen, expresa los estados mediante variantes excluyentes.

Evita envoltorios sin invariante. En lenguajes dinámicos utiliza validación en el límite y representaciones idiomáticas. Comprueba lectura histórica, ida y vuelta y diagnóstico del valor inválido. Mantén el formato público mientras no haya migración autorizada.
