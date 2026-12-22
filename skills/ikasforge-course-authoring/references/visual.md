# Lente Visual: diagramas y recursos offline

**Intención que la activa:** que una lección o exposición se entienda mejor con un diagrama o una imagen que funciona sin red, dentro del renderizador del producto.

**Hechos que la habilitan en ejecución:** el renderizador de la versión efectiva consume el contenido — una capacidad de renderizador anunciada disponible en [descubrimiento](discovery.md) es la señal, y la validación sin errores de fence es la prueba — y los recursos referenciados viven dentro del artefacto con rutas relativas.

**Salida esperada:** diagramas que renderizan sin conexión o degradan a su fuente visible de forma declarada, e imágenes locales confinadas al paquete. Nunca un recurso que solo funciona en la máquina del autor.

## Diagramas Mermaid offline

- Un bloque con lenguaje `mermaid` lleva la fuente literal del diagrama; el motor se sirve vendorizado con el renderizador, sin CDN ni descarga en destino. Por eso el mismo contenido renderiza igual en Studio, en VS Code y en una exportación desconectada.
- El Core impone un presupuesto de complejidad: un diagrama vacío o por encima del presupuesto no se renderiza y se muestra su fuente. Es una degradación honesta y visible, no un error opaco; reduce el diagrama o pártelo en dos antes que luchar contra el presupuesto.
- La fuente del diagrama es contenido legible para el alumno aunque el renderizado falle. Escribe diagramas cuyo texto, sin dibujo, siga explicando la relación que importa.

## Diagramas sencillos y dibujos reutilizables

Para una relación estática con pocos nodos —tres nodos es el caso de referencia—, un fence `mermaid` sencillo es el medio preferente: se lee sin renderizador y se mantiene en la fuente. Elige el diagrama solo cuando la ficha de [Director](director.md) declara una relación que debe percibirse de una vez; si lo que debe percibirse es un gesto o una ejecución, el diagrama orienta pero no enseña, y la ficha manda a la toma o a la práctica ejecutada.

Cuando el dibujo debe vivir como fichero editable reutilizable fuera del artefacto, intercambia con la skill `nextdraw-authoring` los datos mínimos de su traspaso: fichero editable, vista offline, texto alternativo y objetivo didáctico de la escena. El autor del dibujo conserva composición y legibilidad; esta lente valida la integración —rutas relativas, offline, degradación declarada—. Sin ese proveedor disponible, el fence sigue siendo la salida y no se inventa su API.

## Imágenes y recursos locales

- Referencia siempre con ruta relativa desde la raíz del artefacto — curso o exposición — y comprueba que el fichero existe dentro del árbol que se va a empaquetar o exportar. Nada de rutas absolutas, de `..` fuera del artefacto ni de URL remotas para recursos que deben sobrevivir offline.
- Si un recurso no puede viajar en el paquete, dilo en la prosa y ofrece el texto equivalente. Una imagen rota en destino es un defecto del artefacto, no una limitación a descubrir por el alumno.

## Bloques semánticos en el cuerpo

El cuerpo de una lección distingue, con el lenguaje y los atributos que la versión efectiva admite, qué es un comando para ejecutar a mano en la terminal, qué es contenido de archivo con destino lógico relativo, qué es salida esperada y qué es ejemplo de solo lectura. Las explicaciones van en la prosa, nunca como comentarios de uso dentro del código que el alumno va a pegar. El detalle de roles y atributos vive en [Curso: autoría](authoring.md); esta lente solo decide qué se ve y qué sigue funcionando sin red ni renderizador.

## Sin renderizador o sin validación favorable

Si la versión efectiva no consume el contenido, o la validación reporta errores en los fences, la salida es la fuente completa y legible con los errores enumerados y NOT_RUN para el renderizado. No afirmes que un diagrama «se verá» amparándote en un renderizador web ajeno ni copies API de motores de diapositivas o diagramas en la skill: el contrato es el fence que el Core acepta y el vocabulario que su validación admite en esta versión.
