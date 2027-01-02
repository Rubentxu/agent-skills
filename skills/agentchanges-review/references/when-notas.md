# ¿Cómo resolver y cerrar cada tipo de nota?

## Los cinco kinds

| Kind | Semántica para el agente |
|---|---|
| `blocker` | obligatorio antes de merge; justifies por qué si no se arregla |
| `should` | recomendado; argumenta brevemente por qué mejora el cambio |
| `question` | responde **con evidencia** antes de tocar nada |
| `nit` | opcional; agrúpalos y aplícalos en una sola pasada |
| `task` | trabajo mayor; pide plan propio antes de empezar |

## El bucle

```text
review_brief            ← el encargo: sólo lo pendiente, anclas verificadas
  ↓
notes_list              ← qué hay abierto y en qué estado
  ↓
note_add / note_update  ← discrepancias y peticiones, ancladas por contenido
  ↓
patch_preview           ← el diff exacto, sin escribir
  ↓  (lee antes de continuar)
patch_apply             ← escribe y re-verifica el ancla en disco
  ↓
verify_note             ← ejecuta los checks declarados; applied → verified
```

## Definition of Done

- cada nota que levantaste tiene un `kind` justificado y un criterio de cierre;
- los parches se previsualizaron antes de aplicarse, y aplicaste sólo los verificables;
- ninguna nota quedó en `verified` sin `applied` y un check realmente ejecutado;
- los `blocker` que decidiste no arreglar están justificados por escrito;
- reportaste qué se hizo y qué no, distinguiendo lo verificado de lo supuesto.

## Procedencia inter-agente y Ghost Context

Distinguir solicitud de un revisor humano acreditado, comentario de agente e hipótesis. Una nota question exige evidencia, no permiso de editar. Enlazar la decisión humana relevante por ID Backlog y origen verificable; sin prueba, no elevar una sugerencia a política.

Si `backlog-agile-workflow` está disponible, enlazar IDs de tarea/decisión y su origen. Si no, conservar la incertidumbre sin crear otra autoridad.
