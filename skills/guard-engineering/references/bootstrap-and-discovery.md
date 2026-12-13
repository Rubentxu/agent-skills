# Bootstrap y diagnóstico de Guard (advisory)

Abrir solo ante petición de instalación/configuración/actualización o una necesidad material de análisis que el host no puede resolver. No añadir dependencia de entrega. Una instalación no autoriza crear rulepacks de producción, activar check, certificación, hooks, auto-fix ni gates.

## Navegar según estado observado

| Estado | Acción siguiente |
| --- | --- |
| CLI o MCP compatible ya funcional | reuse: no reinstalar ni actualizar por tarea |
| CLI suficiente | continue-cli |
| MCP requerido y no configurado | configure-mcp: [configuración](mcp-setup.md) |
| Herramienta ausente | offer-install: plataforma, tag, canal, efectos, destino; ejecutar si autorizado |
| Versión incompatible o actualización solicitada | plan-update: preparar versión nueva sin retirar anterior |
| Error de ruta, permiso, pack o cobertura | diagnose: resolver solo la precondición afectada; no confundir con fallo de instalación |
| Sin red, plataforma soportada, permiso o presupuesto | report-gap: NOT_RUN/PARTIAL/UNKNOWN y continuar |

Primero observar el catálogo del host, luego (si corresponde) `command -v cognicode-guard`, `command -v cognicode-guard-mcp`, `uname -s`, `uname -m` o equivalentes del SO. Comprobar el gestor propietario y rutas duplicadas. CLI: `cognicode-guard --version`, `--help`. MCP: handshake y serverInfo.version, no ejecutar el daemon suelto esperando que acepte --version.

## Fuente y plataforma

[Releases oficiales](https://github.com/Rubentxu/cognicode-guard/releases/latest), [guía de consumo](https://github.com/Rubentxu/cognicode-guard/blob/main/docs/CONSUMER.md). En el corte [v0.27.5](https://github.com/Rubentxu/cognicode-guard/releases/tag/v0.27.5) se publican dos binarios directos llamados cognicode-guard y cognicode-guard-mcp, SHA256SUMS y RECEIPT.md, SBOM y datos de procedencia. El [script de empaquetado del tag](https://github.com/Rubentxu/cognicode-guard/blob/v0.27.5/scripts/build-release-binaries.sh) declara Linux x86_64 musl como plataforma certificada. No asumir binarios para macOS, Windows o ARM64; si el host futuro es distinto, contrastar artefactos reales del tag. La release declara firma cosign y reproducibilidad bit a bit no medidas; verificar hash no acredita firma. Respetar exigencias corporativas de procedencia y mirrors/air-gap autorizados. No usar `cogh` para instalar Guard sin una capacidad oficial observada ni asumir que existe un paquete cargo publicado.

## Instalación de binarios oficiales (Linux x86_64)

Si existe instalación gestionada, usar su gestor; no crear otra copia activa. Para instalación directa autorizada, consultar metadatos de release, elegir tag explícito compatible y validar los assets exactos. Ejemplo de receta con gh y herramientas GNU de usuario; gh es opcional, no instalarlo solo por esta receta. Alternativa: descargar esos mismos tres assets desde los enlaces browser_download_url publicados, usando HTTPS y destino temporal propio, y aplicar las mismas verificaciones. No usar sudo ni ejecutar scripts remotos.

```bash
# Ejemplo: usar el tag que se haya comprobado y autorizado.
(
  set -eu
  tag=v0.27.5
  repo=Rubentxu/cognicode-guard
  stage="$(mktemp -d)"
  gh release download "$tag" --repo "$repo" --dir "$stage" \
    --pattern cognicode-guard --pattern cognicode-guard-mcp \
    --pattern SHA256SUMS
  cd "$stage"
  # Exigir una entrada por cada binario; no verificar rutas arbitrarias del manifiesto.
  awk '$2 == "cognicode-guard" || $2 == "cognicode-guard-mcp" { print }' SHA256SUMS > selected.sha256
  test "$(awk '$2 == "cognicode-guard" { n++ } END { print n+0 }' selected.sha256)" = 1
  test "$(awk '$2 == "cognicode-guard-mcp" { n++ } END { print n+0 }' selected.sha256)" = 1
  sha256sum --strict --check selected.sha256
  dest="$HOME/.local/opt/cognicode-guard/$tag"
  mkdir -p "$HOME/.local/opt/cognicode-guard"
  mkdir "$dest"  # falla si ya existe; no sobrescribir una instalación
  mkdir "$dest/bin"
  install -m 0755 cognicode-guard cognicode-guard-mcp "$dest/bin/"
  "$dest/bin/cognicode-guard" --version
  printf 'Binarios instalados en %s; staging: %s\n' "$dest/bin" "$stage"
)
```

Esta receta requiere ambos binarios para permitir CLI/MCP y no activa MCP ni cambia PATH persistente. El instalador debe comprobar previamente espacio, arquitectura, versión seleccionada y autorización del destino. Si solo se necesita CLI, descargar y validar exclusivamente ese asset con su entrada exacta. Si falla cualquier descarga, hash, formato o versión, no activar el candidato; informar y conservar diagnóstico/limpiar solo staging propio. Si el directorio versionado existe, verificarlo y reutilizarlo si corresponde. No ejecutar el binario si no hay evidencia de integridad. Se puede usar su ruta absoluta o ajustar PATH de la sesión; cualquier cambio persistente requiere autorización.

## Actualizar y volver atrás

Seleccionar una nueva release estable compatible; descargar/verificar en directorio propio por versión sin sobrescribir la anterior. Comprobar versión CLI, catálogo y smoke antes de cambiar el registro MCP o PATH autorizado. Si falla la nueva, mantener/reapuntar a la anterior y verificar de nuevo. No borrar recursos ajenos ni reiniciar procesos de otros workers. No inventar un comando self-update.

## Smoke de consumo y resultado

1. Usar `--version`, `--help`, `next-actions`; en v0.27.5 existen doctor y capabilities, pero confirmar ayuda instalada. Elegir catálogo real, no el inventario histórico.
2. CLI: validar un rulepack autorizado mediante rules validate y un scan focal en fixture propio no sensible con resultado esperado. El [ejemplo del tag](https://github.com/Rubentxu/cognicode-guard/tree/v0.27.5/examples/agent-target) es un punto de partida para un smoke, no política del usuario. No copiarlo a producción. Usar schema y ayuda reales; conservar código de salida, cobertura y observaciones. Un scan con observaciones (1 en v0.27.5) es compatible con funcionamiento; error o cobertura insuficiente no es PASS.
3. Si se requiere MCP, seguir [registro y alcance](mcp-setup.md). Si no hay pack autorizado del proyecto, declarar ese gap, no crear reglas ni escanear por rutina.
4. Emitir versión, binario efectivo, tag, verificación de integridad, superficie, smoke y límites. No declarar READY si solo se descargó o listó el catálogo. Reusar la observación en el mismo host/versión/ámbito. Nunca condicionar la entrega a Guard.

No activar check, policies, hooks, certificación o promoción durante el bootstrap. No hay necesidad de cambiar CogniCode CLI/MCP para que Guard esté disponible: son distribuciones distintas; la integración interna con cognicode-core no exige otro daemon.
