# Pruebas web en segundo plano

Para preparar, validar y evaluar NextDraw de principio a fin entra en [campaña local](campaign.md).

Usa esta ruta cuando se pida una sesión autónoma o sin ocupar el escritorio. Selecciona solo el apartado necesario. Si ya hay un agente que controla la web y el usuario solo pide explorar, continúa con [primer uso](journey.md). Para manejar manualmente una página local o comparar con Holo, usa [adaptadores](adapters.md).

## Elegir el alcance

- Usa una distribución estática de confianza, con `index.html`, recursos locales y datos de prueba. Para instalar, abre [laboratorio en Linux](../installation.md#laboratorio-en-linux). Inspecciona antes de descargar o arrancar nada.
- Mantén el escritorio y el perfil personal fuera de la prueba. El lanzador crea un pod sin salida externa. Los procesos comparten el bucle local del pod. Chromium se ejecuta sin ventana en un perfil temporal. El ratón y el teclado actúan en la misma página. No conectes el cliente a una sesión personal.
- Elige otro entorno autorizado si necesitas el backend del anfitrión, una cuenta, una URL remota, CDN, WebSockets, service workers, instalación PWA, exportar un archivo o probar cabeceras reales de producción. El servidor estático simplifica la entrega. Señala la cobertura perdida. Ante un bloqueo, conserva el estado NOT_RUN y la causa. No sustituyas la aplicación por la demo.
- Elige `vision` si quieres preservar la GPU. El planificador visual de Ollama decide el siguiente paso y Playwright actúa. En `dexter` el mismo planificador dicta un gesto breve en inglés conservando el rótulo original. Dexter recibe fotogramas de la página y maneja el puntero. Playwright conserva el foco, las teclas, la espera y la verificación. Si falla un proveedor no se cambia a otro.

## Dar una tarea

Guarda un JSON nuevo fuera de la skill. Usa `task` para el objetivo visible, sin instrucciones ocultas, datos personales ni receta de clics. El texto admite hasta 500 caracteres imprimibles. Elige `expect` antes de empezar. El modelo recibe la captura, la tarea y hasta cuatro acciones recientes. El controlador se reserva la comprobación.

```json
{
  "task": "Muestra únicamente los trabajos fallidos en esta lista de prueba.",
  "expect": {"text": "Solo fallidos"}
}
```

- Para explorar sin criterio automático usa `"expect": null`. Revisa después las imágenes. Para una tarea guiada añade `"assisted": true`. El valor predeterminado para un sitio es falso. Etiqueta las ayudas previas reales al interpretar el resultado.
- Texto exacto visible o color de un píxel interior estable son señales limitadas. Consulta [condiciones](adapters.md#comparación-repetible). No confirman por sí solas una relación entre figuras o una animación.
- Si se pide otro agente, configura un modelo visual local compatible mediante `UX_MODEL` durante [preparación y ejecución](../installation.md#laboratorio-en-linux). Para un planificador propio conserva la interfaz de [planificación](../../scripts/ux_ollama.py) e inyecta la decisión en [el controlador](../../scripts/ux_lab.py). Evita exponer al modelo terminal, rutas, selectores o resultados esperados.

## Lanzar sobre tu web

Desde la carpeta `ux-research`, ajusta las dos rutas absolutas. El lanzador copia el sitio y la tarea a contenedores separados. Selecciona una sola orden.

```bash
DIST="$HOME/proyectos/mi-app/dist"
JOB="$HOME/pruebas/filtro.json"
bash lab/lab.sh background-vision site "$DIST" "$JOB"
```

| Necesidad | Orden desde la raíz de la skill |
|---|---|
| Segundo plano, Dexter y espera de GPU | `bash lab/lab.sh background site "$DIST" "$JOB"` |
| Primer plano sin ventana, CPU o GPU inmediata | `bash lab/lab.sh vision site "$DIST" "$JOB"` o `bash lab/lab.sh dexter site "$DIST" "$JOB"` |
| Diagnóstico con un escenario asistido, solo Playwright | `bash lab/lab.sh smoke site "$DIST" "$SCENARIO"` |
| Contrastar el mismo escenario con Dexter tras el intento | `bash lab/lab.sh compare site "$DIST" "$SCENARIO"` |

Un escenario usa `steps`, `reference` y `expect` según [comparación](adapters.md#comparación-repetible). No pases el JSON de exploración como escenario. Para repetir después de una modificación usa el mismo escenario y datos iniciales en cada versión. Compara los identificadores del escenario, del navegador y las capturas del paso divergente. Conserva la revisión de cada build junto al informe. La referencia de Playwright permite aislar errores del agente. Una diferencia de imágenes por sí sola no acredita una regresión.

Con Devbox, desde `lab/` sustituye `bash lab/lab.sh` por `devbox run`. Por ejemplo, `devbox run background site "$DIST" "$JOB"`. En cualquier modo usa rutas absolutas y mantén la distribución y el JSON sin cambios hasta el fin del trabajo. Las órdenes `smoke` y `compare` sin argumentos usan la demo. Los demás modos requieren `demo` o `site` explícito.

### Ejemplo de lienzo

Para NextDraw usa el contenido de su ZIP de distribución, con `index.html`, módulos y `pkg/nextdraw_wasm_bg.wasm` en la raíz correcta. En un checkout ya preparado, `npm run build` y `node scripts/distribute.mjs build` generan el ZIP en `dist/`. Descomprímelo en una carpeta nueva. Desde la skill, con `DIST` apuntando a esa carpeta, prueba una tarea sobre conexiones solo si ese es el objetivo solicitado.

```bash
bash lab/lab.sh background site "$DIST" "$PWD/examples/lab-nextdraw.json"
```

Después del intento revisa posición y anclaje en fotogramas sucesivos según [lienzo](canvas.md). La tarea queda sin veredicto automático. El cursor se centra al comenzar cada gesto. Confirma los fallos de hover o arrastre con otro método antes de atribuirlos al editor.

## Observar y detener

El prefijo `background` inicia una unidad transitoria de usuario. Para observarla usa `journalctl --user -u ux-research-lab.service -f`. Para detener tu ejecución usa `systemctl --user stop ux-research-lab.service`. El lanzamiento solo confirma la solicitud al gestor. Comprueba el resultado final. Una sesión por vez, sin cola persistente. El pod de nombre fijo evita superposiciones. Libera únicamente recursos de la sesión propia.

El modo GPU en segundo plano espera tres lecturas consecutivas a intervalos de cinco segundos, con al menos 8192 MiB libres y uso hasta el 25 %. Tras unos diez minutos sin margen omite la ejecución con código 75. Ajusta con `MIN_FREE_MIB=10240 MAX_GPU_PERCENT=10 DEXTER_GPU=0 bash lab/lab.sh background demo`. Esto solo controla el arranque. CPU, GPU y disco siguen compartidos con el resto del equipo.

## Leer la evidencia

Busca la ruta que imprime el lanzador en el diario o en el terminal, dentro de `${XDG_STATE_HOME:-$HOME/.local/state}/ux-research/runs`. Cada sesión crea una carpeta privada. Conserva solo las evidencias necesarias. Las capturas, los objetivos de gesto y los registros pueden contener texto de la interfaz. No publiques los ficheros sin revisar su contenido.

1. Comprueba `exit-code.txt` y `client.log`. En `smoke` y `compare`, el log contiene los [estados de la comparación](adapters.md). Para recorridos autónomos lee `run/report.json` y las imágenes `run/frame-*.png`. Un informe RUNNING o ausente tras el cierre es incompleto. Investiga el entorno antes de repetir.
2. Distingue MATCHED (apareció la señal prevista), UNMET (faltó), INCONCLUSIVE (ya estaba), UNVERIFIED (sin criterio) y ERROR (ejecución). El código 0 indica coincidencia, 1 requiere revisión, 2 indica error de cliente. Los fallos del sistema pueden tener otros códigos. Una orden de parada o una señal de Dexter no dan éxito.
3. Tras al menos una acción, `python3 scripts/journey.py "$RUN/run/trace.json"` resume la traza reducida. Define `RUN` con la ruta de esa sesión. Los estados son huellas parciales de imágenes y las coordenadas identifican posiciones, no controles. Los gestos opacos se clasifican como `other`. Revisa las imágenes ante cambios reversibles o clics repetidos. Los recuentos de errores empiezan tras la carga inicial y pueden incluir bloqueos del entorno.
4. Informa del primer desvío, recuperación y resultado. Distingue tiempos de inferencia de tiempos humanos. No conviertas una sesión del agente en observación de personas. Sigue por [contraste](verify.md) o [informe](report.md).
