# Manual práctico de Begira

Referencia de producto: [Begira](https://github.com/Rubentxu/begira), revisión consultada 84b1625. La ayuda instalada prevalece. Linux/Wayland/Chromium son el objetivo inicial. No se presupone disponibilidad de modelos ni captura real.

## Preparación autorizada

Desde un checkout de Begira, con toolchain Rust del proyecto:

```bash
cargo build --locked --release --no-default-features
./target/release/begira version
./target/release/begira help
```

Usa el binario resultante o su ruta absoluta. Distribución WASM: cargo build --locked --release. Jev opcional: cargo build --locked --release --features jev-real. Compilar no autoriza red ni acredita proveedor. En Bazzite reutiliza entorno de desarrollo existente; no modifiques el sistema base ni instales modelos sin permiso.

## Primera sesión

Terminal propietaria: `begira run --pty -- bash`. En otra terminal, asigna SOCK a la ruta anunciada por Begira.

```bash
begira status --socket "$SOCK"
begira screen --socket "$SOCK"
begira process --socket "$SOCK"
begira pressure --socket "$SOCK"
begira events --socket "$SOCK" --since 0 --timeout-ms 60000
```

MCP: configura el host autorizado con comando begira y argumentos mcp --socket RUTA. Descubre herramientas; no inventes nombres. No compartas el socket propietario con clientes no confiables. La salida puede contener secretos incluso sin eco de entrada. Revocar acceso en PTY puede provocar SIGHUP; no hacerlo sobre trabajo ajeno.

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
