# ¿Cómo preparar y lanzar la sesión?

El supervisor exterior configura, lanza, reconcilia y mide; cada sesión decide cómo resolver una tarea dentro del encargo autorizado. Un proceso nuevo inicia una conversación nueva. Backlog.md conserva tareas y decisiones; el handoff conserva continuidad y referencias. El runtime no sustituye al verificador técnico ni certifica una entrega por cambiar el tablero.

## Entrada y recorrido mínimo

1. Resolver workspace, Home Repo, tablero, perfil, runtime y límite de ejecución mediante la configuración observada. Si hay varias autoridades posibles, resolver esa ambigüedad antes de lanzar. El supervisor exterior controla la continuidad: comprobar Goals nativos y hooks efectivos de continuación; no activar un Goal que compita. Si hay conflicto o incertidumbre material, conservar checkpoint y resolver por capacidad real del host o intervención del usuario; nunca deshabilitar controles de seguridad. El estado operativo permanece fuera del checkout. [Preparación e instalación](runtime-setup.md).
2. Reconciliar intentos y operaciones existentes. Adoptar un informe válido o medir una sesión ya terminada; no repetir trabajo para obtener otro informe. Una sesión incompleta conserva candidato, evidencia, recursos y condición de reanudación. [Recuperación](04-failure-modes.md).
3. Preparar el [contrato de sesión](02-session-contract.md) y renderizar [el prompt](../assets/agent-prompt.md). Transmitir tarea, autoridad, anclajes, límites y resultado esperado. Descubrir las skills instaladas; cargar solo las necesarias para la decisión actual. El implementador elige herramientas, estrategia y pruebas pertinentes.
4. Lanzar una sesión por tarea con deadlines absolutos y watchdog del host. Supervisar hechos materiales; no dedicar agentes a esperar ni importar transcripts al contexto. Medir finalización, continuidad y aceptación por separado.
5. Registrar resultado y siguiente acción. Liberar únicamente recursos propios cuya terminación y falta de necesidad se hayan confirmado. Preservar el trabajo parcial; detenerse al cumplir el objetivo, agotar presupuesto, encontrar un bloqueo real o recibir una petición de parada.

Reanuda desde la primera obligación pendiente tras comprobar cambios en el encargo, candidato y destino. Conserva pruebas compatibles. Un Goal que desaparece, un límite alcanzado o un turno que acaba no acreditan aceptación. Si se repite el mismo fallo sin información nueva, cambia la hipótesis o la comprobación antes de gastar otro intento.
