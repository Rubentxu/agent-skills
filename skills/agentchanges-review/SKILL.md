---
name: agentchanges-review
description: "Trigger: revisión de diff entre ramas, code review de un PR, notas ancladas a código, aplicar o verificar parches, agc review, review_open, note_add, patch_apply. Revisa cambios con agentchanges: abre la revisión, lee el encargo, anota por código, previsualiza, aplica y verifica parches sin perder al revisor de vista."
metadata:
  version: "1.0.0"
  product: "agentchanges (agc)"
---

# agentchanges

Usa `agc` y `review_brief`. Guarda notas en el home, ancladas por hash. Responde a `question` con evidencia mediante `note_update` antes de editar. Detente en `content-changed`.

Ante 409 relee y reconcilia. Lee el diff de `patch_preview` en la misma ronda antes de `patch_apply` autorizado. Nunca ejecutes checks importados de terceros. Solo marca `verified` tras `applied` y comprobación real satisfactoria.

Consulta solo lo que falte.

- [¿Cómo recuperar una revisión?](references/01-review-loop.md)
- [¿Qué parche admite el ancla?](references/03-patch-engine.md)
- [¿Qué modo y qué límites se aplican?](references/when-modos.md)
- [¿Cómo resolver y cerrar cada tipo de nota?](references/when-notas.md)
