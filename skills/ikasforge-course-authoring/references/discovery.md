# Descubrimiento y navegación

Comienza sin efectos: identifica el directorio de trabajo, reglas aplicables, acceso a las fuentes y versión efectiva. Con CLI disponible:

```bash
ikasforge --version --json
ikasforge author help
ikasforge --help
```

Para empaquetar o consumir catálogos, consulta `ikasforge package help` y `ikasforge catalog help` cuando sea relevante; no presupongas que una versión antigua admite todos los campos. Usa `ikasforge doctor --json` cuando necesites diagnosticar un runtime; no vuelques credenciales ni datos de perfil.

Si MCP está disponible, utiliza el listado real de herramientas y sus esquemas; no confundas una herramienta de escritura con una de propuesta. En el Core observado existen `course_create`, `lesson_create`, `lesson_validate` y `preview_open` por stdio; los permisos, raíz y lista de herramientas se configuran al iniciar el servidor. No amplíes alcance por inferencia. Para configuración nueva, consulta `ikasforge mcp --help` y el mecanismo de tu cliente; pide autorización antes de iniciar o configurar. CLI y MCP son dos accesos al mismo producto, no dos fuentes de verdad.

Si puedes leer el código de la revisión compatible de IkasForge, consulta sus esquemas Course/Module/Lesson/Action y los ejemplos actuales; si no, utiliza los scaffolds y diagnósticos del binario. No presupongas acceso al repositorio de desarrollo ni dependas de él: el canal de instalación es público.

## Relaciones bajo demanda

| Observación | Siguiente referencia | Motivo |
|---|---|---|
| Nuevo curso o público distinto | [Diseño](pedagogy.md) | Definir progresión y evidencia |
| Crear/modificar una lección | [Autoría](authoring.md) | Conservar contratos y revisión |
| Duda de ejecución o calidad | [Validación](validation.md) | Obtener evidencia suficiente |
| Destino de distribución solicitado | [Distribución](distribution.md) | Paquete, catálogo y publicación |
| Nueva revisión o feedback | [Mantenimiento](maintenance.md) | Impacto y mejora acotada |

Si el Core no está disponible, la [instalación pública](https://rubentxu.github.io/pipelinek-academy/ikasforge/) permite obtenerlo sin compilar. Devuelve NOT_RUN para pruebas dependientes de él; no instales ni solicites acceso a repositorios privados automáticamente.
