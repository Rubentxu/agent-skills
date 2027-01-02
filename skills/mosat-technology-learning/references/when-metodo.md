# ¿Cómo aplicar el método y sus restricciones?

## Núcleo MOSAT

Conserva explícitamente estas ideas del método original:

1. **Tres perspectivas complementarias**: tecnología como `disciplina`, como `proceso` de creación/ingeniería y como `producto` usado por personas.
2. **Propiedades esenciales**: problema, propósito, principios, procesos, prácticas, personal y productos (7P).
3. **Dos clases de artefactos**: fichas textuales para propiedades/aspectos y modelos/diagramas para representar relaciones y comportamiento.
4. **Proceso iterativo**: recopilar → organizar → analizar/seleccionar → leer → elaborar fichas → elaborar modelos → validar → refinar.
5. **Aprender mientras se modela**: no pospongas la síntesis hasta “haber leído todo”. Los modelos deben descubrir qué falta investigar.

## Extensiones agent-first

Estas reglas **no se atribuyen al MOSAT original**; son una adaptación para agentes:

- Cada afirmación relevante mantiene `claim → evidence → source → confidence → scope/version`.
- Los vacíos se clasifican como `unknown`, `assumed`, `contradicted`, `unverified` u `obsolete`.
- Prioriza un vacío por `incertidumbre × impacto × relevancia para la decisión`, no por curiosidad.
- `UNKNOWN` es un resultado válido. No completes huecos con inferencias presentadas como hechos.
- El estado actual del conocimiento debe exponer la siguiente acción válida; evita workflows rígidos cuando la evidencia indique otra ruta.

## No negociables

1. **Fuente primaria primero.** Especificación, documentación oficial, código fuente o publicación original tienen prioridad sobre resúmenes y contenido derivado.
2. **No confundas perspectiva con lista de enlaces.** Cada fuente debe aportar a preguntas concretas de disciplina, proceso o producto.
3. **No modeles sin evidencia.** Un diagrama elegante sin fichas/evidencia detrás es decoración.
4. **No copies taxonomías sin verificar alcance y versión.** Las tecnologías cambian; registra versión/fecha cuando afecte al significado.
5. **No conviertas MOSAT en documentación infinita.** Define antes el nivel de comprensión y la condición de parada.
6. **No mezcles hecho, inferencia y recomendación.** Etiquétalos.
7. **No fuerces UML/BPMN si una notación más simple expresa mejor la relación.** El modelo manda sobre la herramienta.
8. **No investigues todas las perspectivas con la misma profundidad por defecto.** Pondera según el objetivo.
