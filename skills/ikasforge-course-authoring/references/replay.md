# Lente Replay: evidencia grabada y exposición desconectada

**Intención que la activa:** mostrar una ejecución ya realizada —o entregar el curso o la exposición— sin laboratorio, sin servidor y sin conexión al Core en destino, con integridad comprobable.

**Hechos que la habilitan en ejecución:** un paquete de evidencia local cuyos artefactos concuerdan con su manifiesto por SHA-256, y la operación de exportación enumerada en el binario efectivo. La sola palabra «replay» en la petición no habilita nada: sin paquete concordante no hay reproducción que prometer.

**Salida esperada:** un artefacto autónomo — carpeta o ZIP — que se abre sin conexión, o la degradación exacta de lo que no pudo viajar, declarada en su manifiesto.

## Evidencia y reproducción

- La evidencia de un ensayo es un paquete con manifiesto propio y artefactos por hash. La lección lo referencia; no lo narra de memoria. Si un artefacto falta o su hash no concuerda, la evidencia no está aprobada y ningún perfil de distribución puede prometerla.
- La reproducción se presenta siempre como grabada: el alumno ve lo que ocurrió en una ejecución concreta, no interactúa con el sistema vivo. Sustituir en silencio una escena en vivo por su grabación está prohibido; el cambio exige confirmación visible, escena a escena.
- Un Replay acredita que algo ocurrió una vez, en ese entorno y con ese resultado. No acredita que la práctica funcione hoy, ni sustituye el ensayo rojo-verde de la lente [Ensayo](validation.md).

## Exportación HTML desconectada

- Cuando la versión efectiva lo enumera, la exportación genera el artefacto desde la fuente sin ejecutarla ni mutarla, con el renderizador vendorizado, los recursos por ruta relativa y un manifiesto de exportación con hashes, licencias y procedencia. El destino jamás solapa la fuente.
- Las actividades que exigen Core quedan como texto visible para el alumno: entregar el comando o el paso, no un botón falso. Toda degradación y toda redacción aplicada se enumeran en el informe de exportación; lo no degradado ni redactado no se declara.
- Antes de entregar, abre el artefacto en destino desconectado — o verifica su inventario y su manifiesto si no hay navegador disponible — y regístralo por dimensión. Que el paquete exista no prueba que se lea bien sin conexión.

## Sin exportación en el binario efectivo

Las builds anteriores a la exportación desconectada no la tienen: no inventes su comando ni simules su manifiesto. La alternativa honesta es entregar la fuente con [Distribución](distribution.md) — ZIP, catálogo o bundle según destino — y declarar NOT_RUN para la exportación HTML con el nombre del binario observado. Si el paquete de evidencia existe pero la exportación no, la reproducción solo puede afirmarse dentro del Studio o la superficie que lo cargue en esta versión, y así se dice.
