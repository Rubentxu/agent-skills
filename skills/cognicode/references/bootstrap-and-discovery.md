# Bootstrap y diagnóstico de CogniCode

Abrir esta lente solo si el usuario pide instalar/configurar/actualizar CogniCode o si falta una capacidad material. La versión del proveedor se descubre en el host, no se presupone por esta guía. La autorización de desarrollo no equivale automáticamente a autorización para descargar ejecutables, modificar configuración de usuario o confiar en un workspace.

## Siguiente acción (observar antes de actuar)

| Estado observado | Affordance / acción |
| --- | --- |
| MCP pertinente ya conectado o CLI funcional | reuse: reutilizar; no instalar ni buscar actualizaciones por tarea |
| CLI funciona y MCP no es necesario | continue-cli: conservar la ruta mínima |
| CLI funciona, MCP necesario pero ausente | configure-mcp: [configurar el cliente](mcp-setup.md) |
| Binario ausente | offer-install: presentar canal, plataforma, versión, destino y efectos; ejecutar si autorizado |
| Versión incompatible o actualización solicitada | plan-update: consultar release y gestor propietario |
| Instalación rota o rutas duplicadas | diagnose: identificar propietario, versión y PATH; reparar solo lo propio |
| Plataforma no publicada, falta de permiso/red o fallo persistente | report-gap: no insistir; continuar desarrollo ordinario |

Observar primero las herramientas nativas del host y las instalaciones conocidas; en shell Unix, `command -v cognicode`, `command -v cogh`, `command -v cognicode-mcp`, y `uname -s` / `uname -m` si hay que instalar. Usar `type -a` donde exista para detectar sombras de PATH. En otro SO, usar sus herramientas equivalentes. No ejecutar el binario MCP como un comando suelto si espera stdio. Si no hay acceso al entorno donde se ejecutará el agente, ofrecer instrucciones al usuario; no declarar instalado un binario de otra máquina.

## Elegir versión y canal

