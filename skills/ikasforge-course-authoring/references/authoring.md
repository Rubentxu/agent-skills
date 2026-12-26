# Lente Curso: autoría, lecciones y laboratorios

**Intención que la activa:** crear o modificar lecciones de un curso conservando contratos, revisión y trabajo ajeno. **Hechos que la habilitan en ejecución:** los subcomandos de autoría enumerados en el binario efectivo según [descubrimiento](discovery.md), y el digesto real del índice a modificar. **Salida esperada:** material en borrador o una propuesta sin escribir, jamás un cambio aplicado en nombre del propietario. Los fences guiados de recorrido y ensayo pertenecen a la lente [Journey](journey.md); la declaración del entorno, a [Entorno y laboratorio](environment.md).

La CLI observada permite generar el scaffold y proponer una lección sin escribir. Confirma los comandos de tu versión antes de usarlos. Ejemplo en raíz de autoría explícita autorizada, nueva y separada del trabajo del alumno:

```bash
ikasforge author new course curso-demo --dir "$ROOT" --title "Curso demo"
ikasforge author validate curso-demo --dir "$ROOT" --json
```

Inspecciona los archivos generados y sus políticas. El índice del módulo referencia las lecciones; registra su SHA-256 actual y el de las lecciones preexistentes. Prepara un cuerpo Markdown separado y, si hacen falta, las acciones según el esquema observado.

```bash
ikasforge author propose curso-demo practica --dir "$ROOT" --expect-sha "$INDEX_SHA" --body-file practica.md --json
```

El SHA corresponde al índice que va a cambiar. Al añadir una lección al módulo, identifica el archivo de módulo que enumera las lecciones y calcula su SHA-256 sobre los bytes originales. No uses por defecto el de course.yaml ni reformatees el índice. Comprueba después el número de lecciones esperado además del veredicto del validador. La propuesta no aplica cambios. El propietario revisa el diff y, si lo aprueba, aplica con `author new lesson` y la misma base comprobada; consulta ayuda para los flags de revisión. En conflictos, relee y reconcilia, no fuerces. Sin `--expect-sha` la respuesta tipada es `expect_sha_required` y con un SHA obsoleto, `stale_revision` (contrato IKF-448): en ambos casos relee el índice vigente y repropone sobre su SHA real, sin editar el índice a mano. En una raíz de borradores propia puedes crear material con autorización expresa para ello; no uses la CLI para eludir la política del puente ACP. No reescribas índices manualmente.

## UX y formato (descubrir en la versión efectiva)

- Course define identidad, objetivos y módulos; Module agrupa lecciones; Lesson presenta pasos, cuerpo y acciones conforme al esquema vigente. Usa IDs estables, títulos claros y rutas relativas. Respeta `draft`.
- Presenta código visible en Markdown (por ejemplo `bash` o `go`) y permite que el alumno lo revise, copie o pegue en la terminal. Declara acciones tipadas únicamente si el Core y el frontend actual las admiten; los tipos ejecutables y los conocidos se leen de las capacidades anunciadas en esta sesión, no de una lista memorizada. Para enlaces `ikf-action`, verifica ID y tipo real. En la UI de VS Code observada (IKF-178/179), ninguna acción de shell ejecuta desde la lección: un bloque `bash`/`sh`/`shell` sin `file=` es un comando; una línea admite pegar sin Enter y varias líneas van al portapapeles. Un bloque como `kotlin file=src/ejemplo.kt` es contenido de archivo con destino lógico relativo; permite abrir y pegar en editor sin guardar. `text` es salida y `bash role=example` es ejemplo de lectura, ambos sin destino de ejecución. Los roles observados son `command|file|output|example|code`; verifica los atributos, nunca uses rutas absolutas ni `..`. Mantén las explicaciones en la prosa, no en comentarios de uso dentro del código que se pega. No ejecutes comandos al abrir la lección.
- Declara herramientas, imágenes y recursos mediante los contratos de runtime del curso; la plataforma prepara el entorno. En laboratorios externos, el operador proporciona perfil, infraestructura y credenciales por separado. No embebas tokens ni nombres de clúster privados.
- Para un objetivo práctico, declara `summary` observable, capacidades con estado explícito y examen rojo-verde. En VS Code observado, la tarjeta `examiner:check` consulta un intento ya registrado (Ver resultado), no lo ejecuta; el comprobador se lanza desde la terminal de práctica. Exit 0 = pass, 1 = fail pedagógico, 2 o ≥126 = error de entorno. Usa el mecanismo de ejecución y registro soportado por el Core instalado, no asumas que el antiguo Studio y VS Code se comportan igual. Los exámenes deben observar un resultado independiente y útil, dar pista al fallar y diferenciar error de entorno de error del alumno. No hagas que el acto de copiar una respuesta sea la prueba de dominio.

## Finalización y MCP

En el contrato observado (IKF-143/180), `completion.final` referencia el check agregado y `completion.required` los adicionales obligatorios; sus PASS completan la lección. Una lección de lectura usa `completion.mode: reading`, sin checks propios ni `final`/`required`: la confirmación explícita de lectura no acredita aprendizaje. Sin declaración, no inventes una finalización; valida las reglas de la versión. No marques como superada por abrir, copiar ni navegar.

En MCP, `lesson_validate` aporta revisiones de índices y manifiestos cuando están presentes; conserva la revisión observada. `lesson_create` puede escribir y algunas versiones admiten `publish`; no la invoques para aplicar una propuesta del agente ni uses publicación automática. `preview_open` requiere el Studio vivo y puerto permitido; la preview de VS Code es una ruta distinta. Descubre esquemas con el cliente real.

Una preview de autor no acredita sandbox ni experiencia completa en VS Code. Para revisar una publicación, respeta la decisión del propietario; `author publish <curso> <leccion> --dir <raíz>` retira el borrador, no publica el catálogo en Internet.
