# Verificación progresiva acotada a cambios

## Objetivo

Optimizar coste sin inventar garantías. Un resultado filtrado es `SUBSET`; NUNCA convertirlo en PASS de `FULL`. La política de cada proyecto decide cuándo exige full, certificación independiente o gates adicionales.

## Planificador local implementado (sin ejecutar tests)

La skill incluye `scripts/impact-plan.py`, herramienta read-only con solo Git local + Python stdlib:

```bash
python3 "<ruta-instalación-skill>/scripts/impact-plan.py" --root . --base "<commit-local-validado>"
python3 "<ruta-instalación-skill>/scripts/test_impact_plan.py"
```

El esquema `pipelinek.impact-plan/v1` expresa `DOC_GATE_CANDIDATE`, `AFFECTED_CANDIDATE`, `FULL_REQUIRED_AT_INTEGRATION` o `NO_CHANGES`. NO prueba consumidores inversos, no genera comandos ni concede PASS; es una propuesta de alcance previa a consultar el build real. Nunca descargar refs remotas para obtener la base. Si el análisis reconoce un módulo pero no su red de dependencias, el agente debe ampliar a consumidores o gate completo según el riesgo.

## Procedimiento (offline, reproducible)

1. Fijar base real `BASE` y worktree; observar `git diff --name-status BASE..HEAD`, `git diff --name-status`, `git diff --cached --name-status` y `git ls-files --others --exclude-standard`. Distinguir staged, unstaged, untracked, renames, borrados y submódulos. Una base no verificada produce `UNKNOWN_BASE`.
2. Descubrir mapa de componentes del build existente (Gradle projects, Cargo workspace, Go modules/import graph, Python packages/pytest, JS workspaces, IaC objects). Herramientas externas como CogniCode/Groma pueden enriquecerlo, pero son opcionales y NO sustituyen el grafo del build.
3. Expandir dependientes inversos y puntos de contrato: API pública, serialización, compiler/runtime, build logic, lockfiles, security, infraestructura de tests, distribución. Si la relación es incierta, ampliar a componente/ci completo o devolver `COVERAGE_UNKNOWN`; nunca dejar selección vacía como verde.
4. Orden: `IMMEDIATE` (comando afectado) → `AFFECTED` (consumidores/contract tests) → `FULL` (política de integración/batch) → `CERTIFY` (artefacto publicado y consumidor). No ejecutar todos los niveles por reflejo.
5. Ejecutar con comandos descubiertos en el repo, sin generar flags no soportados. Gradle, Cargo, pytest, Go y otros tienen mecanismos propios de incrementalidad: preferirlos a duplicar caches/heurísticas en PipelineK.
6. Comparar exit + `RunFinished.outcome`, pruebas realmente medidas, skips, artefactos y fuente. Un run sin pruebas requeridas es `NOT_MEASURED`.
7. Generar evidencia de alcance y adjuntar referencia ligera en Backlog solo si es pertinente. No exigir recibo externo por tarea.

## Riesgos especiales

- Un cambio solo documental no debe disparar E2E si no altera contrato ejecutable; sí comprobar enlaces o publicación si es la garantía pedida.
- Un cambio de DSL, motor, redactor de secretos, esquema o serializer puede afectar a todos los consumidores: ampliar cobertura.
- Tests seleccionados por nombre/glob sin coincidencias NO son éxito. Verificar reportes para discriminar tests ejecutados de cache/up-to-date.
- Las suites de integración con estado externo, secretos, recursos mutables o dependencia de reloj no permiten reutilización automática por compartir SHA.
- No usar `retry` sobre fallos deterministas, ni `|| true` para lograr verde, ni suprimir STDERR.

## Ejemplo del repositorio de PipelineK (NO receta universal)

```bash
scripts/verify-all.sh --list
scripts/verify-all.sh --stage 3 --module ':pipeline-domain'
scripts/verify-all.sh            # solo en frontera de integración acordada
```

Estos flags pertenecen al script de PipelineK. Para otros repositorios descubrir wrappers reales; no inventar que cualquier `pipeline.kts` acepta `--stage`.

## Ejecución bajo presupuesto compartido

Si delivery-first-testing está observada, su política y governor son autoridad de planificación: usar impact-plan.py solo como proveedor de señales, no como segunda decisión de gates. Tras preflight y elección del usuario, ejecutar los instrumentos REQUIRED/optativos que el plan autoriza; no disparar IMMEDIATE→AFFECTED→FULL→CERTIFY por reflejo. Adoptar operaciones y evidencia originales, reservar recursos para distribución, configurar timeouts reales antes de arrancar y un wakeup nativo al deadline. Observar eventos Stage/Step/Run y presión material, enviar remainingMs y elapsedMs al governor mediante el host. Usar control de cancelación por identidad y versión realmente soportados; consultar help/capabilities y journal, nunca inventar CLI ni matar por nombre. Gate indivisible: no prometer corte granular, negociar composición o cancelar operación propia segura y rescatar recibos. Reconciliar CANCEL_REQUESTED/UNKNOWN antes de soltar reservas. Una terminación parcial no es PASS global. Si no hay integración efectiva de eventos/timer, ejecutar checks granularmente con límites nativos y reevaluar entre ellos; no iniciar un gate largo ininterrumpible por defecto.

### Elegir ejecutor

Con delivery-first-testing instalada y comandos locales propios (sin daemon ni efectos remotos), su adaptive_local.py permite ejecutar una slice acotada sin crear otro pipeline. Para PipelineK real, mantener la ejecución nativa, journal y control de cancelación observado: el adaptador POSIX no cancela un worker remoto ni el controlador. En cada transición de etapa/terminal o timer nativo, proyectar recibos y métricas al governor; ante RECONCILE_DESTINATION continuar release sin volver a ejecutar checks vigentes. No usar runs cancel como sustituto de cancelación de un run activo: seguir semántica del runtime instalado.

Para un run PipelineK service/2 completo y propio, usar [adopción nativa acotada](16-native-budget.md); nunca cancelar un run mixto o reanudable por otro actor. Si el host usa eventos, mantenerlos como autoridad; el watcher es fallback acotado y no certifica por sí mismo.
