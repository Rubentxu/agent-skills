# Autoría, lecciones y laboratorios

La CLI observada permite generar el scaffold y proponer una lección sin escribir. Confirma los comandos de tu versión antes de usarlos. Ejemplo en raíz de autoría explícita autorizada, nueva y separada del trabajo del alumno:

```bash
ikasforge author new course curso-demo --dir "$ROOT" --title "Curso demo"
ikasforge author validate curso-demo --dir "$ROOT" --json
```

Inspecciona los archivos generados y sus políticas. El índice del módulo referencia las lecciones; registra su SHA-256 actual y el de las lecciones preexistentes. Prepara un cuerpo Markdown separado y, si hacen falta, las acciones según el esquema observado.

```bash
ikasforge author propose curso-demo practica --dir "$ROOT" --expect-sha "$INDEX_SHA" --body-file practica.md --json
```

El SHA es el real del índice que vas a modificar, no un valor de ejemplo. La propuesta no aplica cambios. El propietario revisa el diff y, si lo aprueba, aplica con `author new lesson` y la misma base comprobada; consulta ayuda para los flags de revisión. En conflictos, relee y reconcilia, no fuerces. En una raíz de borradores propia puedes crear material con autorización expresa para ello; no uses la CLI para eludir la política del puente ACP. No reescribas índices manualmente.

## UX y formato

- Course define identidad, objetivos y módulos; Module agrupa lecciones; Lesson presenta pasos, cuerpo y acciones conforme al esquema vigente. Usa IDs estables, títulos claros y rutas relativas. Respeta `draft`.
- Presenta código visible en Markdown (por ejemplo `bash` o `go`) y permite que el alumno lo revise, copie o pegue en la terminal. Declara acciones tipadas únicamente si el Core y el frontend actual las admiten. Para enlaces `ikf-action`, verifica ID y tipo real. Usa apertura de editor para localizar un archivo y comprobación para evaluar; no ejecutes comandos como efecto de abrir la lección.
- Declara herramientas, imágenes y recursos mediante los contratos de runtime del curso; la plataforma prepara el entorno. En laboratorios externos, el operador proporciona perfil, infraestructura y credenciales por separado. No embebas tokens ni nombres de clúster privados.
- Los exámenes deben observar un resultado independiente y útil, dar pista al fallar, y diferenciar error de entorno de error del alumno. No hagas que el acto de copiar una respuesta sea la prueba de dominio.

Una preview de autor no acredita sandbox ni experiencia completa en VS Code. Para revisar una publicación, respeta la decisión del propietario; `author publish <curso> <leccion> --dir <raíz>` retira el borrador, no publica el catálogo en Internet.
