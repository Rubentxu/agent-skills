# Descubrimiento: hechos antes que palabras

Esta lente es la puerta de entrada. Observa sin efectos y deja por escrito los hechos sobre los que el resto de lentes deciden su modo: ejecución, diseño o NOT_RUN. Ninguna otra lente debe cargar antes de tener estos hechos o declarar su ausencia.

## Autoridad de descubrimiento, en orden

1. Si el binario efectivo anuncia el subcomando, `ikasforge discover --json` es la autoridad: proyección versionada y de solo lectura de capacidades y operaciones reales, derivada de los registros del propio proceso. Consultarla no instala ni arranca proveedores.
2. La herramienta MCP `discover`, cuando el servidor MCP efectivo la ofrece, y `GET /api/status` del Studio cuando hay un servidor vivo, proyectan la misma autoridad. Un transporte no enumerado en ese proceso se declara not-run explícito, nunca como ausencia del producto.
3. Si el binario no anuncia `discover` — ocurre en builds anteriores a su incorporación —, la autoridad pasa a ser `ikasforge --version --json` más las ayudas observadas (`--help`, `author help` y la ayuda de cada subcomando que se vaya a usar). En ese caso `discover` queda NOT_RUN y ninguna capacidad se da por anunciada sin haberla visto en una ayuda o en una ejecución real.

