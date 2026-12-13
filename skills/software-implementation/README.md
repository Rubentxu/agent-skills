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
