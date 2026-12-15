# ux-research

Prueba una interfaz, consigue un resultado para el usuario y explica dónde resultó difícil. Instalable por separado. [Entrada](SKILL.md) · [Navegación](references/navigation.md) · [Evaluaciones](tests/skill-evals.md).

```bash
npx skills add Rubentxu/agent-skills --skill ux-research
```

En un agente que tenga acceso a NextDraw y pueda actuar sobre la interfaz, basta con pedirle

> Aprende a utilizar NextDraw, crea una animación y dime qué mejorarías de su experiencia de usuario.

También se puede invocar explícitamente como `$ux-research` en los hosts que admitan esa sintaxis. La descripción orienta la selección del host. El texto exacto no es un comando especial. La exploración normal aprovecha las herramientas ya disponibles.

## Prueba integral en Linux o Bazzite

> $ux-research Prepara y prueba NextDraw en segundo plano.

El agente se encarga de localizar el proyecto, preparar el laboratorio local, ejecutar los recorridos y revisar los resultados. La primera preparación puede descargar varios GB. Necesita un paquete fiable o el repositorio y las herramientas de compilación, Python 3.10+, Podman sin privilegios y systemd de usuario. Para omitir NVIDIA añade «solo CPU». Para trabajar con lo instalado añade «sin descargas». [Guía de campaña](references/lenses/campaign.md) · [Instalación](references/installation.md).

Se espera un resultado que puedas ver, el camino que funcionó y mejoras priorizadas con evidencia. Si no puede guardar, debe distinguir la vista en pantalla del archivo entregado. Los datos sobre una sesión humana siempre se presentan por separado.

## Herramientas y modelos locales

Consulta la [guía de instalación para Linux y Bazzite](references/installation.md) y el [uso de los adaptadores](references/lenses/adapters.md). Elige solo lo que necesites. Playwright puede actuar por sí solo, Holo propone una acción por captura y Dexter ejecuta gestos cortos de ratón. Los modelos requieren servidores locales independientes. Ninguno es obligatorio para activar la skill.

Con Chromium y el entorno de la guía preparados, comprueba el círculo de prueba sin descargar pesos.

```bash
python scripts/adapters.py probe
python scripts/adapters.py compare --demo --scenario examples/compare.json
```

## Probar una web sin ocupar el escritorio

> Prueba en segundo plano la distribución estática que te indico, sin usar mi navegador. Intenta aplicar un filtro, comprueba el resultado y dime en qué pasos te has atascado.

Para [preparar el laboratorio](references/installation.md#laboratorio-en-linux) basta empezar con Podman sin privilegios y la demo de Playwright. Añade el planificador visual en CPU si quieres que decida los pasos. Reserva Dexter para gestos en GPU. La [guía de uso](references/lenses/background.md) explica cómo elegir la web y la tarea, lanzar, detener, contrastar resultados y analizar las capturas. Devbox es opcional.

## Utilidades sin conexión

Desde esta carpeta, Python 3.10+ y biblioteca estándar. Leen solo la entrada indicada y recursos propios. Escriben en stdout. No operan la aplicación, no llaman a servicios ni crean tareas.

```bash
python3 scripts/affordances.py examples/first-use.json
python3 scripts/journey.py examples/observations.json
python3 -m unittest discover -s tests -p 'test_*.py'
```

Los ejemplos son sintéticos. Estas comprobaciones prueban contratos y navegación. La evaluación en una aplicación real requiere el host interactivo. Para la prueba sin pistas, entrega al agente únicamente el prompt y acceso al producto. [Guía del evaluador tras el intento](examples/nextdraw.md).
