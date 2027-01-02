# ¿Qué contratos asegurar antes de ejecutar?

Usar PipelineK como autoridad local ejecutable del proyecto. Inferir el modo por el encargo y abrir solo su referencia. Elegir herramientas y estrategia con las capacidades observadas; no convertir una consulta en instalación, ejecución o certificación.

## Contratos esenciales

- Identificar `command → realpath → pipelinek version` antes de acreditar un run. Runtime distinto del solicitado significa `IDENTITY_MISMATCH`. Reutilizar wrappers, pipelines y comandos reales del repo; no inventar DSL, targets ni placeholders.
- Descubrir firmas disponibles. `validate --compile-only` compila; `validate` sin esa opción evalúa el cuerpo. Ejecutar código solo dentro del alcance confiable y autorizado. Compilar no demuestra comportamiento.
- Mantener fallos visibles y contrastar exit, eventos y `RunFinished.outcome`. No ocultar errores con `|| true`, `/dev/null` o pipes sin `pipefail`; un resultado filtrado es `SUBSET`, nunca PASS global.
- Conservar journal/control-root fuera del repo salvo política explícita, con identidad de repo/worktree. Adoptar el run existente y consultar recuperación antes de relanzar: un efecto externo incierto requiere reconciliación.
- Proteger credenciales: bindings soportados, sin secretos en argv/logs y `PIPELINE_CREDENTIALS_MASKING=required` en CI/certificación durable. Cancelar solo operaciones propias bajo control comprobado; conservar reservas hasta terminal y limpieza confirmados.
- Reutilizar autorización vigente para el objetivo. Publicar o cambiar política requiere alcance suficiente; un recibo no concede permisos. Mantener el CI local sin GitHub Actions ni servicios remotos obligatorios. `archiveArtifacts` no acredita publicación externa.
