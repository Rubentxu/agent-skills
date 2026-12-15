# Instalación de ux-research, Chromium y modelos locales

[Instalar la skill](#1-instalar-la-skill) · [Laboratorio aislado](#laboratorio-en-linux) · [Cliente manual](#3-cliente-y-chromium) · [Holo](#4-holo-31-para-decidir-una-acción-por-captura) · [Dexter](#5-dexter-1-08b-para-gestos-de-ratón) · [Diagnóstico](#6-comparar-y-resolver-problemas)

**Empieza por la opción más pequeña que resuelva la tarea.** Tu agente puede usar su navegador habitual. Para ejecutar los adaptadores de esta carpeta, prepara Playwright. Añade modelos solo si quieres medir cómo se desenvuelven ante la misma interfaz.

| Quiero… | Instalo | Primera comprobación |
|---|---|---|
| Pedir una evaluación al agente que ya controla el navegador | Solo la skill | El agente puede describir la pantalla inicial |
| Preparar y evaluar NextDraw en segundo plano | [Campaña local](lenses/campaign.md) con Python 3.10+, Podman rootless y systemd de usuario | `python3 scripts/campaign.py doctor` |
| Probar una web estática en segundo plano | [Laboratorio en Linux](#laboratorio-en-linux) con Podman, planificador en CPU y Dexter opcional | `bash lab/lab.sh smoke` |
| Explorar una web local o repetir un gesto conocido | Cliente Playwright, Chromium y Pillow | El ejemplo devuelve `MATCHED` |
| Delegar la siguiente acción visual | Lo anterior y Holo 3.1 servido por vLLM | `ADVERTISED` y luego prueba del círculo |
| Probar un clic o arrastre con realimentación | Cliente Playwright, interfaces y servidor de Dexter-1 | `NEGOTIATED` y luego prueba del círculo |

La instalación de la skill no ejecuta estos comandos. Las descargas de navegadores y pesos tienen coste de disco y red. Usa una aplicación de prueba fiable y datos ficticios. El cliente habla con servidores locales en `127.0.0.1`. Revisa la configuración y los registros de esos procesos antes de darles pantallas. No hay que abrir puertos a Internet.

## 1. Instalar la skill

Desde el proyecto, con Node.js y npm disponibles, elige el agente que utilices. Para Codex en el proyecto actual puedes ejecutar lo siguiente.

```bash
npx skills@1.11.0 add Rubentxu/agent-skills --skill ux-research --agent codex --copy -y
cd .agents/skills/ux-research
```

Si ya tienes una copia, entra en esa carpeta o en `skills/ux-research` del repositorio. Antes de actualizar una copia modificada guarda tu trabajo. Reinicia la sesión del agente si aún no la descubre. En un host con navegador interactivo ya puedes pedirle «Aprende a utilizar NextDraw, crea una animación y dime qué mejorarías de su experiencia de usuario».

Los apartados siguientes son opcionales. Ejecuta los comandos de cliente desde la carpeta que contiene `SKILL.md`. En la ruta manual usa un terminal independiente para cada servidor. El laboratorio gestiona sus propios procesos.

## Laboratorio en Linux

Esta ruta opcional incluye su propio Chromium. No necesitas seguir los apartados de instalación manual del cliente o de los servidores. Para un recorrido dirigido por el agente anfitrión sin contenedores, vuelve al [cliente](#3-cliente-y-chromium).

### Preparar y probar NextDraw

Con la skill actualizada basta pedir **«Prepara y prueba NextDraw en segundo plano»**. El agente usa la [campaña](lenses/campaign.md) y vuelve con resultados. Para comprobar primero qué hay instalado usa `python3 scripts/campaign.py doctor` desde la carpeta de la skill. El diagnóstico no instala nada. Comprueba sobre todo `rootless_cgroups`, `user_systemd`, `gpu` y el espacio disponible. Los valores ausentes se indican con `null`.

- Prefiere un ZIP local generado por NextDraw con `MANIFEST.json` o su carpeta extraída. El lanzador verifica rutas, tamaños y SHA-256 y sirve solo lo enumerado. Comprueba aparte la procedencia. Un manifiesto autocontenido no garantiza el origen.
- Desde un repositorio de confianza usa el HEAD confirmado. En `dist/` solo reutiliza un ZIP de esa revisión y limpio. Si hace falta compilar, comprueba los requisitos de esa revisión en `.tool-versions`, `rust-toolchain.toml`, `Cargo.lock` y las instrucciones de compilación. Necesitas Git, Node y npm, el destino Rust `wasm32-unknown-unknown`, `wasm-bindgen-cli` compatible con el paquete `wasm-bindgen` y el `wasm-opt` fijado por Binaryen. Evita mezclar versiones.
- Si faltan herramientas y se pidió preparar, usa el entorno local del proyecto, Devbox o el gestor ya disponible para obtener las versiones fijadas dentro de un entorno de usuario desechable. Para un CLI de Rust faltante sirve `cargo install --locked --root "$TOOLS" --version "$VERSION" wasm-bindgen-cli` en un directorio privado, con la versión leída de Cargo.lock. Añade su binario solo al PATH de la ejecución. Comprueba las versiones dentro de la sesión que lanza el trabajo. No cambies la configuración global de Rust ni la imagen de Bazzite.
- Con `--prepare`, la fase de compilación ejecuta scripts del proyecto en el anfitrión en un clon temporal independiente, con hasta cuatro trabajos de Cargo. Ejecuta `npm ci --ignore-scripts`, `npm run build` y el empaquetador de la revisión. Usa solo código de confianza. El aislamiento del navegador empieza después. Podman construye el cliente y prepara los modelos por separado. Sin `--prepare` usa solo una distribución e imágenes y pesos ya locales.
- Para un fallo consulta primero el registro de la fase concreta. Corrige dentro del entorno permitido y vuelve a lanzar en una carpeta nueva. Si hace falta un cambio de driver, CDI o sistema, describe el bloqueo y conserva lo que sí funciona. Para limpiar, deja que acabe la unidad o detenla por su nombre exacto. Los volúmenes de pesos y las imágenes se reutilizan. No borres recursos compartidos.

### Comprobar el anfitrión

Desde la carpeta `ux-research` usa Bash y Podman local sin privilegios con cgroups v2. En Bazzite ejecútalo como tu usuario en el anfitrión, fuera de Distrobox. Las órdenes en segundo plano requieren una sesión de systemd de usuario. Para preparar los modelos se necesita Internet y espacio para imágenes, dependencias y pesos. Confirma los permisos y el espacio disponible antes de cualquier descarga. La instalación de la skill no ejecuta estos comandos.

```bash
bash lab/lab.sh help
podman info --format '{{.Host.Security.Rootless}} {{.Host.CgroupsVersion}}'
systemctl --user show --property=Version
```

Busca `true v2`. Sin systemd puedes usar los modos síncronos. Si prefieres [Devbox](https://www.jetify.com/docs/devbox/cli-reference/devbox-run), entra en `lab/` y sustituye `bash lab/lab.sh` por `devbox run`. El [manifiesto](../lab/devbox.json) agrupa los mismos comandos y usa las herramientas del sistema. [Podman](https://docs.podman.io/en/latest/markdown/podman-pod-create.1.html) proporciona el aislamiento.

### Preparar solo lo necesario

| Necesidad | Orden | Comprobación |
|---|---|---|
| Navegador | `bash lab/lab.sh prepare` | Construye la imagen desde los scripts de esta instalación con Chromium y las interfaces 106. Incluye pruebas locales con predicciones simuladas. |
| Sin modelos | `bash lab/lab.sh smoke` | Se mueve el círculo mediante Playwright. Busca MATCHED. No requiere GPU ni PyTorch. |
| Decisiones autónomas | `bash lab/lab.sh planner` | Descarga Ollama y [Qwen3-VL 4B](https://ollama.com/library/qwen3-vl:4b) en un volumen propio. |
| Prueba en CPU | `bash lab/lab.sh vision demo` | Verifica que el modelo elige el gesto y que cambia el píxel de la demo. |
| Comprobar NVIDIA | `bash lab/lab.sh gpu` | Tras `prepare`, comprueba `nvidia-smi` en el anfitrión y mediante [CDI](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/cdi-support.html). Este diagnóstico usa la imagen cliente para consultar la tarjeta sin lanzar Chromium. |
| Gestos de Dexter | `bash lab/lab.sh prepare-dexter` | Construye [el servidor](../lab/Dexter.Containerfile) y descarga los pesos. La imagen necesita varios GB para PyTorch y las capas de construcción. |
| Aislar el gesto | `bash lab/lab.sh compare` | Busca MATCHED por separado para Playwright y Dexter en la demo. No requiere Ollama. |
| Recorrido completo | `bash lab/lab.sh dexter demo` | Qwen elige un paso y Dexter se encarga del ratón. Revisa la acción registrada y el resultado. |
| Liberar el terminal | `bash lab/lab.sh background-vision demo` o `bash lab/lab.sh background demo` | La primera usa CPU, la segunda espera margen en la GPU. Sigue la [guía de uso y evidencias](lenses/background.md). |

Puedes parar tras `smoke`. Para la ruta CPU añade solo `planner` y `vision demo`. Para cambiar de planificador define, por ejemplo, `export UX_MODEL=qwen3-vl:2b` antes de `planner` y mantén ese valor al lanzar. Elige un modelo local de Ollama que acepte [imágenes](https://docs.ollama.com/capabilities/vision) y [JSON restringido](https://docs.ollama.com/capabilities/structured-outputs). El cliente limita los comandos al navegador. No utiliza modelos en la nube.

### Qué queda instalado y cómo diagnosticar

- Se conservan las imágenes locales y los volúmenes `uxweb106-ollama` y `uxweb106-hf`. Repite `prepare` tras actualizar la skill. Repite `prepare-dexter` si cambia su servidor. Las imágenes base y las descargas de modelos pueden variar. El código de Dexter está fijado a la misma revisión para cliente y servidor.
- La ejecución usa un pod sin salida externa ni puertos publicados. Antes de probar comprueba el bucle local. No monta el directorio personal, el perfil del navegador ni los sockets de escritorio. Los procesos internos comparten red. Usa una web propia de confianza. [Playwright](https://playwright.dev/python/docs/api/class-browsertype) desactiva por defecto el sandbox interno de Chromium. Para contenido no fiable usa un entorno desechable más fuerte, como una VM.
- Topes iniciales de CPU y RAM por contenedor en el [lanzador](../lab/lab.sh). El planificador dispone de 4 CPU y 10 GiB, Dexter de 3 CPU y 12 GiB, el navegador de 2 CPU y 3 GiB y la web estática de 1 CPU y 512 MiB. Son límites, no mediciones. La GPU solo se asigna a Dexter durante la prueba y su VRAM no queda limitada por la cuota de RAM.
- Para una tarjeta de 16 GB empieza con una sesión y el planificador en CPU. Si falla CDI, comprueba el controlador y el dispositivo `nvidia.com/gpu=0`. Cambia `DEXTER_GPU` para otra tarjeta. Si falla la inferencia, contrasta `smoke`, `vision demo` y `compare` por separado. Sin GPU disponible, usa `vision` únicamente si esa alternativa satisface el encargo.
- El controlador permite ocho decisiones, diez bloques por gesto y detiene el recorrido tras tres acciones consecutivas sin cambio visual. El cliente tiene un tope de 15 minutos y los servicios auxiliares de 20. Si hay una interrupción, revisa `podman pod ps` y contrasta el identificador con `pod-id.txt`. Elimina solo recursos propios. Si faltan archivos en la instalación selectiva, comprueba que copiaste toda la carpeta de la skill.

## 2. Preparar Linux o Bazzite

En Ubuntu 24.04 puedes trabajar directamente. En Bazzite es práctico usar [Distrobox](https://docs.bazzite.gg/Installing_and_Managing_Software/Distrobox/) con Ubuntu para instalar las bibliotecas de Chromium dentro de la caja. Distrobox suele compartir tu directorio personal y la red. Usa la misma caja para cliente y servidores. Si vas a usar NVIDIA y ya tienes los controladores en el host, añade [`--nvidia`](https://distrobox.it/usage/distrobox-create/) al comando de creación.

```bash
distrobox create --name ux-lab --image docker.io/library/ubuntu:24.04
distrobox enter ux-lab
```

Dentro de Ubuntu instala los prerrequisitos que te falten. Para el navegador basta con Python 3.11 o posterior. [uv](https://docs.astral.sh/uv/getting-started/installation/) gestiona las versiones de Python y los entornos separados de los servidores.

```bash
sudo apt-get update
sudo apt-get install -y git python3 python3-venv libatomic1 pipx
pipx install uv
export PATH="$HOME/.local/bin:$PATH"
uv --version
```

En otra terminal vuelve a entrar en la caja y añade esa ruta al PATH si hace falta. Para los ejemplos con CUDA comprueba `nvidia-smi` **dentro del entorno del servidor**. Si no muestra la GPU, continúa con el cliente. Ninguna prueba del navegador necesita CUDA.

## 3. Cliente y Chromium

Desde la carpeta de la skill, deja el entorno virtual fuera del repositorio para reutilizarlo al actualizar. [Playwright](https://playwright.dev/python/docs/intro) instala un Chromium compatible con su versión. En Ubuntu, `--with-deps` puede solicitar permisos para instalar bibliotecas del sistema.

```bash
mkdir -p "$HOME/.local/share/ux-research"
python3 -m venv "$HOME/.local/share/ux-research/client"
source "$HOME/.local/share/ux-research/client/bin/activate"
python -m pip install -r requirements-browser.txt
python -m playwright install --with-deps chromium
python scripts/adapters.py probe
python scripts/adapters.py compare --demo --scenario examples/compare.json
```

Busca `browser.status = READY` y después `results[0].status = MATCHED`. El ejemplo pulsa un botón y comprueba el color en el destino de un círculo. Funciona sin servidor web ni pesos. Con las bibliotecas ya instaladas basta `python -m playwright install chromium`. Para probar un binario compatible ya disponible, añade `--chromium /ruta/al/ejecutable` a los comandos del adaptador. No se conecta a tu perfil personal.

En sesiones posteriores activa de nuevo el entorno del cliente. Si ya puedes explorar y verificar con el agente principal, puedes parar aquí.

## 4. Holo 3.1 para decidir una acción por captura

El cliente pide una respuesta JSON restringida por un esquema a un servidor multimodal compatible con [vLLM](https://docs.vllm.ai/en/stable/features/structured_outputs/). Envía la captura PNG, el objetivo y los nombres de las últimas acciones. El contrato de coordenadas 0–1000 lo fija este adaptador. No necesita el servicio en la nube de H Company.

En otro terminal Linux con GPU NVIDIA compatible, usa un entorno separado. Consulta los [requisitos de vLLM para GPU](https://docs.vllm.ai/en/stable/getting_started/installation/gpu/). Empieza con [Holo-3.1-4B](https://huggingface.co/Hcompany/Holo-3.1-4B). La primera ejecución descarga los pesos. Espera al arranque del servidor.

```bash
uv venv --python 3.12 "$HOME/.local/share/ux-research/holo"
source "$HOME/.local/share/ux-research/holo/bin/activate"
uv pip install vllm --torch-backend=auto
vllm serve Hcompany/Holo-3.1-4B --host 127.0.0.1 --port 8000 --max-model-len 8192
```

De vuelta en el terminal del cliente, comprueba el nombre servido antes de enviar el ejemplo.

```bash
python scripts/adapters.py probe --providers holo
python scripts/adapters.py compare --demo --scenario examples/compare.json --providers playwright holo
```

Para usar [Holo-3.1-0.8B](https://huggingface.co/Hcompany/Holo-3.1-0.8B), sustituye el identificador de los pesos en `vllm serve` y añade `--holo-model Hcompany/Holo-3.1-0.8B` a los dos comandos de cliente. Con otro puerto usa `--holo-port`. Un servidor que solo genera texto o que ignora el esquema puede anunciar el modelo y fallar al recibir la imagen. El cliente rechaza respuestas incompletas o acciones fuera de los límites.

## 5. Dexter-1 0.8B para gestos de ratón

El [servidor oficial](https://github.com/Steelman-Labs/dexter/tree/959f53a545d23359ad28ee374ba9b7fcd1718692/server) descarga [Dexter-1-0.8B](https://huggingface.co/SteelmanLabs/Dexter-1-0.8B) al iniciarse. La revisión usada por el adaptador requiere Python 3.13 en el servidor. El cliente reutiliza el paquete [interfaces](https://github.com/Steelman-Labs/dexter/tree/959f53a545d23359ad28ee374ba9b7fcd1718692/interfaces) y su protocolo 106. El ratón actúa en la página de Chromium. El cliente de escritorio y el MCP oficiales para macOS son independientes de esta ruta.

En un terminal de servidor, prepara una copia dedicada. El comando de cambio de revisión se aplica solo al clon nuevo.

```bash
cd "$HOME/.local/share/ux-research"
git clone https://github.com/Steelman-Labs/dexter.git dexter-106
cd dexter-106
git switch --detach 959f53a545d23359ad28ee374ba9b7fcd1718692
cd server
uv sync --locked --python 3.13
uv run --locked dexter-server serve --host 127.0.0.1 --port 8765 --device cuda:0
```

En Apple Silicon, el servidor admite `--device mlx` y puede tener más latencia. En Linux, este ejemplo supone una GPU NVIDIA compatible. El cliente implementado admite Linux y macOS. El servidor debe ser local, dedicado, sin autenticación y con un único cliente a la vez. No cambies la autenticación de un servicio compartido.

En el terminal del cliente, con el entorno de Playwright activo, instala solo las interfaces desde la misma revisión. No instales PyTorch en este entorno.

```bash
python -m pip install "$HOME/.local/share/ux-research/dexter-106/interfaces"
python -c 'from vla_protocol import PROTOCOL_VERSION; print(PROTOCOL_VERSION)'
python scripts/adapters.py probe --providers dexter
python scripts/adapters.py compare --demo --scenario examples/compare.json --providers playwright dexter
```

El diagnóstico debe mostrar `106` y `NEGOTIATED`. La comparación sí envía fotogramas JPEG y el objetivo al servidor mediante `ws://127.0.0.1:8765/ws`. Para otro puerto usa `--dexter-port`. Usa instrucciones breves de ratón. Para texto y teclado elige Playwright o Holo.

## 6. Comparar y resolver problemas

Si los dos servidores caben en la GPU, puedes comparar los tres recorridos. Si compiten por memoria, ejecuta las comparaciones de los apartados anteriores por separado con el mismo escenario y tamaño. Comprueba los campos `scenario_sha256` e `initial.sha256`. Detén únicamente los servidores propios con Ctrl+C cuando termines.

```bash
python scripts/adapters.py compare --demo --scenario examples/compare.json --providers playwright holo dexter
```

| Señal | Qué comprobar |
|---|---|
| `missing:playwright`, `missing:PIL` o `missing:vla_protocol` | Mira `python -m pip --version` en la terminal del cliente y activa el entorno correcto. Repite el paso del paquete ausente. |
| `browser.status = NOT_RUN` | Prueba `python -m playwright install chromium` en el cliente y comprueba las bibliotecas de Linux. Reinstala el navegador tras actualizar Playwright. |
| `ConnectionRefusedError` | Espera a que termine la descarga. Comprueba puerto, proceso y entorno de red. `on_path` solo describe el terminal actual. |
| `model not advertised` | El identificador de `--holo-model` debe coincidir con el anunciado en `/v1/models`. |
| `Holo HTTP 400` o `incomplete response` | Comprueba contexto, capacidad multimodal y soporte de JSON Schema en vLLM. |
| Error de protocolo, cierre de Dexter o vista rechazada | Usa la misma revisión en cliente y servidor, cierra otros clientes y conserva la vista 1280 × 800. |
| `UNMET` o `INCONCLUSIVE` | Revisa la captura inicial y final con `--out` en un directorio nuevo. Un fallo del modelo no demuestra un defecto de UX. |

## Validar la integración sin descargar pesos

Las pruebas normales usan la biblioteca estándar. Para comprobar el planificador y el protocolo sin Chromium, añade `UX_LAB_TESTS=1` con las dependencias del cliente e interfaces instaladas. La segunda ejecución añade Chromium y un servidor Holo simulado. La tercera requiere además las interfaces de Dexter y añade un servidor WebSocket simulado con el protocolo oficial. Ninguna de estas pruebas acredita la calidad de las predicciones. Para eso usa los comandos de comparación con los modelos cargados.

```bash
python -m unittest discover -s tests
UX_BROWSER_TESTS=1 python -m unittest discover -s tests
UX_LAB_TESTS=1 UX_BROWSER_TESTS=1 UX_DEXTER_TESTS=1 python -m unittest discover -s tests
```

Si usas un Chromium alternativo en las pruebas, exporta `UX_CHROMIUM` con su ruta. Sigue con [control interactivo, escenarios y lectura de resultados](lenses/adapters.md).
