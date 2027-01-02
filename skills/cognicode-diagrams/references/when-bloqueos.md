# ¿Cómo resolver límites y coordinar herramientas?

## Antibloqueos operativos

- Escalera: **símbolo → referencia → grafo en el mismo proceso (si es necesario) → contexto por símbolo → PARTIAL**. No ejecutar `build_graph` por rutina.
- Una referencia de `find_usages` es `reference_link` con `query_id + index + path:line`, **no** una `graph_edge` con `relation_id` inventado. [Contrato](evidence-reference-links.md).
- Límite de vista: **15 nodos**; más requiere división por componente/bounded context, no texto pequeño. [C4](lenses/c4.md).
- Si el LikeC4 DSL falla por kinds, declarar los kinds base usados y validar en la versión local. [Guía](formats/likec4-kinds.md).

## Convivencia opcional con Groma.md y Backlog.md

Groma.md presenta C4/OKF, owners de ficheros, relaciones, arquitectura curada y tareas Backlog sobre el mapa. CogniCode observa y grafica **solo** según las capacidades concretas de cada lenguaje. No introducir un segundo C4 que compita con Groma ni declarar grafo donde no existe. Ante discrepancias, inspeccionar código y contratos antes de decidir la autoridad de cada responsabilidad. Si `backlog-agile-workflow` está instalada, delegar allí la reconciliación de tareas y vínculos; documentación OKF privada y ZIP de gestión permanecen fuera del Git del consumidor.


## Procedencia inter-agente y Ghost Context

Las context capsules pueden portar IDs de decisiones/tareas y pins de origen como metadatos externos, no como evidencia de implementación. No habilitan leer código fuera de CogniCode ni evitan revalidar symbol_id. Sin mensaje original verificable, mantener UNVERIFIED; nunca inferir decisiones humanas del atlas.

Si `backlog-agile-workflow` está disponible, enlazar IDs de tarea/decisión y su origen. Si no, conservar la incertidumbre sin crear otra autoridad.

## Composición con las skills de contexto y asesoría

Descubrir cognicode por nombre para orientación técnica cuando sea compatible con este contrato. Guard-engineering puede informar en una operación separada, no bloqueante, de alineamiento y candidatos de calidad. Ninguna alerta Guard se admite como consulta, claim, arista o evidencia arquitectónica en el ledger; no usar Guard ni otro lector para suplir capacidades CogniCode. Proyectar evolución solo con observaciones CogniCode compatibles, conservando límites de cobertura.
