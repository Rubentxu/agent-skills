# Refinar una tarea existente con el mínimo cambio útil

## Comparar antes de escribir

1. Recupera la tarjeta vigente, incluidos AC marcados, DoD, notas y evidencia posterior a la descripción. Abre el contrato y el consumidor. Separa ya demostrado, pendiente, contradicho y no ejecutado. Si el agregado difiere del detalle, cuenta los casos por ID y explica la discrepancia.
2. Formula el fallo plausible que pasaría hoy o la decisión material que aún tendría que improvisar el ejecutor. Si no encuentras ninguno, conserva la tarea. Si la implementación ya existe, concreta la comprobación pendiente y evita pedir otra implementación.
3. Devuelve un complemento listo para adjuntar, con ID, revisión y criterio afectado. Incluye la diferencia frente al original, decisión concreta y motivo, ancla del cambio, resultado de ejemplo y prueba que diferencie soluciones. No dupliques AC ni conviertas una recomendación en condición retroactiva de cierre. Mantén fuera del prompt la historia no necesaria.
4. Si el coste de lectura crece, justifica cada añadido por una decisión que resuelve o una regresión que permite detectar. En un cambio local empieza por el contraejemplo y un ancla. Usa diseño extenso solo si persiste riesgo material. Indica qué parte de la propuesta sigue sin comprobar.

## Coordinar varias extracciones

Antes de delegar tareas hermanas cruza símbolos que mueven, contratos que consumen, exportaciones, archivos de pruebas y otras escrituras. Un mismo símbolo trasladado por dos tareas exige resolver su propietario. El mismo archivo sin símbolos en común puede requerir orden de integración, sin imponer una dependencia funcional al tablero.

Ejemplo. Dos extracciones quieren mover la clasificación de fallos a presentación y a espera. Asigna un único propietario neutral de la causa tipada. La política de reintento recibe causa y reloj, la presentación traduce la causa y la fachada preserva exports. Elige qué cambio introduce el tipo y cuál lo reutiliza. No copies el clasificador a cada módulo. La paginación devuelve hechos y el coordinador conserva sesión, cancelación y publicación. Decide si adaptar sucesivamente sobre el primer candidato o usar reservas aisladas y una unión explícita. Reprueba el consumidor sobre el resultado combinado.

## Demostrar que el diseño aporta valor

Para un refactor separa pruebas de caracterización (verdes antes y después) de una regresión descubierta (roja antes, verde después, con autorización para cambiar comportamiento). Evita suponer que la base es correcta. Una prueba que no arranca, un filtro vacío o un import privado roto no demuestra detección. Valida en la superficie pública y contrasta un caso límite, por ejemplo demora explícita cero frente a ausencia, o respuesta cancelada que dispara otra lectura sin mover el cursor.

En un piloto usa la tarjeta sin cambios como control, conserva el mismo código y herramientas y registra qué instrucciones varían. Somete pruebas a los mismos defectos deliberados sobre una copia aislada si el riesgo justifica el coste. Cuenta solo transiciones de caso verde a fallo pertinente. Descuenta defectos que ya detectaba la suite. No elijas por cantidad de tests, tamaño de texto o éxito aislado. Registra límites de la muestra y de la medición. No conviertas el ensayo en un gate habitual.

## Límites de la recomendación técnica

No congeles una firma antes de revisar sus efectos. Si la función actual solo lee el reloj al programar espera, pasar now() ya evaluado introduce una lectura incluso cuando decide parar. Pasa el reloj diferido o devuelve una demora que el coordinador convierte en plazo conservando el contrato existente.

En operaciones asíncronas caracteriza por separado resultado visible y resultado de la llamada, tanto si la respuesta llega como si falla tarde. Compara resolución o rechazo, número y orden de lecturas, efectos tras cancelar, y estado final. Descarta una optimización que encubra un cambio de contrato. Si el diseño contradice la base, corrige el diseño y los encargos afectados antes de hacer que las pruebas bendigan la diferencia.
