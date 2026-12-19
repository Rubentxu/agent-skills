# Manual práctico de Begira

Referencia de producto: [Begira](https://github.com/Rubentxu/begira). La ayuda instalada (`begira help`), `capabilities --json` y `doctor --json` prevalecen. Linux/Wayland/Chromium son el objetivo inicial. No se presupone disponibilidad de modelos ni captura real.

## Preparación autorizada

Para descubrir una instalación existente, instalar sin exigir Rust (tarball/POSIX, `install.sh`, Homebrew, `cargo-binstall`), elegir capacidades con `begira setup`, registrar MCP/ACP, actualizar o desinstalar, sigue [onboarding.md](onboarding.md).

No instales, descargues ni compiles sin autorización explícita. Como fallback temporal hasta el primer release público, `cargo build --locked --release` (perfil por defecto con `wasm-analyzer`; `--no-default-features` ligero; `--features jev-real` opt-in) produce el binario en `target/release/begira`. Compilar no autoriza red ni acredita proveedor. En Bazzite prefiere espacio de usuario (Homebrew o `~/.local/bin`); no modifiques el sistema base ni instales modelos sin permiso.

## Inspección y mantenimiento

```bash
begira version
begira capabilities --json
begira doctor --json
begira config path --all
begira update --check --json
begira uninstall --dry-run --json
```

`begira setup --capability <perfiles> --dry-run` previsualiza la configuración XDG (`0700`/`0600`). `begira config set` rechaza secretos en claro: usa `env:<VAR>` o `asv://<ruta>` en `*_ref`. `begira update` aplica actualizaciones offline verificadas con `--from-archive` y `--checksum` (con rollback automático); `begira uninstall` preserva `config_dir` y `data_dir` por defecto.

## Primera sesión

Terminal propietaria: `begira run --pty -- bash`. En otra terminal, asigna `SOCK` a la ruta anunciada por Begira.

```bash
begira status --socket "$SOCK"
begira screen --socket "$SOCK"
begira process --socket "$SOCK"
begira pressure --socket "$SOCK"
begira events --socket "$SOCK" --since 0 --timeout-ms 60000
```

MCP: configura el host autorizado con `begira mcp --socket <SOCK>` (ver recetas verificadas para Codex, Claude Code, OpenCode y clientes genéricos en [onboarding.md](onboarding.md)). Expone **10 herramientas de solo lectura** (`readOnlyHint: true`, incluidas las 3 cápsulas `BEG-124`: `begira_get_capsule`, `begira_get_capsule_delta`, `begira_get_capsule_ref`). Descubre herramientas; no inventes nombres. No compartas el socket propietario con clientes no confiables. La salida puede contener secretos incluso sin eco de entrada. Revocar acceso en PTY puede provocar `SIGHUP`; no hacerlo sobre trabajo ajeno.

## Guía y UAT

En una sesión propia, guide --socket RUTA --start --expected-dir DIR inicia la guía de localización de proyecto; consulta guide, usa --hint solo cuando se solicite y --pause/--resume/--abandon según intención. UAT usa uat --socket RUTA --start --expected-dir DIR y --report; las consultas pueden avanzar el registro. Distingue intentos autónomos, asistidos y delegados. Para UX web usa extensión Chromium y native host siguiendo extension/README.md del producto; comparte solo pestaña autorizada. No confundas operación semántica con gesto físico.

## Diagnóstico y CI

Consulta process, pressure, obi-status y herramientas MCP descubiertas. Correlaciona identidad, revisión, operación y cobertura; presión no prueba causalidad. OBI requiere productor autorizado separado; no habilites instrumentación global. OTLP requiere productor y configuración observados. PipelineK: begira pipelinek explain --run RUNID --db JOURNAL y follow con los mismos argumentos; el RunFinished del run es la autoridad, no el exit del lector.

## Cognición y escritorio

Consulta begira wayland --probe, perception --probe, voice --probe, predict --probe según ayuda. La captura Wayland requiere consentimiento del portal y comprobación de frames reales. No abras sesión de captura sin autorización. Reflex detecta candidatos; System One estima; System 2 razona; predicción no es evidencia. Jev requiere feature, configuración y autorización de datos. JEPA, Dexter y OmniParser pueden estar ausentes o simulados: declara el estado real. No uses un doble para afirmar precisión o latencia de un modelo.

## Hallazgos

mark --socket RUTA conserva ventana autorizada; evidence --socket RUTA consulta; discard --socket RUTA --id ID elimina marca propia. finding --socket RUTA preview permite revisar; save requiere selección de fragmentos y revisión exacta. No publiques ni abras tareas automáticamente. Usa las skills de testing y backlog para regresión y captura autorizada. Reporta resultados, límites y referencias recuperables.

## Prompts

- Acompáñame mientras ejecuto esta compilación; avísame de esperas y resultado real.
- Aprende NextDraw, crea una animación y evalúa su UX con Begira sin alterar mi sesión.
- Diagnostica la lentitud de esta aplicación correlacionando interfaz y telemetría autorizada.
- Comprueba qué proveedores cognitivos están disponibles y compara solo los autorizados.
- Convierte este hallazgo confirmado en una regresión mínima, sin duplicar gates.
