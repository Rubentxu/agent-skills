# ¿Cómo proyectar el informe?

Ejecuta los comandos desde la raíz de la skill salvo indicación distinta.

## Proyección editorial opcional — criterios de diagram-design

Para explicar una topología C4 ya investigada con claridad visual, seleccionar **primero el significado**, después la representación. C4 técnico sigue siendo la autoridad de modelo; una vista editorial HTML/SVG es **otra proyección del mismo ledger**, no una nueva fuente de verdad. **No copiar 45 tipos, no releer checkout ni usar Mermaid como evidencia.**

- Publicar la vista como dato, no solo como imagen: escribir la selección en `lenses/c4/reports/<vista>.atlas.json` (afirmaciones, pregunta `C1|C2|C3`, clase C4 de cada elemento y, optativo, `exclude_test_origin` para publicar lo test como hueco con motivo en vez de dibujarlo) y derivarla con `python3 scripts/c4_view.py --repo <raíz explícita> --view <vista> --emit`, que deja `lenses/c4/views/<vista>.json` con elementos, relaciones, huecos, base y sumas. [La vista derivada](lenses/c4.md#la-vista-derivada-que-es-dato).
- Ejecutar `python3 scripts/editorial.py --repo <raíz explícita> --view <id>` **solo** para una vista C4 de implementación con entidades y `graph_edge` acreditadas por queries existentes; ninguna `reference_link` se eleva a arista.
- Generar la página de explicación guiada con `python3 scripts/explanation.py --workspace <ws> --out <ws>/navigation/explicacion.html` (CGH-286): guía de lentes, contenedores con papel como lectura, cadenas C3, C1 honesto y lo no sabido, desde el ledger y las notas opcionales.
- La proyección limita 2–9 nodos, 12 aristas y 5 conexiones por nodo; no omite elementos para caber, sino que rechaza selecciones demasiado grandes. `PARTIAL/UNKNOWN` se muestra si la cobertura no es completa.
- Añadir ambos resultados `*.editorial.svg` y `*.editorial.html` al `*.atlas.json` existente; sincronizar Markmap. El HTML se sirve aislado por CSP, no ejecuta JS ni requiere contenedor. Los perfiles opcionales `--profile` se leen exclusivamente de `~/.cognicode-diagrams/profiles/`, con contrastes verificados; la elección de tema no cambia la evidencia.
- Para dependencias, secuencias o UML cuyas lentes siguen `planned`, no prometer soporte. Si una tabla responde igual de bien, no dibujar.

[Router, contrato, límites y uso](editorial.md). La salida editorial no convierte `RENDERED` en `IMPLEMENTATION_GROUNDED`.