Fuentes oficiales: [releases](https://github.com/Rubentxu/CogniCode/releases/latest), [guía de distribución](https://github.com/Rubentxu/CogniCode/blob/main/docs/distribution/INSTALL.md), [matriz de plataformas](https://github.com/Rubentxu/CogniCode/blob/main/product/platforms.json). Consultar la documentación del tag elegido. Ejemplo comprobado en metadatos: [v0.109.0](https://github.com/Rubentxu/CogniCode/releases/tag/v0.109.0), Linux x86_64 GNU/musl. Windows, macOS y ARM64 no tenían artefactos estables en ese corte; no anunciar soporte futuro ni ejecutar binarios incompatibles. Si hay espejo corporativo autorizado, usarlo con el mismo tag/manifiesto y verificación; no asumir red en air-gap.

Preferir una instalación existente gestionada (cogh, mise, asdf, gestor aprobado). Cada gestor conserva propiedad de su capa. No mezclar instalaciones, instalar con sudo ni sobrescribir una configuración global sin permiso. Fijar tag reproducible compatible con política; resolver latest solo al inicio de una instalación/actualización autorizada, nunca en cada tarea. Verificar los assets y sumas de esa misma release.

## Instalación gestionada (Linux x86_64, ejemplo v0.109.0)

Si el gestor cogh no existe, la guía oficial ofrece un bootstrap que solo instala cogh. Descargar la versión del script del tag elegido a un directorio temporal propio, revisar efectos y verificar la procedencia antes de ejecutarlo; el instalador verifica los assets frente a SHA256SUMS. No ejecutar un pipe remoto directamente. Ejemplo de comandos para una sesión autorizada:

```bash
tag=v0.109.0  # ejemplo; sustituir por el tag compatible confirmado
stage="$(mktemp -d)" &&
curl -fL "https://raw.githubusercontent.com/Rubentxu/CogniCode/${tag}/install.sh" -o "$stage/install.sh"
```

Revisar el script obtenido y sus efectos. Solo después de comprobar descarga, procedencia y autorización, ejecutar en la misma sesión:

```bash
COGNICODE_VERSION="$tag" sh "$stage/install.sh" &&
export PATH="$HOME/.cognicode/bin:$HOME/.cognicode/shims:$PATH" &&
cogh --version &&
cogh init
```

Si una orden falla, no ejecutar las siguientes hasta resolver la causa. Si cogh ya existe, no repetir el bootstrap ni inicializar un hogar ya gestionado. Confirmar `cogh install --help` y la política del gestor instalado. Para instalar solo los componentes del perfil necesario (sin solicitar integración IDE automática):

```bash
profile=core  # usar reviewer en su lugar si se requiere MCP
cogh install mcp-server --version "$tag" --profile "$profile" &&
cogh current &&
cogh doctor &&
cogh where cognicode &&
cognicode --version
```

En v0.109.0, core contiene CLI y reviewer añade MCP. Los perfiles de instalación no son perfiles MCP. En reviewer, comprobar también `cogh where cognicode-mcp`. Omitir `--ide` deliberadamente para no solicitar registro IDE/activación de bundles upstream; los bundles pueden existir en el almacén versionado. Verificar los efectos del gestor real y el inventario de skills del host. Mantener la edición de agent-skills como única skill activa homónima; no borrar ni sobrescribir bundles ajenos. Si el gestor instalado no puede garantizar este comportamiento, usar el método de binarios separados.

Instalación alternativa: usar el tarball CLI y, si procede, el tarball MCP del target confirmado (no los tarballs sin target que son bundles de skills). Descargar a un directorio propio junto con SHA256SUMS del mismo tag; comprobar entradas exactas y hashes de cada archivo antes de extraer; inspeccionar miembros y extraer únicamente binarios en destino versionado propio, sin tocar el checkout. La guía oficial describe esta vía no gestionada. No registrar enlaces persistentes a /tmp o target/release. Si se usa mise/asdf, confirmar selección exacta del asset/lane y que el binario activo es el que administra ese gestor.

## Actualización, reparación y rollback

- Para cogh ya gestionado, `cogh latest` y `cogh update --dry-run` si la ayuda los anuncia; revisar cambios y autorización. `cogh update` conserva perfil según la guía de v0.109.0. No degradar reviewer a core por rutina. Actualizar cogh mismo mediante su gestor original.
- `cogh doctor`, `cogh reshim` y `cogh rollback` son opciones documentadas; usar reparación/rollback solo si aplican y están autorizados, comprobar el destino activo después. No tocar otras instalaciones ni configuraciones.
- En instalación directa, conservar versión anterior y preparar otra en paralelo. Cambiar solo el PATH/registro MCP autorizado cuando la nueva supere el smoke. Volver a la anterior si falla; no borrar recursos ajenos.

## Validación mínima y salida

1. Confirmar ruta efectiva y versión del CLI; ayuda y doctor si disponibles. Un archivo instalado no prueba capacidad.
2. Si se necesita MCP, seguir [configuración y handshake](mcp-setup.md) desde el cliente real, no asumir que funciona por doctor.
3. En fixture autorizado, hacer una consulta estructurada pequeña de identidad de símbolo/ubicación; para usarlo en un proyecto, sondear la capacidad relevante en su lenguaje siguiendo [discovery](discovery.md). No crear un índice global por rutina.
4. Informar de versión, interfaz efectiva, ruta, fuente/tag, cobertura, diagnóstico y limitaciones. Reutilizar la observación mientras host, ruta, versión, perfil y ámbito no cambien. Si no se hizo el smoke, INSTALLED_NOT_VERIFIED, no READY. La ausencia no bloquea la implementación ordinaria; la investigación CogniCode-only sí permanece BLOCKED si no se puede realizar.

Limpiar únicamente temporales propios cuando ya no se necesiten para diagnóstico. No activar telemetría remota, confianza del workspace ni permisos de escritura como parte del bootstrap.
