# Preparación del runtime exterior

Consultar al instalar o cambiar el host. La sesión de implementación no necesita repetir esta configuración.

## Directorios y dependencias

| Sitio | Función |
|---|---|
| Workspace | cwd desde el que la sesión ve los repositorios afectados |
| Home Repo | raíz autoritativa del tablero; allí se ejecuta Backlog.md |
| Runtime | scripts y assets de la skill instalada, o copiados en el proyecto |
| Estado | directorio privado fuera de Git para intentos, deadlines e informes |

Pueden coincidir workspace y Home Repo. Si hay varios tableros, fijar `AGENT_BOARD`; no elegir por adivinanza. El runtime actual utiliza Python, GNU timeout, Claude Code, Backlog.md, GitHub CLI y PipelineK; el preflight comprueba sus capacidades. El formato del driver no afirma compatibilidad con otros ejecutables de agente. Para subagentes nativos, descubrir `delegated-task-loop` por el host cuando corresponda.

## Runtime instalado

Copiar `assets/agent-loop.env` a un fichero de configuración del proyecto y completar rutas/perfil observados. Fijar `AGENT_RUNTIME` a la ruta de scripts de la skill y ejecutar:

```bash
python3 <skill>/scripts/agent_run.py
```

El proyecto puede conservar solo la configuración. Los artefactos de informes se copian a `build/reports/agent-loop/`, excluido de Git según política; el estado operativo permanece en `${XDG_STATE_HOME:-$HOME/.local/state}/pipelinek/<home-repo>` o `AGENT_STATE` privado.

Si la política requiere runtime dentro del proyecto, copiar los scripts y assets a ubicaciones sin sobrescribir trabajo existente, y ajustar `AGENT_RUNTIME`/`AGENT_ASSETS`. Copiar también las referencias necesarias para que las guías sigan accesibles. La pipeline puede permanecer junto a los assets. No incluir secretos en `.env`; autenticación pertenece al perfil y al host.

## Opciones observadas

- `AGENT_MAX_TASKS` limita sesiones; `AGENT_TASK_TIMEOUT_MIN` limita su duración. El runtime conserva su máximo de 60 minutos por sesión y ledger de relay de 120 minutos/dos intentos.
- `AGENT_SKILLS` es un catálogo de rutas, no una orden de cargarlas todas.
- `AGENT_SLICE` está vacío por defecto. Un nombre configurado no demuestra que exista ni que el runner lo use. Ver [guía del host](host-guidance.md).
- `AGENT_USAGE_SCHEMA` es `unknown` hasta comprobar el contrato de usage del proveedor/adaptador. Su valor queda fijado al lanzamiento; ver [medición](03-measurement.md).
- `AGENT_BARE=0` conserva el comportamiento anterior. Comprobar autenticación y hooks antes de optar por `--bare`; una conversación nueva procede del proceso nuevo, no de ese flag.

La autorización de publicación, los claims y la aceptación se obtienen del encargo y políticas reales, nunca de estos valores de configuración.
