# Onboarding de Begira en host fresco

Guía breve para descubrir, instalar con autorización, configurar, conectar agentes (MCP/ACP), verificar, actualizar y desinstalar Begira sin exigir Rust ni repetir manuales de otras skills. La ayuda instalada (`begira help`) y el estado en vivo (`capabilities`, `doctor`) prevalecen.

## 1. Descubre una instalación existente

Antes de proponer instalar o compilar nada:

```bash
command -v begira
begira version
begira capabilities --json
begira doctor --json
```

Revisa `install_source` (`homebrew`, `system_managed`, `cargo_dev`, `user`, `unknown`), `host_contract_version` y `summary.error`. Código `0` en `doctor` indica ausencia de errores; `warn` y `not_run` son esperables en equipos sin opcionales. Si ya hay un binario sano, reutilízalo.

## 2. Instalación autorizada (sin exigir Rust)

> **Regla:** nunca descargues, instales, compiles ni ejecutes `begira setup` sin autorización explícita del usuario. No uses `sudo` para `begira run` ni `begira setup`.

Canales del contrato primario (`decision-001`, sin Rust ni `root`):

- **GitHub Releases + `install.sh`:** tarball por arquitectura (`x86_64-unknown-linux-gnu` / `aarch64-unknown-linux-gnu`), `SHA256SUMS`, SBOM y firma `cosign`. El instalador POSIX instala en `~/.local/bin` y contempla `--offline` / `--from-bundle` para entornos air-gap.
- **Homebrew para Linux (recomendado en Bazzite/OSTree sin reinicio):** `brew install begira` (evita `rpm-ostree` para usuario final).
- **`cargo-binstall`:** `cargo binstall begira` reutiliza el tarball de release declarado en `Cargo.toml`.

> **Estado actual:** hasta que se publique el primer tag de release (`BEG-160`), no hay binarios públicos descargables en GitHub Releases (`install.sh` y la fórmula Homebrew se activan con ese pipeline). No afirmes que la descarga pública ya funciona antes de comprobarlo.

**Fallback temporal autorizado (solo si el usuario autoriza checkout de desarrollo):** con el toolchain fijado (`rust-toolchain.toml`, Rust `1.99.0`), compila con:

```bash
cargo build --locked --release                       # default: incluye wasm-analyzer, sin jev-real
cargo build --locked --release --no-default-features # perfil ligero, cero deps externas
cargo build --locked --release --features jev-real   # opt-in HTTP/TLS real hacia Jev
```

## 3. Elige capacidades mínimas por objetivo

No habilites todo por defecto; elige solo los perfiles necesarios entre los 8 progresivos:

| Perfil | Habilita | Cuándo elegirlo y límite clave |
|---|---|---|
| `core` | `run`, `status`, `wait`, `screen`, `events`, `mark`, `evidence`, `guide`, `uat`, `finding`, `turn`, `remote`, `mcp`, `acp`, `pipelinek`, `nextdraw` | Base mínima (PTY + socket Unix `0600`). |
| `observability` | OTLP/JSON (`otlp-producer`) y lector `obi-status` | Diagnóstico/CI con productor externo; Begira nunca instala sondas eBPF ni eleva privilegios. |
| `desktop` | Portal Wayland/PipeWire y AT-SPI | Captura real exige gesto humano explícito; Orca en Wayland es intransferible. |
| `browser` | Extensión Chromium MV3 + Native Messaging | Compartir una sola pestaña elegida y catálogo WebMCP de lectura. Requiere `--extension-id`. |
| `cognitive` | `wasm-rules` (`wasm-analyzer`), Jev (`jev-real`) y detección de arneses | `jev-real` es opt-in con endpoint y credencial referenciada; arneses solo para MCP/ACP. |
| `perception` | OCR (`tesseract`) y adaptadores opcionales OmniParser/Dexter | Sin comando+pesos reales, OmniParser/Dexter quedan en `NOT_RUN`. |
| `predictive` | Baseline `EWMA/CUSUM` real y JEPA opcional | Sin ruta de modelo real, JEPA queda en `NOT_RUN`. |
| `voice` | VAD + `espeak-ng` + `paplay` (barge-in) | `whisper`/`piper` quedan en `NOT_RUN` sin binario/productor real. |

Previsualiza siempre antes de escribir en `~/.config/begira`:

```bash
begira setup --capability core --dry-run
begira setup --capability core [--non-interactive]
# Navegador (tras cargar la extensión y copiar su ID de 32 caracteres):
begira setup --capability core,browser --extension-id <ID_DE_32_CHARS>
```

## 4. Registro MCP y ACP (verificado)

Begira usa **un socket Unix por sesión (`--socket <SOCK>`)** generado por `begira run`. `begira mcp --socket <SOCK>` es stdio y expone **10 herramientas estrictamente de solo lectura** (`readOnlyHint: true`, límite `65536` bytes; cápsulas `512..=65536`):

- Sesión y evidencia: `begira_get_status`, `begira_get_changes`, `begira_get_screen`, `begira_get_evidence`, `begira_list_marks`, `begira_get_mark`, `begira_get_domain_operations`.
- Cápsulas de situación (`BEG-124`): `begira_get_capsule`, `begira_get_capsule_delta`, `begira_get_capsule_ref`.

