# ¿Qué lente y formato de salida corresponden?

Ejecuta los comandos desde la raíz de la skill salvo indicación distinta.

## Ayuda bajo demanda

| Pregunta | Material |
|---|---|
| Cobertura de una auditoría global o dimensión concreta | [Dimensiones](02-dimensions-playbook.md) |
| Diseño, dependencias, SOLID o connascence | [Arquitectura](03-architecture-connascence.md) |
| Diagnóstico del stack observado | [Recetas por lenguaje](04-language-recipes.md) |
| Medición que requiere una herramienta | [Catálogo](05-tool-catalog.md) |
| CLI ausente y alternativa de instalación autorizada | [Gestores](08-installation-managers.md) |
| Tests, CI, rendimiento y observabilidad | [Validación](06-test-ci-performance.md) |
| Vulnerabilidades, amenazas o supply chain | [Seguridad](07-security-supply-chain.md) |
| Presentar un informe completo | [Plantilla](../assets/report-template.md) y [ejemplo sintético](../examples/example-audit.md) |

La ayuda breve o guiada cambia la explicación, nunca la severidad, los permisos o las garantías. `scripts/context_inventory.py` es un inventario opcional de solo lectura, no una evaluación de calidad. Las [evaluaciones](../tests/skill-evals.md) se usan al mantener la skill.

## Contrato de salida

Cada defecto confirmado incluye **Severidad / Ubicación / Evidencia / Impacto / Recomendación**, con criterio reproducible de cierre. Separa deuda histórica y propuestas. Las búsquedas negativas declaran alcance y patrones; connascence o cobertura exigen método y límites; una vulnerabilidad requiere paquete, versión y contexto aplicables.

Si hay tareas o decisiones relacionadas, enlaza sus IDs y fuentes sin crear otra autoridad. No conviertas una verificación pendiente en PASS ni una inferencia en incumplimiento de política.

## Asesoría opcional

Si guard-engineering está disponible y hay una pregunta de arquitectura o calidad concreta, reutilizar su observación con alcance, fingerprint, versión y gaps. Guard es no bloqueante; contrastar candidatos mediante evidencia independiente autorizada y no elevar automáticamente severidad, crear tareas o añadir gates. Si no hay detector o cobertura, declarar el límite. Respetar CogniCode-only cuando esté activo; una revisión separada no es evidencia del diagrama.
