---
name: code-quality-evidence-review
description: "Revisa calidad de código, PR o release con evidencia reproducible. Úsala para contrastar arquitectura, contratos, pruebas, seguridad o rendimiento, con alcance proporcional al riesgo y sin presuponer lenguaje ni herramientas."
---

# Calidad de código basada en evidencias

Responde una pregunta concreta sobre el código o una campaña global elegida. Una convención de diseño solo es exigible si el proyecto la adopta con autoridad vigente o existe una consecuencia técnica demostrable.

## Invariantes

- Fija repositorio, revisión, base del diff, árbol de trabajo, alcance y límites de acceso. Conserva políticas aplicables y distingue regla humana comprobada, documento no autenticado, preferencia del auditor y comportamiento observado.
- Etiqueta evidencia como `EJECUTADO`, `CÓDIGO`, `DOCUMENTADO`, `HISTÓRICO`, `INFERIDO` o `NO VERIFICADO`. Un test presente no ha pasado; un recibo de otro SHA no acredita el actual; una alerta automática es un candidato.
- Ninguna ausencia, porcentaje, CVE o estado de CI se presenta como medido sin respaldo. Contrasta productor y consumidor, exclusiones, generados y carga dinámica antes de concluir.
- Respeta la autorización existente para ejecutar, instalar, modificar o enviar datos a terceros. Una revisión de solo lectura puede terminar con evidencia estática y límites explícitos. No expongas secretos en los hallazgos.
- Comparte el plan y presupuesto de validación vigente. Una revisión focal no dispara doce dimensiones, herramientas adicionales, suite completa ni un gate nuevo.

Al revisar un evolutivo activa `evolution-review` para reconstruir la intención, cuestionar el instrumento y separar lo ejecutado, inspeccionado e inferido. Intenta refutar la conclusión con datos crudos antes de recomendar cierre.

## Ruta mínima

1. Recupera el diff o componente y las fuentes necesarias. Reutiliza evidencia cuando su revisión, alcance y condiciones sigan siendo válidos; consulta [método y severidad](references/01-evidence-workflow.md) para clasificarla.
2. Formula la hipótesis y el resultado que la refutaría. Selecciona las dimensiones afectadas por el diff, consumidores y riesgos transversales; declara el resto fuera de alcance. Las doce dimensiones corresponden a una auditoría global solicitada.
3. Lee ambos lados del contrato y descarta falsos positivos. Usa herramientas disponibles solo si resuelven una incertidumbre concreta. Los comandos, versiones, configuración y límites deben permitir repetir la comprobación.
4. Ejecuta las verificaciones autorizadas necesarias. Conserva los gates exigidos para integración/release y evidencia del SHA pertinente; distingue fallo, timeout, flakiness, omitido y no ejecutado.
5. Termina al resolver la pregunta o agotar el límite. Entrega defectos confirmados, riesgos y pendientes por separado, con siguiente acción. **Cero defectos confirmados** es una salida válida; no completes cuotas.

## Ayuda bajo demanda

| Pregunta | Material |
|---|---|
| Cobertura de una auditoría global o dimensión concreta | [Dimensiones](references/02-dimensions-playbook.md) |
| Diseño, dependencias, SOLID o connascence | [Arquitectura](references/03-architecture-connascence.md) |
| Diagnóstico del stack observado | [Recetas por lenguaje](references/04-language-recipes.md) |
| Medición que requiere una herramienta | [Catálogo](references/05-tool-catalog.md) |
| CLI ausente y alternativa de instalación autorizada | [Gestores](references/08-installation-managers.md) |
| Tests, CI, rendimiento y observabilidad | [Validación](references/06-test-ci-performance.md) |
| Vulnerabilidades, amenazas o supply chain | [Seguridad](references/07-security-supply-chain.md) |
| Presentar un informe completo | [Plantilla](assets/report-template.md) y [ejemplo sintético](examples/example-audit.md) |

La ayuda breve o guiada cambia la explicación, nunca la severidad, los permisos o las garantías. `scripts/context_inventory.py` es un inventario opcional de solo lectura, no una evaluación de calidad. Las [evaluaciones](tests/skill-evals.md) se usan al mantener la skill.

## Contrato de salida

Cada defecto confirmado incluye **Severidad / Ubicación / Evidencia / Impacto / Recomendación**, con criterio reproducible de cierre. Separa deuda histórica y propuestas. Las búsquedas negativas declaran alcance y patrones; connascence o cobertura exigen método y límites; una vulnerabilidad requiere paquete, versión y contexto aplicables.

Si hay tareas o decisiones relacionadas, enlaza sus IDs y fuentes sin crear otra autoridad. No conviertas una verificación pendiente en PASS ni una inferencia en incumplimiento de política.

## Asesoría opcional

Si guard-engineering está disponible y hay una pregunta de arquitectura o calidad concreta, reutilizar su observación con alcance, fingerprint, versión y gaps. Guard es no bloqueante; contrastar candidatos mediante evidencia independiente autorizada y no elevar automáticamente severidad, crear tareas o añadir gates. Si no hay detector o cobertura, declarar el límite. Respetar CogniCode-only cuando esté activo; una revisión separada no es evidencia del diagrama.
