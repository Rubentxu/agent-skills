---
name: agent-secretless
description: "Opera Agent Secretless Vault (ASV) con enlaces anunciados y aprobación humana. Para Git, SSH, GitHub o PostgreSQL sin recibir credenciales, instalación y diagnóstico."
metadata:
  version: "0.2.0"
  asv-agent-schema: "asv.agent/v1"
---

# Agent Secretless

Empieza por `asv agent discover --json`. Valida `asv.agent/v1` y sigue solo enlaces anunciados como `invoke.program` + `invoke.argv` estructurados, sin shell. El broker decide.

Detente ante esquema desconocido o `requires_human=true`. No autoapruebes ni invoques directamente el daemon para operar. Nunca pidas, recuperes o expongas secretos, tampoco desde vault, procesos, entorno, argumentos o logs. Informa versión, operación, estado y límites.

Consulta solo lo que falte.

- [¿Cómo seleccionar un enlace?](references/01-discovery-hypermedia.md)
- [¿Falta configuración?](references/02-install-setup.md)
- [¿Cómo ejecutar sin credenciales visibles?](references/03-execution.md)
- [¿Qué significan los modos, el sobre y sus relaciones?](references/when-relaciones.md)
- [¿Qué bloquea la operación y cómo acreditarla?](references/when-control.md)
