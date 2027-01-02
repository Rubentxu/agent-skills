# ¿Qué bloquea la operación y cómo acreditarla?

## Reglas no negociables

1. No pidas, leas, exportes, imprimas ni copies material secreto.
2. No inspecciones el vault, `/proc`, environment, argv ni logs para recuperar credenciales.
3. No inventes un comando ASV cuando exista un `link` anunciado.
4. Ejecuta `invoke.program` + `invoke.argv` como argv estructurado; no lo conviertas en `sh -c`.
5. Valida `schema`. Si no soportas la versión, detente y diagnostica.
6. Una capability disponible no equivale a autorización. El broker decide.
7. `requires_human=true` es un stop: no autoapruebes ni busques bypass.
8. No ejecutes `asv-brokerd` directamente salvo diagnóstico explícito; para producto usa `asv setup/status/doctor` y los links anunciados.
9. Si ASV no anuncia una operación, no la simules con un secreto de otra vía.
10. Reporta hechos observados: versión/schema, status, operación, resultado y bloqueo; nunca atribuyas una verificación que no ejecutaste.

## Flujo mínimo

```text
intención
  ↓
asv agent discover --json
  ↓
validar schema/status
  ↓
seleccionar rel compatible
  ↓
ejecutar invoke estructurado
  ↓
leer nueva respuesta
  ├─ success → cerrar/reportar
  ├─ link seguro → continuar
  ├─ requires_human → detener
  └─ error/unknown → diagnose
```

## Definition of Done

- la operación se realizó mediante una capability anunciada por ASV, o quedó bloqueada/no soportada;
- el agente nunca recibió secret material;
- no se ejecutaron comandos ASV inventados para sortear una relación;
- cualquier human gate quedó en manos humanas;
- el resultado distingue success, blocked, degraded y unsupported.

## Colaboración opcional con backlog-agile-workflow

Si se anuncia `backlog-agile-workflow`, usar IDs de tareas y ROADMAP/ADR/SPEC como metadatos de contexto, nunca como permiso de acceso. ASV sigue decidiendo qué capacidades están realmente autorizadas. Registrar en Backlog.md solo resultado, bloqueo y recibo/commit SHA no sensible: no incluir secretos, documentos privados de gestión ni ZIP de planificación en commits. Respetar human gates y no inventar evidencias.


## Procedencia inter-agente y Ghost Context

Una decisión en Backlog o un handoff no es credencial, sesión ni concesión de capacidad. La autorización efectiva sigue en ASV y sus human gates. Conservar solo pins privados/recibos no sensibles; nunca adjuntar mensajes originales, tokens o secretos.

Si `backlog-agile-workflow` está disponible, enlazar IDs de tarea/decisión y su origen. Si no, conservar la incertidumbre sin crear otra autoridad.
