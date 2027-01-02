# Objetivo y evidencia

## Formular una condición de éxito

Usa el encargo, tarea o handoff actual. Para un cambio pequeño basta una frase. Para varios entregables, identifica por separado qué experiencia debe funcionar en cada destino y qué debe conservarse. Acota una cola por filtro y corte acordados. Una tarea bloqueada no desaparece de la cola por cambiarla de columna.

> Al hacer [acción] desde [interfaz y versión], [consumidor] observa [efecto]. Se conserva [invariante]. Demuéstralo con [comprobación y resultado esperado]. El alcance termina en [destino]. Respeta [restricciones y límite si existe].

No inventes umbrales, permisos ni destinos. Si solo se pide diagnóstico, el resultado puede ser una reproducción, causa sustentada y límites de la conclusión.

## Decidir después de cada hito

| Observación | Acción |
|---|---|
| Falta una comprobación viable | Ejecuta la menor que diferencie éxito de un fallo plausible. |
| Falla el comportamiento | Aísla la causa con el dato nuevo, corrige dentro del alcance y repite las garantías afectadas. Conserva los fallos relevantes. |
| El proceso sigue vivo | Adopta su identidad. Avanza obligaciones independientes y usa eventos disponibles. No relances ni liberes por silencio. |
| Nueva instrucción o compactación | Reconcilia objetivo vigente, permisos, revisión, cambios locales, operaciones y presupuesto acumulado. Retoma el primer hueco. |
| Solo queda trabajo ajeno o falta un recurso indispensable | Devuelve la prueba del impedimento, obligación pendiente, responsable y señal concreta para reanudar. |
| Se alcanza un límite | Conserva candidato y pendientes en el mecanismo disponible. Indica si el resultado sigue incompleto. |
| Todo lo asignado está demostrado | Entrega al destino autorizado. Si queda revisión externa, identifica al siguiente responsable. Evita mejoras especulativas. |

Si el usuario pide parar, interrumpe el bucle de inmediato. No arranques nuevas verificaciones. Distingue operaciones aún activas de las que consta que terminaron.

## Hacer visible lo comprobado

Resume en el canal autorizado una línea por resultado relevante. Incluye criterio, candidato y superficie, método, esperado frente a observado, referencia segura y pendiente. Un enlace solo no permite juzgar el resultado. Una referencia inaccesible tampoco demuestra que la observación sea falsa. No adjuntes secretos, rutas privadas ni transcripciones completas.

Ejemplo ficticio de NextDraw. AC1 en web, candidato A. Al reabrir el documento se esperaban tres claves y se observaron tres. AC2 en exportación, mismo candidato. Se esperaba que el último fotograma reflejase la posición final, pero se observó la inicial. La siguiente acción es comparar el tiempo de muestreo del exportador y el reproductor. Si cambia la interpolación común, volver a verificar ambas superficies.

## Optimizar con límites

Fija métrica, dirección, carga, entorno y garantías de corrección. Mide primero la referencia y después cada cambio en condiciones comparables. Informa variabilidad y muestras. Si no hay referencia fiable, evita atribuir ganancias. Conserva solo mejoras verificadas sin tocar trabajo ajeno. Termina al alcanzar la meta o agotar opciones justificadas dentro del encargo, indicando si la meta sigue pendiente.

## Continuidad según el host

- Codex con Persistent disponible puede continuar dentro del turno. Integra correcciones y retoma los restantes entregables. Si se pidió vigilar, define señal, reacción y condición de parada. No prometas ejecución en segundo plano sin soporte observado.
- En Claude Code con /goal, formula una condición evaluable desde el diálogo. Expón mediciones y contraejemplos relevantes antes de terminar el turno. Si cambia la condición, conserva obligaciones vigentes al reformularla. Una regla de parada por coste no acredita éxito.
- En OpenCode u otro host, aplica estas decisiones mientras tengas control. Usa seguimiento nativo cuando exista. Si un supervisor externo controla el relevo, devuélvele el estado sin instalar hooks ni activar bucles competidores.

[OpenAI](https://learn.chatgpt.com/docs/long-running-work?surface=app) · [Claude Code](https://code.claude.com/docs/en/goal)
