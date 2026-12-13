# Guard MCP en modo asesor

Configurar solo si la superficie MCP resuelve una necesidad real. Reutilizar un servidor autorizado si su versión y ámbito son adecuados; registrar una única entrada con binario absoluto estable. Revisar configuración, ámbito y cliente instalados; no reemplazar archivos completos, configurar todos los hosts ni publicar rutas/secretos.

En v0.27.5, `GUARD_MCP_ALLOWED_ROOTS` es una lista separada por comas. Ausente o vacía no admite rutas. Configurar únicamente raíces canónicas autorizadas para el proyecto y, si está fuera, el directorio dedicado del pack. Nunca usar el comodín, raíz del sistema, HOME completo o ampliar acceso para evitar una negativa. Evitar raíces con comas para esa versión; si la restricción no puede expresarse, usar CLI con alcance explícito. No proporcionar claves de aprobación ni habilitar herramientas con efectos no autorizados.

Descriptor stdio ilustrativo, no archivo completo (sustituir rutas):

```json
{
  "command": "/ruta/estable/cognicode-guard-mcp",
  "args": [],
  "env": {
    "GUARD_MCP_ALLOWED_ROOTS": "/ruta/proyecto-autorizado,/ruta/pack-autorizado"
  }
}
```

El servidor anuncia también capacidades que no pertenecen a la asesoría. Cuando el cliente permita filtro de herramientas, seleccionar solo las de observación necesarias realmente anunciadas (por ejemplo catálogo, scan, explicación, validación de pack, capacidades). Si el host no puede restringir efectos según política, no conectar ese MCP; utilizar la CLI autorizada. No ejecutar check, operaciones de promoción, escritura, red, certificación o aplicación automática desde esta skill.

## Cliente real

- **Claude Code:** observar `claude mcp add --help`, `claude mcp list`; registrar stdio con ámbito local y las variables permitidas, antes de los argumentos del ejecutable. [Guía oficial](https://code.claude.com/docs/en/mcp).
- **Codex:** observar `codex mcp add --help`, `codex mcp list`; usar el registro CLI disponible o la entrada `[mcp_servers.cognicode-guard]` con command/args/env del ámbito autorizado. [Guía oficial](https://developers.openai.com/codex/mcp).
- **OpenCode:** observar `opencode mcp add --help`, `opencode mcp list`; adaptar a type local, command como array y environment para las variables. Las versiones recientes usan mcp.servers y otras directamente mcp; comprobar el schema instalado. [Guía oficial](https://opencode.ai/docs/mcp-servers).
- **Otros:** usar la configuración stdio documentada del cliente. Si no es posible, explicar límites y ofrecer CLI. Nunca activar una segunda edición de guard-engineering upstream con gates de desarrollo del motor.

## Confirmar funcionamiento

Tras registro/recarga autorizada, comprobar initialize + notifications/initialized y tools/list paginado (o mecanismo equivalente del protocolo negociado), identidad y versión devueltas por el servidor, schemas y `guard_next_actions` si está anunciado. Probar scan/consulta de observación con fixture/pack autorizado y resultado conocido; comprobar que acceso fuera de raíces autorizadas es denegado mediante un fixture sintético propio, sin leer datos reales ajenos. No desactivar restricciones para pasar un smoke. El pack y sus referencias deben estar en el ámbito admitido; un rechazo de raíz no significa herramienta rota. Conservar evidencia, estado y gaps; si el cliente no conecta o no se puede probar, NOT_RUN o INSTALLED_NOT_VERIFIED. No repetir el preflight en cada tarea y no bloquear desarrollo por este proveedor.
