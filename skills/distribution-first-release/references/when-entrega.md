# ¿Qué secuencia y precauciones exige la entrega?

Ejecuta los comandos desde la raíz de la skill salvo indicación distinta.

## Router: observar → descubrir → actuar → reobservar

1. [Descubrir TODOS los productos publicables](lenses/product-discovery.md) por módulo desde los manifiestos y el build real, consumidores, contratos de versión, SDK, plugins y exclusiones explícitas. Helper local conservador opcional: `python3 scripts/product_candidates.py --repo /ruta/al/proyecto` (no compila, no certifica). **Nunca inferir producto público solo por extensión `.jar`**.
2. [Enrutar producto → registro](lenses/registry-contracts.md): biblioteca/SDK JVM preferentemente Maven Central público; GitHub Packages/Nexus por contrato o mirror; binarios CLI en Releases; OCI en GHCR. Distinguir `-sources.jar` normativos del source ZIP GitHub. Inspeccionar autorización, cuotas, credenciales, formatos y permisos antes de seleccionar.
3. Descubrir situación con [navegación](navigation.md) y [lens-registry.json](lens-registry.json). Seleccionar lentes `ready`. Router puro: `python3 scripts/affordances.py examples/session-release.json`. `product_set` y `route_set` deben ser completos antes de DONE, pero son afirmaciones del agente que requieren evidencia externa.
4. Inspeccionar **cuatro inventarios distintos**: (a) Git versionado/historial; (b) paquetes locales reales; (c) assets de GitHub Releases; (d) publicaciones en registros externos POR coordenada/versión/digest. No confundir tag o checksum correcto con completitud.
5. Definir allowlist mínima **por canal** desde especificación normativa: artefactos, plataformas, coordenadas y metadatos obligatorios. No eliminar POM, module metadata, fuentes/javadoc Maven, SBOM, checksum, firma, licencia o NOTICE exigidos.
6. [Podar ZIP automático de GitHub](source-archive-policy.md): `.gitattributes export-ignore` por ruta contrastada y en tag para próximos source archives; `.gitignore` solo para ficheros no rastreados. `export-ignore` no reduce historial ni oculta código público. Nunca excluir runtime, licencias, wrappers o scripts requeridos; `git rm --cached` solo con aprobación y copia autoritativa.
7. [Delegar el release gate y la publicación a PipelineK](lenses/publishing-pipelinek.md) cuando esté disponible. Reutilizar `pipelinek-local-ci`, sin inventar DSL ni duplicar CI en GitHub Actions. Construir UNA VEZ por revisión, verificar ABI/OS/dependencias y probar desde bytes de candidato en consumidor limpio.
8. Verificar por producto lista exacta de assets de Releases y coordenadas publicadas en registros, hashes de binarios, firmas/atestaciones cuando correspondan, versionado, documentación de consumo y pruebas independientes. Publicación y certificación externa son estados distintos.
9. Publicar por canal autorizado. Nunca subir manualmente source ZIP de workspace, dumps, handoffs o duplicados; sí fuentes empaquetadas exigidas por la norma del registro. Descargar desde Releases/registries remotos y resolver dependencias/instalar/pull; faltantes, errors o stale → `BLOCKED/FAILED`. Registrar éxito parcial por canal sin declararlo DONE global.
10. Solo proponer limpieza de historial mediante plan excepcional: **nunca reescribir tags/releases publicados ni force-push por defecto**. Tras cada acción, descubrir nuevas affordances y continuar.

## Comportamiento seguro

- **No borrar, cambiar historial, cambiar visibilidad, publicar, instalar ni hacer push sin autorización.** Los helpers son exclusivamente lectura y no crean workflows, catálogos normativos o estados de sesión.
- GitHub genera automáticamente source archives mediante `git archive`: `.gitattributes export-ignore` en el tag puede podar su contenido; NO existe un ajuste en AGENTS para esconder los enlaces. Para esos archives, no se publica un segundo ZIP a mano. Ver [política](source-archive-policy.md).
- No excluir del paquete licencias, NOTICE, módulos de runtime, plugin descriptors, schemas, service providers, resources o scripts necesarios. `-sources.jar` puede ser obligatorio/convencional en bibliotecas: clasificar por producto.
- No usar Git LFS como solución automática a distribuciones por release: elegir Releases/registry/object storage; LFS solo para activos que DEBEN estar versionados.
- No inventar una firma/SLSA level ni confundir hash sin autenticidad con procedencia criptográfica. Un SHA256SUMS generado del propio ZIP solo prueba integridad respecto a ese manifiesto.
- No forzar `SOURCE_DATE_EPOCH` ni borrar timestamps indiscriminadamente; habilitar reproducibilidad cuando tooling/contrato lo soporten, medir outputs.
- Un archive vacío, paquete que no arranca, fuente-only, release incompleta o evidencia de otro SHA **no es DONE**.
- Si hay bloqueo, investigar causa y alternar con acciones independientes; `BLOCKED_EXTERNAL` no es éxito global.
