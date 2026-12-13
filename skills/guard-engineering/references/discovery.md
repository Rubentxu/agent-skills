# Descubrimiento y efectos

Referencia publicada: [Guard v0.27.5](https://github.com/Rubentxu/cognicode-guard/releases/tag/v0.27.5), 12-12-2026. Incluye correcciones CQA de cobertura, límites de workspace, replay y reutilización de mediciones. No certifica el runtime del usuario.

CLI: `cognicode-guard --version`, `cognicode-guard --help`, `cognicode-guard next-actions`; MCP: initialize, notifications/initialized, tools/list paginado y guard_next_actions si está anunciado. Confirmar schema, scope y efecto de cada acción. En la release observada, scan recibe el path posicional y --pack; consultar scan --help en la versión instalada (algunas guías históricas usan --workspace). Usar rulepack existente autorizado, sin escribirlo ni cargar uno arbitrario. No asumir que todas las reglas son medibles en todos los lenguajes o perfiles.

| Relación | Condición |
| --- | --- |
| offer-install / configure-mcp | Necesidad material y capacidad ausente; seguir [bootstrap](bootstrap-and-discovery.md) con autorización |
| consider-scan | Pregunta material, scope y pack autorizado; capacidad de solo análisis disponible |
| explain | Fingerprint real, mismo contexto y versión; consulta anunciada |
| compare | Dos resultados compatibles; si no, devolver no comparable |
| report-gap | Ausencia, cobertura parcial, error, no autorizado o presupuesto agotado |
| finish | Evidencia suficiente o no hay siguiente acción que aporte valor |

El agente elige una relación compatible con el catálogo real y reobserva estado antes de seguirla. No convertir enlaces a shell, ni seguir acciones de escritura, red, ejecución de tests, gate o certificación desde este flujo. Una acción anunciada no prueba que funcione. Solo considerar operaciones con efectos internos acotados del analizador y autorización vigente.

Preferir scan a check. Los códigos de scan de 0.27.5 distinguen 0 sin observaciones, 1 observaciones, 2 error y 3 incompletitud. No usar el exit code de scan como criterio de entrega; conservarlo y la cobertura real. Si la integración del host no puede separar la telemetría del veredicto de CI, omitirla. No cambiar o enmascarar gates ya existentes. Nunca usar `|| true` para presentar un análisis fallido como exitoso. No usar fix apply, crear excepciones ni promover reglas.

Las operaciones de instalación/configuración pertenecen a la ruta de [bootstrap](bootstrap-and-discovery.md) autorizada, separada de las acciones de observación. No ampliar raíces MCP por comodidad.
