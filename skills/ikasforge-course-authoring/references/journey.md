# Lente Journey: recorrido guiado, runbook y vista previa

**Intención que la activa:** guiar a una persona —o ensayar con un agente— por una aplicación o un servicio reales, paso a paso, con resaltado, esperas confirmadas y diagnóstico cuando un paso es ambiguo; o revisar en vivo el servicio que una práctica declara.

**Hechos que la habilitan en ejecución:** el servicio de laboratorio está declarado en el curso y responde; la cadena de vista previa de la versión efectiva abre ese servicio sin errores; y, para el recorrido en vivo, el navegador fijado del perfil de pruebas es resoluble según [descubrimiento](discovery.md). Sin esos hechos, esta lente no finge una corrida: deja el guion listo para ensayar y devuelve NOT_RUN en vivo.

**Salida esperada:** un guion tipado que la validación acepta, con veredictos por paso únicamente si hubo una corrida real. Un guion válido sin correr es diseño, no evidencia de recorrido.

## Contrato del guion, sin copiar su API

- El recorrido guiado y el plan finito de ensayo son fences tipados del contenido (`ikf-journey`, `ikf-runbook` en la nomenclatura observada). Su vocabulario es cerrado: modos, operaciones y expectativas admitidos los enumera la validación de la versión efectiva, y un paso sin criterio de localización o con claves que nombran código o destinos lo rechaza. Esta skill no reproduce la tabla completa de operaciones; se descubre escribiendo el guion mínimo y leyendo los diagnósticos del validador.
- El contenido nunca aporta código, comandos de shell ni destinos arbitrarios: a lo sumo nombra el servicio declarado y localizadores estables. Ejecutar un clic de escena jamás equivale a ejecutar shell.
- Un paso cuyo localizador casa con varios elementos es un diagnóstico, no una elección silenciosa: se pausa, se explica la ambigüedad y la persona decide omitir o corregir. Que un paso «parezca» correcto no lo da por superado.
- La vista previa en vivo nace de una acción declarada por la lección sobre el servicio del sandbox; ningún puerto arbitrario se materializa por el hecho de escribirlo. La resiliencia entre vivo y grabado cambia de escena solo con confirmación visible: nunca se sustituye en silencio lo que la persona estaba viendo.

## Modos de trabajo honestos

- **En vivo:** con servicio, vista previa y navegador observables, el recorrido se ejecuta y cada paso produce su veredicto. Solo este modo acredita la experiencia. Cada hito se contrasta con la evidencia entre al menos dos instantes —antes y después del gesto—: un gesto sin efecto bloquea en vez de pasar, una tarjeta estática legítima no se acredita como recorrido vivo, un replay honesto se nombra como tal, y sin frame o con hueco de evidencia el paso queda `not_run`, nunca ok por ausencia (IKF-452). Una superficie retirada en la versión efectiva —el Studio web servido observado en IKF-447 retira terminal y editor con 410 `web_ui_sunset`— no acredita experiencia en vivo de esa superficie: declárala FAIL/NOT_RUN de esa superficie, usa la superficie que tu sesión sí enumere (VS Code/CLI/cast) y nunca atribuyas una captura web a la GUI nativa.
- **Ensayo (rehearsal):** sin servicio en vivo, el guion se valida estructuralmente y se revisan localizadores contra la aplicación de referencia fijada cuando exista. Resultado: guion revisado + NOT_RUN en vivo, con el remedio concreto.
- **Diseño:** sin aplicación de referencia, solo se redacta el guion con criterios de localización estables y se declara qué falta para ensayarlo.

Sin Playwright resoluble, sin clúster o sin la superficie de VS Code, no instales navegadores ni arranques servicios para «probar rápido»: baja de modo, declara el límite y deja el comando o la acción que el propietario debe autorizar. Lo mismo aplica al revés: una captura o un resumen de corrida ajeno no acredita tu guion en este entorno.