Comprueba la ruta explícita facilitada si existe. Sin CLI accesible, conserva el trabajo posible en Studio o con el material proporcionado. Si se necesita el Core ofrece la [descarga oficial](https://rubentxu.github.io/pipelinek-academy/ikasforge/) sin instalar. Verifica qué incluye la distribución. Una compilación de Core puede carecer de Director.

```bash
ikasforge --version --json
ikasforge discover --json
ikasforge author help
ikasforge doctor --json
```

Confirma antes de usar cada subcomando: la salida de `discover` y las ayudas son la lista blanca. Un comando presente en otra versión o en la documentación de desarrollo no está habilitado en este binario hasta observarlo aquí.

Atribución del binario efectivo: un build desde el árbol puede declarar `commit: "unknown"` en `--version --json` (hallazgo H-447-06, reproducido en IKF-457) y dos binarios con aspecto parecido pueden obedecer contratos distintos —en IKF-457, el `ikasforge` del `PATH` (0.8.0-dev) rechazaba la forma anunciada de `validate` que el binario compilado del fuente actual sí acepta—. Atribuye cada evidencia al binario real con la revisión externa (`git rev-parse HEAD` del árbol compilado, si aplica) y el `sha256sum` del ejecutable usado, no solo con la cadena de versión autorreportada.

## Cómo leer una capacidad

Cada capacidad declara su estado efectivo por capas, y las capas no se sustituyen entre sí:

- `estado`: `available`, `missing`, `unsupported` o `not-run`.
- `declared`: existe en un registro del producto.
- `installed`: está presente en este host.
- `available`: es resoluble sin ejecutar el proveedor.
- `verified`: una sonda ejecutada en esta invocación lo confirmó.

Solo `verified` permite afirmar que algo funciona. Un `available` sin `verified` permite diseñar contra esa capacidad y ejecutar el consumidor que la necesite, pero el resultado se reporta como observado en esa ejecución, no como certificado por el descubrimiento. Un `not-run` significa «esto no se ha comprobado aquí», jamás «esto funciona» ni «esto no existe».

Taxonomía que no se colapsa (IKF-465): **capacidad ≠ ejecución ≠ evidencia ≠ aceptación ≠ aprobación**. Que una capacidad esté anunciada (`declared`/`available`) no prueba que se ejecutó; que se ejecutó no prueba que la evidencia sea completa (muestra, parcial, `NOT_RUN` y PASS estructural son estados distintos); una evidencia completa y en verde no es aceptación del cambio por el propietario; y una aprobación de muestra no es aprobación final ni autorización de publicación. Cada afirmación se reporta en su capa: nombre la capa y no la subas a la siguiente sin el acto que la acredita —ejecución real, contraste completo, aceptación o firma final explícita—.

Las operaciones se leen por transporte registrado: una operación CLI, MCP o HTTP solo existe para esta skill si aparece enumerada en el transporte efectivo. Los valores concretos — tipos de acción ejecutables, tipos conocidos, versiones fijadas de navegador — se toman de la salida de esta sesión, no de memoria de otra versión.

## Relaciones: del hecho a la lente

La intención de la petición propone una ruta; los hechos deciden el modo. Ejemplos de relaciones, no de palabras clave:

| Hecho observado | Lente habilitada y modo |
|---|---|
| Operaciones `author` enumeradas y validador sin errores | [Curso: autoría](authoring.md) en ejecución; antes, [diseño](pedagogy.md) |
| Carpeta cuyo raíz contiene `showcase.md` y superficie que lo carga en la versión efectiva | [Showcase](showcase.md) en ejecución; sin superficie, solo autoría del documento y NOT_RUN de apertura |
| Capacidad de renderizador `available` y fences que la validación acepta | [Visual](visual.md) en ejecución; sin renderizador, fuente visible y NOT_RUN de renderizado |
| Servicio de laboratorio declarado en el curso y cadena de vista previa sin errores | [Journey](journey.md) en vivo; sin navegador o sin servicio, guion en rehearsal y NOT_RUN en vivo |
| Paquete de evidencia local cuyos hashes concuerdan y exportación enumerada | [Replay](replay.md) en ejecución; sin paquete o sin exportación, diseño y NOT_RUN |
| Runtime de contenedores sin errores en `doctor` | [Entorno y laboratorio](environment.md) para práctica; el plan sin efectos vale también sin runtime |
| Validador del binario efectivo sobre el artefacto real | [Ensayo](validation.md) estructural; la práctica exige además sandbox autorizado |
| Comandos de paquete, catálogo o bundle enumerados | [Distribución](distribution.md); la publicación sigue exigiendo aprobación explícita |
| Revisión nueva o feedback enumerable contra lecciones concretas | [Evolución](maintenance.md) |
| Operación de Director disponible y autorizada en la superficie efectiva | [Director](director.md) por operación. Sin exportación conserva inspección, plan o vista previa comprobables y marca solo la exportación solicitada como NOT_RUN |
| `obs/studio` no disponible o `director obs status` sin servidor | [Director](director.md) sin captura nueva: reutiliza solo tomas con huella verificada por `inspect` y deja el gesto pendiente con su remedio; OBS ausente nunca bloquea lo demás |
| ffmpeg/ffprobe declarados ausentes o incompatibles por `director doctor` | [Director](director.md) degradado: `inspect`/`plan` accesibles, exportación NOT_RUN con el remedio; sin herramienta no hay MP4 que afirmar |

Si un hecho falta, la lente correspondiente no desaparece: cambia de modo. Diseña, prepara el borrador o la propuesta y devuelve NOT_RUN con el remedio concreto — qué instalar, qué autorizar o qué arrancar — sin ejecutarlo por cuenta propia. La ausencia de Core, de Nix, de Playwright o de clúster nunca se rellena inventando flags, servicios, puertos ni API de terceros.

Para [Director](director.md) tres ejemplos de hechos que cambian la decisión por escena varían según la operación y se leen de esta misma sesión, nunca de memoria: la huella que `director create` guardó y su reverificación con `director inspect` —solo `ok` autoriza reutilizar la toma—, el estado de OBS (`obs/studio` y `director obs status`), y el diagnóstico de ffmpeg/ffprobe de `director doctor`. Una toma con huella discordante no se «repara» reetiquetándola: se declara no válida y el gesto queda pendiente con su remedio.

## Elección de ruta: MCP directo, CLI/SDK y Code Mode por coste y autoridad

Las cuatro rutas comparten el catálogo como autoridad, pero no cuestan igual, no sirven el mismo conjunto en cada transporte y no reintentan igual. Elige por hechos de tu sesión —servidor vivo, bindings enumerados, necesidad de aislamiento o de reintento sin duplicar— y mide en tu entorno; las cifras siguientes son las medianas del lote dependiente *inspect→propose* del benchmark IKF-447 (3 reps, misma revisión `0237c8e1`, fixture de 100 fotogramas), una referencia de orden, no una certificación:

| Ruta | Cuándo elegirla | Coste medido (IKF-447) | Autoridad y reintento |
|---|---|---|---|
| MCP directo | Servidor MCP vivo y llamadas repetidas o en caliente | Lote 0,0024 s; consulta simple caliente ~0,001 s | Mismo catálogo; `director.propose` **no** deduplica: repetir un `save` crea otra `prp-*` |
| SDK generado | Código cliente tipado ya existente sobre un transporte inyectado | Lote 0,0033 s sobre MCP | Sin transporte propio: exige un `invokeFn` real y hereda MCP, incluida la no deduplicación. Método presente en el SDK ≠ operación servida en todo transporte (IKF-448, H1) |
| CLI | Sin servidor que la opere, binding solo CLI, o canal humano/propietario | Lote 0,0358 s (arranque de proceso por operación) | Vista completa sin servidor; `director.propose` **no** deduplica al repetir |
| Code Mode | Aislamiento de sesión, lote con lógica condicional dentro, o reintento seguro que no duplique | Lote 0,4350 s (1 ronda del harness, 2 llamadas internas) | Alcance del token de la sesión, con revocación y presupuesto tipados; el broker **sí** deduplica un `save` repetido por contenido (misma `prp-*`, `deduplicated=true`). Se paga ~180× frente a MCP en caliente a cambio de aislamiento y reintento seguro, no de velocidad |

Regla práctica por necesidad, no por defecto: **consulta simple** en caliente con servidor vivo → MCP directo (~0,001 s; pagar 0,44 s por una lectura no se justifica); **lote dependiente** con pasos encadenados y lógica condicional (p. ej. el ×3 *inspect→…→propose*) → receta o Code Mode, porque una sola ronda compone, aísla y reintenta sin duplicar aunque sea la ruta más lenta; **identidad de intención** cuando el reintento debe ser la misma operación → clave estable de intent (abajo); **aislamiento** de sesión, alcance de token, revocación o presupuesto → Code Mode aunque cueste. Code Mode no compensa para lecturas simples repetidas en caliente: ahí pierde siempre frente a MCP directo.

Reglas que no dependen de la cifra: (1) ninguna ruta de agente aplica ni aprueba —proponer nunca es aplicar, y las operaciones de propietario llegan `reserved_to_person` también por Code Mode—; (2) sin clave de intención, guarda la primera `proposalId` antes de reintentar un `save` por CLI/MCP/SDK, porque repetir crea otra propuesta (asimetría declarada en el catálogo y la guía de recetas desde IKF-450). Desde IKF-462 la identidad es opt-in y común: `intent_key` estable con el mismo contenido devuelve la misma propuesta con `deduplicated=true` en dominio, MCP, CLI y broker, y la misma clave con otro contenido es `intent_conflict` sin guardar nada; sin clave, el comportamiento anterior no cambia. La deduplicación por contenido del broker (IKF-450) y esta clave opt-in (IKF-462) conviven: declara cuál estás usando y no afirmes unicidad sin ninguna de las dos; (3) anunciada o presente en el SDK no significa servida en tu transporte: verifica el binding enumerado en esa vía, y si responde no servida usa la vía que la sirve o declara NOT_RUN (ver la recuperación tipada en [Ensayo](validation.md)). Cierre ya integrado: `director.series_pilot_inspect` se sirve en el broker desde IKF-460 (sin binding MCP, por decisión intacta) —no lo enseñes como hueco vigente, verifícalo en tu sesión—; (4) en descubrimiento por el broker no asumas payload idéntico entre vías sin observarlo: en IKF-447 la vía *invoke* ignoraba el filtro `q` y devolvía la proyección del alcance del token (H-447-07), y desde IKF-450 *invoke* honra la `q` declarada en el catálogo —comprueba en tu sesión qué conjunto devuelve antes de comparar—; (5) para recuperarte de CAS, revocación, presupuesto o revisión cancelada/plazo/corrupta usa la [referencia compacta de Ensayo](validation.md), no reintentos a ciegas.

## MCP, sin confusión de autoridades

Si MCP está disponible, utiliza el listado real de herramientas y sus esquemas de esta sesión; la lista cambia entre versiones, así que no la des por fija. `discover` por MCP, cuando existe, es la misma autoridad que la CLI. Una herramienta de propuesta no es una de escritura: la propuesta del agente nunca aplica cambios, y las herramientas que sí escriben no se invocan para aplicar propuestas ni para retirar borradores. Los permisos, la raíz y la lista de herramientas se configuran al iniciar el servidor; no amplíes el alcance por inferencia y pide autorización antes de iniciar o configurar un servidor nuevo para el propietario.

CLI, MCP, API, SDK y Code Mode son accesos al mismo producto, no tres fuentes de verdad: comparten catálogo, pero su conjunto servido, su coste y su deduplicación difieren por transporte (sección anterior). Si discrepan, manda la salida observada en esta sesión y se declara la discrepancia.

## Qué no hacer desde esta lente

- No presupongas acceso al repositorio de desarrollo: el canal de instalación es público y la skill debe funcionar sin él.
- No vuelques credenciales, rutas personales ni datos de perfil al informe; el descubrimiento sano ya los omite o los sanitiza.
- No conviertas una capacidad `declared` en una promesa al alumno. Lo declarado pero ausente es un remedio o un NOT_RUN, nunca una funcionalidad.
