# delivery-first-testing

Skill portable con entrada breve en `SKILL.md`, lentes consultadas por decisión pendiente y navegación local. El agente elige estrategia dentro de garantías, alcance y presupuesto; los perfiles V0–V4 no obligan a recorrer todas las comprobaciones ni a abrir revisores.

La autoridad de CI permanece en el proyecto. La skill ofrece selección, reutilización de evidencia, presupuesto y adaptadores locales opcionales para comandos propios cancelables, además de una [plantilla de Harness Base](assets/test-harness-base/README.md). Se versiona la base, no los escenarios efímeros. La plantilla proporciona ejecución aislada, timeout, evidencias locales y limpieza de procesos/contenedores registrados.

Reutilizar autorización y recibos vigentes. Distinguir presupuesto del objetivo, timeout del comando y espera de interfaz. Cambiar de modelo o darle más ejemplos no rebaja garantías. La comparación de instrucciones breves es opt-in y utiliza recibos/telemetría existentes, sin otro gate ni nuevas ejecuciones para rellenar métricas.

## Activación

«Desarrolla esta feature con pruebas rápidas», «los UAT se rompen al refactorizar», «qué conservar como regresión», «audita costes del harness», «el gate tarda demasiado para lo que cambio», «¿puedo fiarme de este selector de tests?», «prepara merge», «certifica release».

## Uso

```bash
python3 skills/delivery-first-testing/scripts/affordances.py \
  skills/delivery-first-testing/examples/session-feature.json
python3 -m unittest discover -s skills/delivery-first-testing/tests -p 'test_*.py' -v
```

El router **no ejecuta tests ni escribe en el repo**. La respuesta JSON solo anuncia acciones que el agente puede considerar según observaciones supplied. La ejecución real usa los comandos y políticas del repositorio elegido; ejemplos no autorizan cambios en otros repositorios.

## Regla de conservación

UAT temporal aceptado ≠ regresión automática. Conservar únicamente contratos públicos o riesgos cuya protección no esté cubierta con una prueba más simple. Seguridad, persistencia, durabilidad, concurrencia, privacidad y distribución requieren una garantía duradera, pero no necesariamente el E2E original.

## Instalación de la skill desde el repo publicado

```bash
npx skills add Rubentxu/agent-skill --skill delivery-first-testing --agent opencode
```

Probar la plantilla sin infraestructura externa:

```bash
bash skills/delivery-first-testing/tests/test_harness.sh
```

La publicación y su descubrimiento por skills.sh son validaciones separadas. Las pruebas locales cubren navegación, selección, presupuestos y adaptadores con procesos/fixtures aislados; no acreditan suites ni entregas reales de CogniCode, PipelineK, Fabric o agentchanges. Las evaluaciones de comportamiento del agente se distinguen de los tests de scripts.
