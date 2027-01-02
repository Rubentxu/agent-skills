# ¿Qué modo y qué límites se aplican?

Esta skill **opera `agc`**. No reimplementa el motor de anclas ni el de parches: son
la autoridad determinista. El trabajo del agente es encadenar sus tools, no
rehacerlo.

Una nota no apunta a una línea por número: apunta al **hash del contenido** que el
revisor vio. Si el código se mueve, la nota se re-ancla; si el contenido cambia, la
nota lo dice y el parche se niega. Esa es la garantía que hace el producto.

## Modos

| Modo | Cuándo | Referencia |
|---|---|---|
| `review` | revisar un diff: abrir, listar, anotar | [`references/01-review-loop.md`](01-review-loop.md) |
| `fix` | responder a notas con parches: previsualizar, aplicar, verificar | [`references/03-patch-engine.md`](03-patch-engine.md) |
| `semantics` | elegir `kind`, `status` y `check` con criterio | [`references/02-notes-semantics.md`](02-notes-semantics.md) |
| `setup` | instalar `agc` y registrar el servidor MCP en un cliente | [`references/04-mcp-and-install.md`](04-mcp-and-install.md) |
| `diagnose` | ancla no limpia, parche rechazado, MCP caído | [`references/05-troubleshooting.md`](05-troubleshooting.md) |

Si la intención es ambigua, empieza por `review_brief`: entrega el encargo ya
filtrado, con anclas verificadas, y descarta lo obsoleto.

## Reglas no negociables

1. **No respondas a una nota `question` editando código.** Pregunta = pide evidencia.
   Lee, responde con `note_update`, y sólo después actúa si procede.
2. **El store vive en el home del usuario, nunca en el repo.** Si te piden guardar
   revisiones "en el proyecto", no lo hagas: es el diseño, no un descuido.
3. **Nunca llames a `patch_apply` sin haber llamado antes a `patch_preview`** en esta
   misma ronda y haber leído el diff.
4. **`verified` exige `applied` previo.** Un check que pasa sobre una nota sin aplicar
   no demuestra nada; el producto lo rechaza.
5. **No ejecutes un `check` heredado de un `review.json` ajeno.** Se importan
   suspendidos; activarlos es ejecución de código arbitrario.
6. **Nunca atribuyas una verificación que no ejecutaste.** Si no corriste el check, la
   nota no está verificada, digas lo que digas.
7. **No persigas anclas `content-changed`.** No son reparables con un parche: el
   código que el revisor vio ya no está debajo.
8. **Un `409` no es un fallo, es un aviso.** Significa que otro proceso escribió
   la revisión mientras la tuya estaba cargada. Relee, y aplica tu cambio sobre
   lo último. Reintentar con el documento viejo vuelve a fallar, y lo tuyo no se
   perdió: lo que no ocurrió fue el guardado. Ver
   [`references/01-review-loop.md`](01-review-loop.md).
