# Configuración MCP de CogniCode

Usar si el cliente necesita MCP, no si CLI ya resuelve la pregunta. Reusar servidor compatible; antes de registrar, observar versión del cliente, catálogo efectivo, configuración y ámbito actual. Modificar solo la entrada autorizada; preferir configuración local al proyecto o usuario acotada al proyecto según el host, sin sobrescribir otras entradas. No publicar rutas personales/secretos en Git.

En la release de referencia v0.109.0, el servidor stdio soporta `--cwd`, `--read-only`, `--profile default|full|legacy`. Comprobar ayuda real antes de configurar. Usar ruta absoluta estable observada mediante `cogh where cognicode-mcp` (o binario versionado directo). Elegir default y ampliar perfil solo por capacidad material ausente. La lectura no habilita ejecución de código del checkout: no pasar `--trust-workspace` ni `COGNICODE_TRUST_WORKSPACE=1` sin autorización separada, ya que el LSP puede ejecutar build scripts/proc-macros. No activar `--allow-write` ni exportación de telemetría para esta integración.

Descriptor orientativo (sustituir ambas rutas por las observadas; no aplicar como archivo completo):

```json
{
  "command": "/ruta/estable/cognicode-mcp",
  "args": ["--cwd", "/ruta/proyecto-autorizado", "--read-only", "--profile", "default"]
}
```

## Adaptar al cliente

- **Claude Code:** consultar `claude mcp add --help`, `claude mcp list`; registrar servidor stdio con ámbito local y el descriptor anterior. Validar sintaxis instalada (las opciones van antes del separador de argumentos). [Guía oficial](https://code.claude.com/docs/en/mcp).
- **Codex:** consultar `codex mcp add --help` y `codex mcp list`; registrar command/args mediante CLI soportada o entrada `[mcp_servers.cognicode]` en config.toml del ámbito autorizado. [Guía oficial](https://developers.openai.com/codex/mcp).
- **OpenCode:** consultar `opencode mcp add --help` y `opencode mcp list`. Las versiones recientes usan `mcp.servers`, con type local y command como array que incluye argumentos; versiones anteriores usan entradas directamente bajo mcp. Usar el schema de la versión instalada, no copiar configuraciones de otra versión. [Guía oficial](https://opencode.ai/docs/mcp-servers).
- **Otros:** seguir el mecanismo stdio documentado por el cliente real. Si no permite registro o recarga, entregar instrucciones precisas y usar CLI autorizada cuando sea suficiente.

No usar `cogh install --ide all` ni importar automáticamente skills upstream: la guía activa de ingeniería se mantiene en agent-skills. No solicitar configuración de todos los clientes si el usuario usa uno.

## Comprobar que funciona

Abrir/recargar el cliente solo con autorización; no reiniciar sesiones de otros usuarios/workers. El cliente debe iniciar el proceso correcto y realizar initialize + notifications/initialized y tools/list paginado (o mecanismo equivalente de su versión MCP). Verificar versión/identidad, directorio efectivo y schema anunciado. Probar una consulta de solo lectura acotada a un símbolo conocido. Ausencia de grafo, perfil limitado o problema de lenguaje son gaps distintos. stdout transporta protocolo; logs van por stderr. No declarar READY por un listado de servidores o un handshake sin consulta funcional. Reutilizar sesión compatible y volver a descubrir ante cambio material.
