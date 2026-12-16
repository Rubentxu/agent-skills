---
name: behavioral-porting
description: "Guía un port de comportamiento desde un original fijado, con autoridad, oráculo, fixture, comparador y garantías explícitas antes de efectos. Úsala para portar o verificar paridad, reproducir un tutorial con mutantes localizados o componer rust-anything con Backlog y delegated-task-loop sin tracking paralelo."
---

# Behavioral Porting

Portar comportamiento observable sin confundir inspección con ejecución ni convertir una ausencia en éxito. La autoridad del trabajo y su aceptación viven en la tarea Backlog; esta skill fija el contrato de evidencia y la composición técnica.

## Antes de producir efectos

Declarar en la tarea o handoff vigente, antes de escribir o ejecutar cambios:

- **Autoridad**: tarea, AC/DoD, revisión, permisos y destino autorizado. Lecturas, etiquetas o recomendaciones no conceden permisos.
- **Baseline/oráculo**: revisión y digest fijados del original, ejecutable usado y procedencia (p. ej. `compat/oracle.lock`).
- **Fixture**: proyecto y configuración versionados; el runner no descarga nada de forma implícita.
- **Comparador**: canales comparados, normalizaciones declaradas y localización exigida a un `FAIL`.
- **Garantías pendientes**: qué falta por demostrar y con qué instrumento; un hueco es `NOT_RUN`, `BLOCKED` o `STALE`, nunca `PASS`.

Separar siempre `SOURCE_INSPECTED` (leído en fuente, lock o documento) de `EXECUTED` (comando, salida, código de salida y digests). Lo inspeccionado no acredita comportamiento. Ver [contrato de evidencia](references/contract.md).

## Componer, no duplicar

- **Backlog** (`backlog-agile-workflow`) conserva trabajo, dependencias, aceptación y cierre; **delegated-task-loop** conserva la coordinación con una sola autoridad. Con anclas suficientes, `PREPARE_MINIMAL` permite continuar sin preparador adicional ni devolver un documento al supervisor. No crear tracker, scheduler, claims ficticios ni documento de progreso paralelo.
- **delivery-first-testing** elige verificación proporcional y reutiliza evidencia; **software-knowledge** aporta contexto. CogniCode y Guard son proveedores opcionales de asesoría/contexto: su ausencia no decide readiness ni cierre y una sugerencia no crea tareas ni reservas automáticamente. PipelineK local se usa en las verificaciones pertinentes, sin convertirlo en requisito de cada delegación.
- **rust-anything** fijado es guía técnica dentro del worker nativo: `analyze`/`record`/`diff` o `app record`/`app replay`. No lanzar `go --agent` ni crear otro sistema de claims en `MAP.md`; `TASK`, `MAP`, `DECISIONS`, `gate`, `reports` y `obligations` son derivados técnicos enlazados a tarea/decisión canónicas y evidencia de alcance declarado, sin pausas de aprobación por unidad ni `Done` independientes de los AC del Backlog. Ver [composición rust-anything](references/rust-anything-composition.md).

## Comparar con el runner del producto

Referenciar el runner y el oráculo del producto en vez de duplicarlos: `compat/runner/run_compat.py` + `compat/oracle.lock`. Registrar `PASS`, `FAIL`, `BLOCKED`, `NOT_RUN` o `STALE`; `NOT_RUN`, `BLOCKED` y `STALE` no son éxito y un `FAIL` debe localizar la diferencia (paso, canal y línea o campo). Ver [runner y estados](references/hodei-boards-runner.md) y el [tutorial reproducible](references/tutorial.md).

## Cerrar

Exigir evidencia ejecutable atribuida a revisión, configuración y comandos; si falta una garantía, conservar candidato, operaciones y pendientes. La skill no declara paridad completa ni `Done`: decide el flujo Backlog con AC/DoD demostrados. Límites: sin instalación automática de plugins, sin copiar skills externas sin licencia y utilidad, sin gate administrativo por tarea. El producto debe poder ejecutarse sin la skill instalada.