Todo contenido observado se devuelve como dato (no instrucciones). Actualiza o elimina la entrada temporal cuando cambie o se revoque `$SOCK`.

Genera el snippet exacto del binario instalado:

```bash
begira setup --capability core --mcp-client codex --dry-run
begira setup --capability core --mcp-client claude --dry-run
begira setup --capability core --mcp-client opencode --dry-run
```

`--apply-mcp` solo aplica en `codex` y `claude` usando el marcador literal `<SOCK>`; en `opencode` imprime el JSON para añadir manualmente.

- **Codex:**
  ```bash
  codex mcp add begira -- /ruta/a/begira mcp --socket "$SOCK"
  # Gestión: codex mcp list | get begira | remove begira
  ```
- **Claude Code** (ámbito por defecto `local`; admite `-s user` o `-s project`):
  ```bash
  claude mcp add begira -- /ruta/a/begira mcp --socket "$SOCK"
  # Alternativa JSON:
  claude mcp add-json begira '{"command":"/ruta/a/begira","args":["mcp","--socket","<SOCK>"]}'
  # Gestión: claude mcp list | get begira | remove begira
  ```
- **OpenCode** (`opencode.jsonc` / `opencode mcp add|list`):
  ```json
  {
    "mcp": {
      "begira": {
        "type": "local",
        "command": ["/ruta/a/begira", "mcp", "--socket", "<SOCK>"]
      }
    }
  }
  ```
  Servidor ACP de OpenCode: `opencode acp --cwd <DIR>`. Cliente ACP de Begira (`begira acp --prompt ... -- /ruta/al/agente`): un solo turno, declara `fs`/`terminal` en falso y nunca auto-aprueba permisos.
- **Cliente MCP genérico (stdio):**
  ```json
  {
    "mcpServers": {
      "begira": {
        "command": "/ruta/a/begira",
        "args": ["mcp", "--socket", "<SOCK>"]
      }
    }
  }
  ```

## 5. Modelos, proveedores y credenciales

```bash
begira perception --probe
begira voice --probe
begira predict --probe
begira wayland --probe
begira config path --all
begira config show --json
```

Rutas habituales de modelos: variables `BEGIRA_OMNIPARSER_CMD`/`WEIGHTS`, `BEGIRA_DEXTER_CMD`/`WEIGHTS`, `BEGIRA_JEPA_MODEL` (o `BEGIRA_JEPA_MODEL_PATH`) y `$XDG_DATA_HOME/begira/models/`.

**Credenciales:** `begira config set` rechaza secretos en claro. Las claves `jev.api_key_ref` y `remote.token_ref` aceptan solo `env:<VAR>` o `asv://<ruta>` (Agent Secretless Vault).

## 6. Verificación real post-instalación

1. `begira doctor --json` — confirma `summary.error == 0`. Para navegador: `begira doctor --capability browser --json` (detecta `REPLACE-WITH-EXTENSION-ID`, `host_executable: false`, `host-contract-mismatch` y `host-version-mismatch`; tras corregir, recarga en `chrome://extensions`).
2. Smoke mínimo real (sin tocar apps del usuario):
   ```bash
   begira run -- sh -c 'echo ok'
   # Con el SOCK anunciado en la salida:
   begira wait --socket "$SOCK"
   begira revoke --socket "$SOCK"
   ```

## 7. Actualización y desinstalación limpia

- **Comprobar/actualizar:** `begira update --check --json` (auto-update online está en `not_run`). Con gestor externo usa `brew upgrade begira`. Para actualización offline verificada con respaldo y rollback automático (`$XDG_STATE_HOME/begira/update-backup/`):
  ```bash
  begira update --from-archive <tarball> --checksum <sha256-64-hex> \
    --target-bin ~/.local/bin/begira --dry-run --json
  ```
  (Repite sin `--dry-run` para aplicar.)
- **Desinstalar preservando datos:**
  ```bash
  begira uninstall --dry-run --json
  begira uninstall
  ```
  Elimina manifiestos de navegador y binario de usuario; **preserva `config_dir` (`~/.config/begira`) y `data_dir` (`findings`, `models`)**. Usa `--purge-cache` o `--purge-data --yes` solo si el usuario pide borrarlos. Si `install_source` es `homebrew` o `system_managed`, conserva el binario e indica el comando del gestor.

## 8. Degradación honesta y límites

Ante GPU, modelos, pesos, binarios (`whisper`, `piper`), productor OBI, gesto humano Wayland/Orca o credenciales ausentes: informa `NOT_RUN`, `absent_not_run` o `absent_declared` con el motivo y sigue con alternativas deterministas/semánticas. Los dobles (`omniparser-double@v1`, `dexter-double@v1`, `jepa-double@v1`) nunca acreditan un modelo real.

## 9. Skills hermanas (sin duplicar)

Delega fuera del alcance de Begira: credenciales ASV (`agent-secretless`), CI/release local (`pipelinek-local-ci`), evaluación UX (`ux-research`), regresión mínima (`delivery-first-testing`), tareas/hallazgos (`backlog-agile-workflow`) y coordinación de agentes (`delegated-task-loop`).
