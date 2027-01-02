---
name: cognicode-diagrams
description: "Investiga la arquitectura implementada con CogniCode CLI/MCP mediante preguntas, pruebas de capacidades por lenguaje y evidencia estructurada; produce Mermaid, Structurizr, LikeC4 y atlas en workspace externo."
---

# CogniCode Diagrams

Solo CogniCode CLI/MCP investiga la implementación. Agente y SUBAGENTES jamás leen, listan, buscan o ejecutan directamente el checkout por ninguna vía. README, ADR, raw y búsqueda textual no fundamentan arquitectura. Sin CogniCode, BLOCKED. Sin soporte suficiente, PARTIAL/UNKNOWN. No modifiques CogniCode.

PROYECTORES solo consumen derivados en `~/.cognicode-diagrams/`. Antes de modelar aplica el protocolo por lenguaje y sesión con símbolo real. Desde la primera consulta registra consultas y afirmaciones y sincroniza el atlas tras cada observación útil. Antes de publicar ejecuta `python3 scripts/evidence.py --repo <raíz> --check`. Renderizado y evidencia son independientes.

Consulta solo lo que falte.

- [¿Cómo comprobar grafo, símbolo y evidencia antes de modelar?](references/when-protocolo.md)
- [¿Cómo registrar, sincronizar y validar cada afirmación?](references/when-atlas.md)
- [¿Falta el grafo?](references/session-preflight.md)
- [¿Qué vista responde a la pregunta?](references/when-salida.md)
- [¿Cómo proyectar el informe?](references/when-proyeccion.md)
- [¿Cómo resolver límites y coordinar herramientas?](references/when-bloqueos.md)
