# Principios de ingeniería situacionales

No son una lista de gates ni una obligación de aplicar todos los patrones. Elegir según consecuencias observadas.

| Principio | Decisión práctica |
| --- | --- |
| Simplicidad | Comparar mantener, modificar y abstraer; evitar flexibilidad especulativa |
| Módulos profundos | Ocultar complejidad e invariantes tras pocas operaciones significativas; no crear capas que repitan parámetros |
| SRP y cohesión | Agrupar decisiones que cambian juntas; separar políticas y mecanismos si su evolución lo exige |
| Lenguaje ubicuo | Identidad, vocabulario y semántica coherentes en API, código y tests; distinguir contextos del dominio |
| Contratos | Invariantes, estados válidos, errores, efectos, permisos y compatibilidad explícitos en límites relevantes |
| Localidad y connascence | Reducir conocimiento compartido y propagación de cambios, especialmente entre módulos; no confundir relación estática con temporal |
| Reutilización | Reusar responsabilidad y decisión de dominio existentes antes de crear; coincidencia textual sola no justifica compartir |
| Efectos aislados | Preferir decisiones puras donde aporten claridad; adaptar al stack; controlar ciclo de vida, errores y concurrencia |
| Evolución | Incrementos reversibles y migraciones compatibles; no reescribir por estética |
| Documentación útil | Explicar por qué, contratos y uso público; código y tests muestran cómo; no comentarios redundantes |

Fuentes para profundizar, no políticas del proyecto: [A Philosophy of Software Design](https://web.stanford.edu/~ouster/cgi-bin/book.php), [Connascence](https://connascence.io/). La skill pure-functional-design profundiza cuando el problema lo justifica. Mantener el código idiomático del lenguaje y la arquitectura adoptada; no imponer un estilo universal.
