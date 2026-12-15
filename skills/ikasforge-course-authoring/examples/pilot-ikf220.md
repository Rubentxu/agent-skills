# Piloto IKF-220: exposición mínima siguiendo solo esta skill

Registro resumido de una ejecución real (2026-12-15) con un agente fresco limitado a esta skill. La evidencia completa —curso en borrador, propuesta JSON, exposición y exportación HTML— quedó fuera de la skill, en el directorio de trabajo del piloto; esta página conserva comandos y veredictos sin copiar artefactos.

## Hechos de partida

- Binario instalado `ikasforge 0.7.2`: anuncia `author propose` y valida cursos, pero no anuncia `discover`, `export-html`, `preflight` ni `env`. Según la lente [descubrimiento](../references/discovery.md), esas rutas quedan en NOT_RUN con ese binario y la autoridad pasa a `--version --json` más las ayudas.
- Binario compilado desde la fuente fijada `54bffb7` en un directorio temporal, sin tocar el árbol fuente ni el `PATH`: su `discover --json` enumera 19 operaciones CLI y 5 MCP, con el renderizador y el runtime de contenedores disponibles. Solo con ese binario se ejercitan Showcase y exportación desconectada, y así se declara en cada veredicto.

## Curso: borrador y propuesta sin aplicar

```bash
ikasforge author new course hola-piloto --dir "$ROOT" --title "Hola piloto"
ikasforge author validate hola-piloto --dir "$ROOT" --json
ikasforge author propose hola-piloto practica --dir "$ROOT" --expect-sha "$INDEX_SHA" --body-file practica.md --json
ikasforge author validate hola-piloto --dir "$ROOT" --json
```

Resultados: validación `ok: true` tras el scaffold y al final; la propuesta devuelve `ok: true` con `baseDigest` igual al SHA-256 real del índice, el índice conserva ese SHA tras proponer y el fichero de la lección no aparece en disco. El propietario aplica con `author new lesson` y el mismo `expect-sha` si aprueba el diff; el agente no aplicó ni retiró `draft` ni publicó.

## Exposición: Showcase, visual offline y transporte

```bash
ikasforge-src preflight <expo> --json --no-probe
ikasforge-src export-html <expo> --out <expo-html> --json
```

Resultados con el binario de fuente: exposición legible (`readable: true`), exportación a 3 páginas y 13 ficheros sin degradaciones ni redacciones, sin URL remotas en el HTML —el diagrama Mermaid viaja vendorizado en local— y un hash del manifiesto recomprobado a mano con coincidencia. Con el binario instalado, en cambio, la exportación no existe y el validador de cursos rechaza la carpeta: NOT_RUN declarado, sin inventar comandos. La exportación del curso scaffold mínimo fue rechazada en falso cerrado —«no produce ninguna página exportable», sin artefacto— hasta que la lección aplicada tenga cuerpo: transporte del curso, NOT_RUN en este piloto.

| Dimensión | Resultado |
|---|---|
| Estructura del curso y propuesta sin aplicar | PASS con 0.7.2 |
| Apertura de Showcase y visual offline | PASS con fuente 54bffb7; NOT_RUN con 0.7.2 |
| Transporte desconectado | PASS en la exposición (fuente); NOT_RUN en el curso mínimo |
| Práctica en sandbox y publicación | NOT_RUN, no demostradas en este piloto |
