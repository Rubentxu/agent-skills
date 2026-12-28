# Software Implementation

Guía portable para un implementador autónomo o delegado. Entrada: [SKILL.md](SKILL.md). No depende de la instalación de otras skills ni requiere un nuevo workflow. Descubre el ecosistema por capacidades del host.

```bash
npx skills add Rubentxu/agent-skills --skill software-implementation
python3 scripts/affordances.py examples/fast-path.json
python3 scripts/affordances.py examples/architectural-question.json
python3 -m unittest discover -s tests -p 'test_*.py'
```

Los comandos Python anteriores se ejecutan desde la raíz de la skill instalada. No ejecutan herramientas del proyecto. Para listar rutas: pasar por stdin el JSON `{"schema_version":1,"intent":"catalog"}`.

Ver [evaluaciones](tests/skill-evals.md). No confundir tests del router con un piloto de agentes reales.

## Antes de editar

Aplica la [revisión preventiva](references/lenses/preventive-review.md) antes de elegir ubicación. El ejemplo fast-path devuelve ahora resolve-need sin activar proveedores. Tras decidir, el ejemplo after-review muestra la ruta implement. Los clientes que usen el router deben devolver la decisión según la [navegación](references/navigation.md). Sin router se aplican las mismas preguntas en la tarea.

## Selección preventiva

El agente identifica señales en la tarea y el código. Antes de decidir, `python3 scripts/affordances.py examples/preventive-signals.json` devuelve revisión general y lecturas especializadas deduplicadas. Los clientes deben recorrer todos los enlaces locales read-lens de esa respuesta. Las señales no conceden autoridad ni activan servicios externos. Consulta la [correspondencia](references/lenses/preventive-review.md#activación-por-señales).
