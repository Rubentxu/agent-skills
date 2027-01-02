# ¿Qué límites y criterios rigen cada modo?

## Diseño obligatorio, sin sobreingeniería

- Default: HTML, CSS, JS y SVG propios, offline y responsive. Si una app ya usa framework, respetarlo. Código fuente organizado y distribución HTML única cuando proceda.
- Separar `KnowledgeUnit`, `Challenge`, `Attempt`, `MasteryEvidence`, `GameSession`, `Reward`, `Progress`, `VisualScene`. XP no es dominio. Pistas usadas cambian la fiabilidad de la prueba de aprendizaje.
- Una escena hero atractiva, dirección visual deliberada, microinteracciones significativas, contenido contrastado, pantallas vacías y de error cuidadas, controles reales y accesibles.
- `prefers-reduced-motion`; color no exclusivo; teclado, touch, zoom, tipografía legible y alternativa textual o botonera para acciones espaciales.
- Local-first sin telemetría y sin anuncios, especialmente para menores. Almacén versionado y exportable; no eliminar datos sin consentimiento.
- No afirmar test, offline, compatibilidad, recuperación de progreso ni calidad visual si no han sido comprobados en el artefacto final.

## Modos

- `create`: crear una primera experiencia completa en pequeño, artística y jugable.
- `improve`: añadir mecánica/visual sin romper progreso ni borrar funcionalidades.
- `repair`: reproducir y resolver fallo; priorizar regresión pertinente antes de pulir.
- `polish`: elevar diseño, motion, mapa/escena, responsive y feedback **manteniendo contratos**.
- `audit`: medir defectos visibles/técnicos sin tocar el proyecto.

[Skills complementarias opcionales](related-skills.md).

**Salida:** aplicación real y usable; no motor de juegos universal, SaaS, framework nuevo ni tests de harness extensivo. [Evals](../tests/skill-evals.md) · [Arte y criterios](../assets/visual-quality-gate.md).
