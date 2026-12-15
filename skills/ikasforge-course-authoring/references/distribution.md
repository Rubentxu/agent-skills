# Lente Distribución: empaquetado, perfiles y catálogo

**Intención que la activa:** entregar el curso o la exposición a otros usuarios en el canal adecuado, sin publicar nada sin aprobación. **Hechos que la habilitan en ejecución:** los comandos del canal enumerados en el binario efectivo y el destino autorizado. **Salida esperada:** un candidato verificado por importación limpia, con su promesa de perfil comprobada o rechazada.

Los perfiles de distribución se prometen solo con el inventario que genera el Core al empaquetar o exportar, nunca con una declaración manual en el contenido: el perfil de solo lectura grabada promete únicamente narrativa, recursos y evidencia aprobada incluidos y verificados por hash, jamás runtime, imagen ni laboratorio; el conectado añade referencias externas fijadas por digest con origen identificable y rechaza lo no fijado; el completo exige además los artefactos redistribuibles incluidos en el paquete. Lo que un perfil no puede cumplir se rechaza en la generación, no se promete en falso al consumidor. La exportación HTML desconectada y su inventario pertenecen a la lente [Replay](replay.md).

Elige el canal según el destinatario, no por defecto: fuente o ZIP para compartir, catálogo HTTPS estático para una academia, bundle offline para entorno desconectado, OCI solo cuando el registro y contrato de la versión lo soporten. Ningún curso necesita un catálogo central de IkasForge.

1. Revisa licencias, secretos, fixtures, requisitos y versión de curso. Verifica contenido y que los borradores no se presenten como publicados. La decisión de retirar draft y la publicación externa son explícitas.
2. Descubre sintaxis exacta mediante `ikasforge --help`, `author help`, `package help` y `catalog help`. La CLI observada permite importar una fuente, exportar un curso de la biblioteca como ZIP, `package pack`/ `package publish` por digest (el contrato actual declara registro local de prueba), y `export-bundle`/ `import-bundle` para offline. No presupongas OCI remoto ni soporte de autenticación.
3. Prepara candidato en destino aislado; importa y verifica el paquete con el Core real. En catálogo, consulta su contrato vigente y genera índice desde metadatos/artefactos reales, no hashes inventados. Mantén ID, versión, tamaño y SHA-256, URLs confiables del mismo origen cuando lo exija el cliente, requisitos y procedencia. No cambies bytes de una versión publicada; usa una versión nueva.
4. Verifica en local antes de publicar; activa el índice solo después de disponer de todos los artefactos. Publica únicamente en el destino autorizado con el mecanismo ya configurado; no expongas repositorios privados, credenciales ni imágenes sin licencia.
5. Desde consumidor limpio, verifica HTTPS, descarga, integridad, importación y lectura; el arranque de laboratorio es otra comprobación. Si no se puede desplegar o alcanzar el sitio, NOT_RUN para disponibilidad. No equipares Git commit a despliegue.

Ejemplo de consumo, sustituyendo origen, ID y versión por valores reales autorizados (confirma ayuda):
```bash
ikasforge catalog source add mi-academia "$CATALOG_URL"
ikasforge catalog source refresh mi-academia
ikasforge catalog install "mi-academia:$COURSE_ID@$VERSION"
```

No pases confirmaciones automáticas sin autorización; no reemplaces el progreso ni una práctica activa. Para actualizar, consulta el contrato explícito de actualización de la versión instalada. El operador prepara runtimes y laboratorio por separado. Entrega al autor comandos de consumidor, URL o ruta, revisión, digest y limitaciones.
