# ¿Qué lente corresponde a cada etapa?

## Registro de lentes

Cada lente declara la intención que la activa, los hechos o capacidades observadas que la habilitan en modo ejecución y la salida esperada. Sin esos hechos, la misma lente trabaja en modo diseño y devuelve NOT_RUN para lo no ejecutado: jamás afirma un soporte no observado. «Hecho» significa algo comprobado en esta sesión: una capacidad u operación anunciada por el Core efectivo, una salida de ayuda o de `doctor`, o un fichero presente en el árbol auditado.

| Lente | Intención | Hechos que la habilitan en ejecución | Salida esperada |
|---|---|---|---|
| [Curso: diseño](pedagogy.md) | Itinerario, objetivos y progresión de un curso | Objetivo y revisión de la tecnología fijados; fuentes legibles | Mapa objetivos → lecciones → prácticas → evidencia |
| [Curso: autoría](authoring.md) | Crear o proponer lecciones y laboratorios de un curso | `author validate` y `author propose` observados en el binario efectivo | Curso o propuesta en borrador, con digesto del índice respetado |
| [Showcase](showcase.md) | Exposición efímera que se lee sin importarla ni evaluarla | Carpeta con `showcase.md` en raíz y una superficie que la cargue en la versión efectiva | Documento de escenas válido, sin ejecución ni progreso |
| [Visual](visual.md) | Diagramas e imágenes offline dentro de lecciones o exposiciones | Renderizador que consume el contenido en la versión efectiva; validación sin errores de fence | Diagramas que renderizan sin red o degradan a fuente visible declarada |
| [Director](director.md) | Elegir el medio de cada escena por lo que debe percibirse y producir el vídeo formativo narrado con evidencia | Capacidad y autorización observadas por operación en Studio o interfaz efectiva. La síntesis nueva exige configuración. Reutilizar medios exige verificar integridad y permisos | Ficha por escena con medio elegido o descartado; toma reutilizada verificada por huella o pendiente solo del gesto, con remedio; si la ficha elige vídeo, MP4 exportado en estricto con manifiesto de hashes en la factoría del autor |
| [Journey](journey.md) | Recorrido guiado, ensayo con guion y vista previa en vivo | Servicio del laboratorio declarado y cadena de vista previa observable sin errores | Guion tipado válido y veredictos por paso solo si hubo corrida real |
| [Replay](replay.md) | Evidencia grabada y exposición desconectada sin laboratorio | Paquete de evidencia local con hashes concordantes y exportación observada en el binario | Artefacto offline verificable, o degradación declarada |
| [Entorno y laboratorio](environment.md) | Entorno reproducible, imagen por digest y práctica en sandbox | Runtime de contenedores sin errores y, para componer imagen, subcomando observado | Plan de preparación sin efectos y práctica ensayada o NOT_RUN honesto |
| [Ensayo](validation.md) | Validar estructura, fidelidad, práctica y transporte; comprobar «jerga no presentada» con glosario-fixture antes de sintetizar | Validador del binario efectivo sobre el artefacto real; para la jerga, el script local de la skill sobre el texto en orden de aprendizaje | Evidencia por dimensión, sin PASS sin ejecución; avisos de jerga con término, capítulo, segmento y sugerencia |
| [Distribución](distribution.md) | Paquete, catálogo o bundle para otros usuarios | Comandos de paquete, catálogo o bundle observados y destino autorizado | Candidato importable y verificado; publicación solo con aprobación |
| [Evolución](maintenance.md) | Adaptar el contenido a una revisión o a un feedback | Cambio o feedback identificable y lecciones afectadas enumerables | Mejora mínima propuesta, con las piezas no afectadas intactas |

Las lentes se combinan por relaciones entre hechos: por ejemplo, una exposición con diagrama y paquete de evidencia activa Showcase, Visual y Replay en ese orden, y ninguna afirmación sobre renderizado o reproducción sobrevive a un hecho ausente.
