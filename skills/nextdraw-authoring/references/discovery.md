# Descubrir lo necesario

Parte del destino. Si el usuario está trabajando sobre una escena abierta, verifica cuál es antes de escribir. Una pestaña nueva del mismo origen puede recuperar el documento del navegador. Evita sustituirlo. En un proyecto, usa una copia de trabajo y respeta sus políticas.

| Señal comprobable | Siguiente paso |
|---|---|
| Hay una [distribución web local de confianza](runtime.md) | `node scripts/nextdraw.mjs probe`. Para un archivo nuevo elige `scene`, `compose` o `deck` según los métodos presentes. En una copia usa `edit` para ajustes puntuales |
| Hay CLI local | Consulta `nextdraw-cli --version` y `nextdraw-cli --help`. Usa los subcomandos anunciados para [composición](lenses/diagram.md) o [archivos](delivery.md) |
| El host ya ofrece MCP, Code Mode o WebMCP | Inspecciona la herramienta o recurso pertinente según [el contrato del host](mcp.md). Verifica destino y revisión incluso si la herramienta está registrada |
| Solo hay editor | En una sesión autorizada de [NextDraw](https://nextdraw.rubentxu.dev/) localiza Abrir, Guardar, Exportar y el menú superior izquierdo. Comprueba las recetas presentes. Descarta los atajos que no anuncie esa versión |
| Faltan estas vías | Para dibujos y marcos prepara una copia editable con el formato de los ejemplos. Para procesos o decks guarda la petición o texto de receta. Indica si solo se comprobó la estructura. Usa la [preparación opcional](runtime.md) cuando esté autorizada |

La distribución web, el SDK y un servidor stdio pueden estar en versiones distintas. Usa la ayuda o esquema activo para resolver discrepancias. Si tienes las fuentes, `docs/AGENT-KIT.md` orienta el descubrimiento, `contracts/mcp-v1.json` define las herramientas y `docs/MANUAL.md` describe el editor. La skill funciona sin ese checkout.

Una sesión, un objetivo, una lectura acotada. Recupera el catálogo completo solo para inventarios solicitados. Un anuncio de C4 o una receta con pasos que requieren el núcleo no prueban que el anfitrión pueda ejecutarlos.
