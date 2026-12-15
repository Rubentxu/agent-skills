# Lente Entorno y laboratorio: entorno reproducible y práctica aislada

**Intención que la activa:** declarar qué software necesita una práctica, prepararlo de forma reproducible, reutilizar el mismo entorno en otra máquina y ensayarla en un sandbox autorizado sin contaminar el host del alumno ni el del autor.

**Hechos que la habilitan en ejecución:** el diagnóstico del runtime de contenedores sin errores para practicar de verdad; la presencia enumerada de los subcomandos de entorno o de preparación en el binario efectivo para componer imagen o planificar; y el perfil o la infraestructura de laboratorio aportados por el operador cuando el curso lo exige. Cada hecho habilita una parte distinta: no se canjean entre sí.

**Salida esperada:** un plan de preparación sin efectos que dice qué falta y por qué, o una práctica ensayada en sandbox con veredicto separado entre error del alumno y error de entorno. Como mucho, y solo si se ejecutó, una imagen verificada por digest.

## Declarar el entorno sin ejecutarlo al validar

- El manifiesto del curso puede declarar su entorno — base, paquetes y revisión fijada de la fuente de paquetes — y esa declaración se valida como dato. Validar el manifiesto no ejecuta Nix, no descarga nada y no prueba que el entorno exista en destino: son tres afirmaciones distintas.
- El consumidor de una imagen ya compuesta no necesita Nix en su máquina: le basta la referencia por digest y el lock de distribución. Ofrece siempre esa vía antes que pedir un Nix local.
- Componer la imagen desde el lock ocurre en un builder aislado, sin montar el Nix del host; verificarla solo lee el runtime local y jamás descarga. Confirma en la ayuda de la versión efectiva los nombres exactos antes de escribirlos en una lección, y no copies esquemas completos de Nix en la skill ni en el contenido: el spec sigue el esquema del producto y se descubre ahí.

## Preparación sin efectos y laboratorio

- Antes de ensayar, un plan de preparación sin efectos enumera por dependencia qué está presente, qué falta y qué remedio existe, sin arrancar el laboratorio ni descargar imágenes. Las sondas, cuando la versión las ofrece, son de solo lectura: la presencia local se consulta, no se provoca una descarga para «descubrirla».
- La práctica corre en la terminal aislada o el sandbox del perfil del laboratorio, nunca en el host ni en la biblioteca del alumno. El comprobar observa un resultado independiente: estado inicial incorrecto produce FAIL con pista, respuesta correcta produce PASS, y un fallo de entorno se reporta como tal, jamás como error del alumno.
- Las credenciales, el perfil del clúster y los secretos los aporta el operador por separado y nunca viajan dentro del curso, el lock ni la evidencia.

## Sin Nix, sin runtime o sin clúster

- Sin Nix local: no compiles entornos en el host. Consume la imagen por digest si existe, o deja el spec declarado con NOT_RUN de composición y el comando exacto para componerlo donde haya builder.
- Sin runtime de contenedores: el plan sin efectos sigue siendo útil en modo estático si la versión lo ofrece; la práctica queda NOT_RUN y la estructura puede seguir siendo PASS. No sustituyas el sandbox por ejecutar en el host «para avanzar».
- Sin clúster o sin perfil de laboratorio: la lección se autoría contra el contrato declarado, el ensayo en vivo queda NOT_RUN y el remedio es responsabilidad del operador, no una invención del contenido.
