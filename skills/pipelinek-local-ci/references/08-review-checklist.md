# Checklist de review de una pipeline PipelineK

El modo `review` inspecciona por defecto. Produce evidencia por categoría y aplica cambios si el usuario lo pide o el encargo ya incluye corrección. No exige instalar PipelineK ni correr una pipeline; distinguir revisión de código, compilación y ejecución observada.

## Categorías

| Categoría | PASS | WARN/FAIL típicos |
|---|---|---|
| Identity | versión/path inequívocos | shim ambiguo, runtime != requested |
| Commands | todos existen en el repo/toolchain | placeholder, script/target inventado |
| DSL honesty | constructs soportados y validados | `post/when/agent/node/git` usados como si fueran reales |
| Stage anatomy | responsabilidad clara | mega-stage, stages ornamentales |
| Parallelism | branches independientes | writers compitiendo por el mismo output |
| Failure semantics | rojo permanece rojo | `|| true`, retry sobre fallo determinista |
| Observability | stdout/stderr/eventos utilizables | quiet, `/dev/null`, file-only logs |
| Durability | state fuera del repo y ownership entendido | DB compartida entre proyectos, resume concurrente accidental |
| Credentials | bindings/store y redacción | secretos en argv/log/artifact |
| Artifacts | stash/archive con consumidor claro | duplicación, allowEmpty que oculta fallo |
| Fast/slow lanes | checks focales vs integración/release delimitados | full suite tras cada edición o CI remoto duplicado |
| Migration | política única | Jenkins/Actions y PipelineK divergen |

## Procedimiento

1. Leer pipeline, políticas, wrappers y comandos referenciados; comprobar que targets y firmas tienen fuente real.
2. Si el runtime está disponible, identificar versión/capacidades pertinentes. Si falta, documentar la limitación sin iniciar bootstrap.
3. Si la compilación aporta evidencia necesaria dentro del encargo, usar `pipelinek validate --compile-only`; no ejecutar `validate` sin esa opción como si fuera estático, porque evalúa el cuerpo. No instalar runtime solo para completar esta casilla.
4. Evaluar las categorías afectadas con evidencia concreta y su alcance (`PASS`, `WARN`, `FAIL`, `NOT_RUN` o `NOT_MEASURED`). Un PASS de inspección no acredita runtime.
5. Si el encargo incluye ejecución confiable y autorizada, adoptar resultados vigentes o ejecutar la comprobación correspondiente y contrastar outcome/eventos. Una review solo de lectura cierra sin este paso.
6. Priorizar cambios por impacto en corrección, feedback y mantenibilidad; no completar cuotas de hallazgos.

## Salida

```text
Pipeline: pipeline.kts
PipelineK: <realpath> / <version>
Validation: PASS|FAIL|NOT_RUN — compile-only / ejecución, evidencia y alcance

Identity: PASS|WARN|FAIL — evidencia
Commands: ...
DSL honesty: ...
Stage anatomy: ...
Parallelism: ...
Failure semantics: ...
Observability: ...
Durability: ...
Credentials: ...
Artifacts: ...
Fast/slow lanes: ...
Migration: ...

Correcciones confirmadas, por prioridad (pueden ser cero):
- ...
```

Una pipeline que compila pero contiene una intención descartada o una feature unsupported es `FAIL`, no `WARN`.
