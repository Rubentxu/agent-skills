# Operar una web local y comparar recorridos

Si el host ya puede explorar la interfaz, continúa por [recorrido](journey.md). Para instalar herramientas o descargar pesos, abre solo la [guía de instalación](../installation.md). No instales nada al descubrir este recurso.

Para que un modelo decida cada paso en segundo plano y combine teclado con gestos en **la misma pestaña**, sigue [laboratorio](background.md). Dos invocaciones de `live` tendrían páginas independientes. Si tu agente ya observa imágenes y solo necesita enviar gestos, sigue con `live`.

## Elegir una ruta

| Necesidad | Comando o medio |
|---|---|
| Reconocer capacidades | `python scripts/adapters.py probe` comprueba paquetes, ejecutables del PATH y una captura de Chromium en la demo. |
| Comprobar servidores autorizados | Añade `--providers playwright holo dexter` o un subconjunto. Holo consulta nombres en `/v1/models`. Dexter negocia protocolo y vista. No envía capturas en este paso. |
| Primer contacto con una web local | `live` con un proveedor. Decide cada acción a partir de la última captura. |
| Contrastar una hipótesis tras el intento | `compare` con un escenario explícito y un contexto limpio por proveedor. Es una prueba asistida. |
| Sitio remoto, escritorio, cuenta existente, exportación o sesión humana | Usa el host autorizado o [sesiones](sessions.md). Estos adaptadores no cubren ese caso. |

Usa un servidor de pruebas fiable, prescindible y con datos ficticios. El cliente se limita a `--demo` o `--url http://127.0.0.1:PUERTO/ruta`. Chromium usa un contexto nuevo sin perfil persistente, 1280 × 800, escala 1 y locale es-ES. Se restringen las peticiones a la web del mismo origen, se cierran pestañas nuevas y se bloquean service workers, WebSocket de la página y guardado automático de descargas. Esto puede alterar una PWA o una web con CDN. No es una barrera de aislamiento del servidor ni impide efectos de escribir en la propia aplicación. No lo uses sobre producción.

## Exploración paso a paso

Mantén abierto el proceso y lee una línea JSON de salida antes de enviar cada línea JSON por stdin. `--out` debe ser una carpeta nueva con padre existente. Las capturas son sensibles y se guardan sin anonimizar. Bórralas cuando ya no sean necesarias. Si no puedes mantener una sesión interactiva o ver las capturas, vuelve al host o declara el límite.

```bash
python scripts/adapters.py live --demo --out /tmp/ux-vista-01 --rounds 12
```

Al recibir `OPEN`, mira `frame-000.png`. Elige una acción y espera `OBSERVED` con la captura siguiente. Para Playwright usa píxeles desde la esquina superior izquierda. Estas son entradas independientes de ejemplo.

```jsonl
{"action":"click","x":168,"y":180}
{"action":"wait","ms":300}
{"action":"stop"}
```

También admite `move`, `right` y `double` con x e y, `drag` con x, y, to_x y to_y, `scroll` con x, y y dy en píxeles, `key` con key y `type` con text. Las teclas admitidas se enumeran en [el controlador](../../scripts/ux_browser.py). El texto se inserta en el foco actual. El proceso termina con stop, fin de entrada o límite de rondas. Al cerrar se pierde el estado temporal. Conserva el trabajo mediante el host si debes entregar un archivo.

Para que un modelo actúe, arranca otra sesión con `--providers holo` o `--providers dexter`, autoriza previamente las imágenes y usa una carpeta distinta. Envía un objetivo por línea. Ejemplo para la demo.

```jsonl
{"goal":"Click the button labelled Mover círculo once."}
```

Holo devuelve una acción por turno. Si el objetivo requiere más, revisa la captura y vuelve a enviarlo. Dexter hace un gesto breve con fotogramas sucesivos, sin teclado. El cliente espera cada predicción y reproduce los movimientos en orden. El ritmo depende de las capturas y la inferencia. No presupongas la latencia del cliente nativo. Una señal de finalización sigue requiriendo [contraste](verify.md).

## Comparación repetible

```bash
python scripts/adapters.py compare --demo --scenario examples/compare.json --providers playwright holo dexter --out /tmp/ux-comparacion-01
```

Copia el [escenario de ejemplo](../../examples/compare.json) fuera de la skill y adapta los pasos a tu web después de la exploración. Sustituye `--demo` por la URL local con `--url`. Cada paso contiene un objetivo `goal`, acciones conocidas `reference` para Playwright y una condición `expect` que comprueba el cliente. Los modelos solo reciben el objetivo y la información visual y de interacción pertinente. Mantén la misma aplicación, documento inicial, idioma y configuración entre ejecuciones. Un contexto nuevo no reinicia la base de datos de la aplicación.

- Con `{"text":"En destino"}` se busca el texto exacto en un elemento visible que intersecta la ventana. Puede estar tapado. No demuestra el movimiento.
- Con `{"pixel":[648,380],"rgb":[0,121,99]}` se lee el color exacto en la captura. Elige un punto interior estable. Un píxel no demuestra una trayectoria. Para una animación contrasta varias posiciones, el reloj y la cámara según [tiempo y lienzo](canvas.md).
- `--settle-ms` espera de 0 a 3000 ms tras una acción, por defecto 250. `--rounds` admite 1–40, por defecto 8. En compare limita decisiones de Holo o bloques de predicción de Dexter por objetivo. Playwright sigue la lista de referencia. En live limita también las órdenes de entrada.
- Para comparar varias variantes anunciadas por **el mismo servidor** repite `--holo-model` con un identificador distinto por modelo. No se sustituye un proveedor ausente por otro.

El informe JSON indica procedencia, versión del navegador, tamaño, huella del escenario, comprobaciones y tiempo por proveedor. `elapsed_ms` mide desde la primera captura hasta el último control e incluye la espera y la inferencia, también el calentamiento de Dexter. No equivale al tiempo humano. Si se usa `--out`, las capturas quedan en subcarpetas numeradas por proveedor. Sin esa opción, compare conserva solo las huellas en la salida.

| Estado | Interpretación |
|---|---|
| MATCHED | Se observaron todas las condiciones nuevas. |
| UNMET | Se actuó y faltó alguna condición. |
| INCONCLUSIVE | La siguiente condición ya se cumplía al empezar el paso. |
| NOT_RUN | No se pudo iniciar el recorrido de ese proveedor. |
| ERROR | Hubo un error de entrada o ejecución. No atribuirlo a la UX. |

La comparación sale con código 0 solo si todos los recorridos coinciden, 1 si falta alguno o no coincide y 2 ante un error de configuración o ejecución global. La sesión live no emite un veredicto de éxito. Mantén las comparaciones de agentes separadas de [evidencia humana](sessions.md) y vuelve al [informe](report.md).
