---
name: cognicode
description: "Usa CogniCode CLI/MCP para comprender código, recuperar contexto estructurado y analizar el impacto de cambios; facilita instalación/configuración autorizada, descubre capacidades reales, reutiliza evidencia y evita exploración redundante."
---

# CogniCode — contexto técnico bajo demanda

Resolver una pregunta material del agente con la mínima evidencia estructurada suficiente. No construir un índice, mapa o pack por rutina. CogniCode analiza; Git, pruebas y autoridades del proyecto conservan sus responsabilidades.

## Ruta mínima

1. Fijar pregunta, workspace autorizado, revisión/estado de trabajo, lenguaje y presupuesto; reutilizar contexto vigente si basta.
2. Descubrir versión y capacidades del CLI/MCP instalado. Preferir MCP interactivo o CLI acotado según el host. Leer únicamente schemas, precondiciones y límites de la operación relevante. [Descubrimiento](references/discovery.md).
3. Elegir la siguiente acción: localizar símbolo, recuperar contrato, entender relaciones, preparar impacto o contexto de un cambio. Un resultado ambiguo requiere desambiguación; grafo ausente no demuestra lenguaje incompatible. [Contexto e impacto](references/context.md).
4. Registrar referencias mínimas: productor/versión, revisión, pregunta, consulta, identidad, cobertura, resultado y gaps. Si basta, terminar; si no, una siguiente pregunta pertinente dentro del presupuesto. No atribuir comportamiento runtime a relaciones estáticas.

Si se solicita instalación/actualización o falta una capacidad útil, seguir [bootstrap-and-discovery](references/bootstrap-and-discovery.md). Reutilizar instalaciones y configuración CLI/MCP compatibles; no activar skills homónimas ni convertir el onboarding en una fase por tarea.

## Composición

- Para diagramas, atlas, cápsulas y reportes visuales, descubrir cognicode-diagrams por nombre y respetar su contrato CogniCode-only; no inventar proyecciones ni volver a consultar un ledger vigente.
- Para observaciones de calidad y alineamiento, considerar guard-engineering si está disponible; no usarlo como lector alternativo de una investigación CogniCode-only.
- Para preparar una tarea, pasar solo referencias y hechos pertinentes a software-knowledge/delegated-task-loop; los packs no sustituyen autoridad, revisión ni aceptación. Para contrastar garantías, delivery-first-testing mantiene el plan de pruebas.
- Si falta CogniCode, declarar NOT_RUN o UNKNOWN. La consulta opcional no bloquea la tarea ordinaria; si se ha elegido el contrato estricto de diagramas, no hacer fallback en esa investigación. No instalar, arrancar servicios, modificar código ni transmitirlo sin autorización.

Evaluar la activación con [escenarios](tests/skill-evals.md). No cargar todas las referencias; seguir la necesidad pendiente.
