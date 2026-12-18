# Lente Ensayo: validación proporcional

**Intención que la activa:** obtener evidencia suficiente sobre un cambio concreto, sin convertir el proceso en una batería fija. **Hechos que la habilitan:** el validador del binario efectivo sobre el artefacto real, y para la práctica, un sandbox autorizado. **Salida esperada:** cada dimensión como PASS, FAIL, NOT_RUN o N/A justificado. Cuando la versión efectiva ofrece un plan de preparación sin efectos, forma parte de este ensayo y de la lente [Entorno y laboratorio](environment.md): dice qué falta antes de ensayar, sin descargar ni arrancar nada.

No conviertas el proceso en una batería fija. Decide según el cambio y su riesgo; reutiliza evidencia vigente. Registra versión del Core, revisión de contenido y tecnología, entorno, comandos, resultado y límites.

| Dimensión | Evidencia mínima |
|---|---|
| Estructura | `ikasforge author validate <id> --dir <raíz> --json` o `ikasforge validate <dir> --json`; salida y código |
| Fidelidad | API y ejemplos contrastados con versión/revisión; ejecutar ejemplos representativos cuando sea posible |
| Práctica | Sandbox autorizado: estado inicial incorrecto produce FAIL con pista, respuesta correcta produce PASS; error de entorno separado |
| Experiencia | Vista previa o VS Code: código visible, navegación, editor/terminal y acciones comprensibles; UI real si se afirma UI real |
| No regresión | Hash/diff de lecciones previas no afectadas, revisar solo contratos y rutas modificados |
| Preparación | Plan sin efectos de la versión efectiva, si existe: dependencia presente, ausente o con remedio, sin descargar ni arrancar nada |
| Transporte | Paquete, identidad y digest; importación en perfil desechable y lectura |
| Publicación | Índice/artefactos HTTPS desde consumidor sin credenciales e instalación real |

Registra cada dimensión como PASS (evidencia observada), FAIL (defecto reproducido), NOT_RUN (sin ejecución o sin infraestructura) o N/A (justificado). Un draft, mock, fixture, validador o importación no acreditan un laboratorio real. Un error de entorno no es un fallo del alumno.

No ejecutes material externo desconocido en el host. Usa un perfil desechable y un sandbox limitado para las prácticas, nunca la biblioteca del alumno para pruebas invasivas. Si faltan permisos o runtime, conserva el borrador y explica la prueba pendiente.

Cierre: criterios logrados, evidencias referenciables y pendientes que cambian la aceptación. No prometas experiencia validada ni publicación por el mero hecho de que los archivos estén en Git.

## Composición opcional con Begira

Para laboratorios guiados, descubre opcionalmente `begira` con consentimiento del aprendiz. Separa intento autónomo y ayuda; no captures otras sesiones ni conviertas observación en requisito del curso.
