# Contexto útil e impacto

| Pregunta | Evidencia a buscar | Límite |
| --- | --- | --- |
| ¿Dónde se implementa X? | Identidad, ubicación, símbolo y contrato | No inferir ownership por path |
| ¿Qué depende de X? | Relaciones pertinentes, consumidores, alcance y huecos | Referencias no son llamadas runtime |
| ¿Qué cambiaría al modificar X? | Delta y posibles afectados; base/candidato inequívocos | Hipótesis no son hechos |
| ¿Qué necesita el worker? | Pack acotado por pregunta, símbolos, digest y motivo | No copiar toda la conversación |
| ¿Cómo evoluciona la arquitectura? | Dos observaciones compatibles y claims enlazados | Diferencias de cobertura no son drift |

Elegir la operación anunciada que mejor cubra la pregunta; el goal pack publicado en 0.109.0 puede ayudar a seleccionar contexto. Reutilizar un pack o cápsula solo si coinciden revisión, scope, identidad y condiciones, incluyendo cambios sin commit. No confundir un digest declarado con una prueba de frescura.

Para leer una función por tramos sin repetir líneas, puedes usar la lente de comprensión de `software-implementation` si está disponible.

Entregar al consumidor una referencia recuperable y un resumen pequeño con pregunta, conclusión, estado, versión, revisión, cobertura y siguiente incógnita. Mantener el raw privado en el proveedor autorizado si ya existe. No crear un almacén adicional ni repetir una consulta para llenar un informe.

Para comunicar evolución visual, solicitar a cognicode-diagrams la proyección desde su ledger; no fabricar aristas desde alertas Guard ni documentación. Para conocimiento durable, software-knowledge reconcilia candidatos y fuentes. Para verificación, pasar el impacto como indicio al plan vigente: solo pruebas/garantías autorizadas acreditan aceptación. Si falta evidencia, mantener UNKNOWN/PARTIAL y no afirmar ausencia de afectados.

## Composición opcional con Begira

Ante evidencia de ejecución aportada por Begira, resuelve anclajes de código por revisión y operación; descubre `begira` solo si falta contexto material. No leas código antes del primer intento UX.
