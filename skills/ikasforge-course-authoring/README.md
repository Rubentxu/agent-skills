# IkasForge Course Authoring

Skill independiente para agentes que crean y mantienen cursos nativos de IkasForge. No instala el Core, MCP, runtimes ni publica automáticamente.

## Instalar

Desde el proyecto donde trabajará tu agente, con Node.js/npm disponibles:

```bash
npx skills add Rubentxu/agent-skills --skill ikasforge-course-authoring
```

El instalador permite seleccionar agentes y ámbito. Para OpenCode puedes añadir `--agent opencode`; para instalación global añade `--global` solo si lo deseas. Si tu agente ya tiene gestor de skills, utiliza el mecanismo compatible. Consulta [skills.sh](https://skills.sh/) y revisa el contenido antes de instalar. No se requiere Node para el Core.

IkasForge: [descarga pública](https://rubentxu.github.io/pipelinek-academy/ikasforge/). Instala su Core por separado si no está disponible. Con el binario presente comprueba `ikasforge --version --json` y `ikasforge author help`. La conexión MCP es opcional; usa la CLI si el cliente no la ofrece.

## Ejemplos de peticiones

- «Crea un curso de cero a experto de este repositorio, con laboratorios reproducibles y una primera lección validada».
- «Actualiza las lecciones afectadas por esta release y prepara los paquetes para revisión».
- «Prepara un catálogo HTTPS para distribuir mis cursos; no lo publiques todavía».

La entrada [SKILL.md](SKILL.md) es breve y selecciona lentes bajo demanda —curso, Showcase, visual, director, Journey, Replay, entorno y laboratorio, ensayo, distribución y evolución— según los hechos observados en la versión efectiva, sin cargarlas todas al inicio. El [caso mínimo](examples/first-course.md) muestra la secuencia de autoría; el [piloto IKF-220](examples/pilot-ikf220.md) registra una exposición mínima ejecutada de principio a fin siguiendo solo esta skill; las [evaluaciones](tests/skill-evals.md) distinguen comprobaciones estructurales de pilotos reales. Los contratos se descubren en la versión del producto: las instrucciones no prometen que todos los entornos o versiones admitan cada operación.
