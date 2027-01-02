---
name: pipelinek-local-ci
description: "Diseña, revisa y opera CI/CD local con PipelineK: bootstrap, scaffold, migrate, discover, review, plan, run, resume, diagnose, evidence, certify, publish y metrics. Descubre DSL real, reutiliza runs y produce evidencia sin CI remoto obligatorio."
metadata:
  version: "2.3.0"
---

# PipelineK local CI

Comprueba comando, realpath y `pipelinek version`. Si difieren del objetivo, IDENTITY_MISMATCH. Reutiliza wrappers y DSL comprobado. CI local sin GitHub Actions. `validate --compile-only` compila. `validate` evalúa código y requiere autorización.

Adopta el run antes de relanzar. Journal fuera del repo. Cancela solo recursos propios y espera terminal. Sin secretos en argv o logs. Exige `PIPELINE_CREDENTIALS_MASKING=required` en CI y certificación durable. Contrasta exit, eventos y RunFinished.outcome. Filtrado implica SUBSET. Publicar requiere permiso y verificación externa.

Consulta solo lo que falte.

- [¿Qué firma existe?](references/10-dsl-discovery.md)
- [¿Cómo recuperar un run interrumpido?](references/15-crash-resume.md)
- [¿Qué contratos asegurar antes de ejecutar?](references/when-contratos.md)
- [¿Cómo crear, migrar o revisar?](references/when-operaciones.md)
- [¿Cómo limitar y acreditar la ejecución?](references/when-presupuesto.md)
