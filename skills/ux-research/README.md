# ux-research

Prueba una interfaz, consigue un resultado para el usuario y explica dónde resultó difícil. Instalable por separado. [Entrada](SKILL.md) · [Navegación](references/navigation.md) · [Evaluaciones](tests/skill-evals.md).

```bash
npx skills add Rubentxu/agent-skills --skill ux-research
```

En un agente que tenga acceso a NextDraw y pueda actuar sobre la interfaz, basta con pedirle

> Aprende a utilizar NextDraw, crea una animación y dime qué mejorarías de su experiencia de usuario.

También se puede invocar explícitamente como `$ux-research` en los hosts que admitan esa sintaxis. La descripción orienta la selección del host. El texto exacto no es un comando especial. La skill no instala navegadores ni modelos. Utiliza las herramientas y permisos que ya tenga el agente.

Se espera un resultado que puedas ver, el camino que funcionó y mejoras priorizadas con evidencia. Si no puede guardar, debe distinguir la vista en pantalla del archivo entregado. Los datos sobre una sesión humana siempre se presentan por separado.

## Utilidades opcionales

Desde esta carpeta, Python 3.10+ y biblioteca estándar. Leen solo la entrada indicada y recursos propios. Escriben en stdout. No operan la aplicación, no llaman a servicios ni crean tareas.

```bash
python3 scripts/affordances.py examples/first-use.json
python3 scripts/journey.py examples/observations.json
python3 -m unittest discover -s tests -p 'test_*.py'
```

Los ejemplos son sintéticos. Estas comprobaciones prueban contratos y navegación. La evaluación en una aplicación real requiere el host interactivo. Para la prueba sin pistas, entrega al agente únicamente el prompt y acceso al producto. [Guía del evaluador tras el intento](examples/nextdraw.md).
