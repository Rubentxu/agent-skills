# Capacidades del host, no adaptadores ficticios

Consultar las herramientas efectivamente anunciadas por el host y sus restricciones. No inferir que una API está disponible solo por el producto instalado.

| Capacidad | Evidencia requerida | Degradación |
| --- | --- | --- |
| fresh | herramienta real que crea conversación independiente | NOT_RUN |
| background | ejecución no bloqueante real | delegación síncrona |
| notify | notificación nativa de resultado | esperar retorno nativo |
| progress | eventos de avance accesibles | checkpoints al retorno |
| steer | canal de mensajes al worker activo | corrección posterior |
| cancel | interrupción real confirmable | no abrir sustituto hasta reconciliar |
| resume | continuación de identidad existente | fresh tras reconciliar |

Claude Code, Codex y OpenCode exponen distintas capacidades según versión, configuración e interfaz. Consultar [Claude Code](https://code.claude.com/docs/en/sub-agents), [Codex](https://developers.openai.com/codex/subagents), [OpenCode](https://opencode.ai/docs/agents/). No usar CLI headless como fallback ni sesiones nuevas lanzadas por scripts. Solo recibir resultados reales del host.

Canary: comprobar aislamiento conversacional y permisos; registrar trazas y limitaciones. Un prompt de solo lectura no impone permisos; para Goldfish exigir restricciones efectivas según su contrato. Si no hay aislamiento suficiente, registrar NOT_RUN o limitación expresa según la skill.

No instalar plugin, daemon, SDK ni adaptador ACP por defecto. Cualquier instrumentación futura será opcional y dependiente del host.

Ejecutar los [canaries nativos](host-canaries.md) en un entorno desechable; el helper host_probe.py proyecta capacidades con evidencias declaradas, sin certificar runtime. Separar disponibilidad de fresh y permisos efectivos Goldfish.

## Autoridad de continuidad y Goals del host

Distinguir el Goal global (objetivo del proyecto) del criterio de salida de sesión. Elegir un solo controlador: native-goal, delegated, supervised o cooperative. Un Goal nativo activo que fuerza continuación compite con un supervisor externo; hooks técnicos de seguridad no son autoridades de continuidad y no se deshabilitan. Antes de lanzar/reanudar, observar el registro efectivo de Goals/hooks (incluidos sesión, perfiles, plugins y mecanismos internos); ausencia de entradas en settings no prueba ausencia. Si hay conflicto o incertidumbre material, conservar checkpoint y resolver por la interfaz real del host o intervención del usuario; no alterar configuración ni elevar topes automáticamente. La salida cooperativa no prueba que el host pueda detenerse.

El host_probe proyecta por separado `continuationCapabilities` (goalObserve, goalConfigure, goalPause, goalClear, stopObserve), solo con canarios PASS y referencias; no son permisos ni garantías. No mezclar con el objeto capabilities legado. Para el router, cuando la continuación sea relevante, proporcionar `continuationAuthority` con controller, nativeGoal (active/inactive/unknown), nativeCompatible (boolean o null, solo relevante si el controlador es native-goal), competingContinuation (active/inactive/unknown, excluye controles de seguridad y el propio controlador), evidenceRef. El router no lanza/reanuda automáticamente si la observación indica CONFLICT/UNKNOWN. La ausencia del campo conserva compatibilidad v1 y no demuestra ausencia de conflicto. En un host sin observación disponible, no inventar un Goal ni configurar otro mecanismo automático; usar la vía cooperativa autorizada o pedir al operador la comprobación necesaria.

Si el Goal nativo es la autoridad elegida, su condición debe admitir salida con trabajo pendiente cuando no quede acción ejecutable, haya espera externa o presupuesto agotado; conservar AC/DoD y el objetivo global sin declarar Done. Eliminar/pausar Goals solo mediante capacidad real y autorización; comprobar efecto. No ejecutar comandos slash por shell ni recomendar elevar límites de hooks como solución. Si se mantiene un hook propio de continuidad, no debe bloquear recursivamente un Stop/SubagentStop ya activo (p. ej. stop_hook_active en hosts que lo exponen); esto no modifica ni elude hooks de seguridad.
