# Evidencia de una revisión independiente

Para una entrega con varios criterios, fija en la tarea de origen el contrato aprobado antes de delegar. Recupera esa versión desde la autoridad del proyecto y el identificador real del artefacto desde la compilación. Nunca tomes ambos del informe del implementador. Usa un ID por combinación obligatoria de criterio, escenario y entorno. Conserva el resultado esperado, la acción, la fuente versionada y las invariantes junto a cada ID en el contrato. Las observaciones opcionales quedan fuera de required.

Ejemplo mínimo de contrato y forma del informe, con marcadores que deben sustituirse.

```json
{"required":["edit.keyboard"],"expected":{"edit.keyboard":"Tras guardar y recargar se conserva el cambio hecho por teclado."}}
```

```json
{"contract":"SHA256-del-contrato","candidate":"id-del-artefacto","author":"A","reviewer":"B","results":[{"id":"edit.keyboard","status":"PASS","observed":"Se releyó X=42","file":"trace.json","sha256":"SHA256-de-la-traza","valid_accepted":true,"defect_rejected":true,"improvement_accepted":true}]}
```

La traza debe incluir las entradas y salidas originales de los tres controles, el entorno real, la revisión del instrumento y el escenario del candidato. Calcula SHA-256 hexadecimal sobre bytes exactos. Conserva los intentos rechazados fuera del informe final.

```sh
python3 scripts/check_review.py contract.json report.json evidence "$ARTIFACT_ID"
python3 -m unittest discover -s tests
```

Un código distinto de cero bloquea la recomendación de cierre. Cero confirma coherencia estructural. Comprueba además identidad independiente, contenido de las trazas y correspondencia con los requisitos. El script confía en el contrato y el ID suministrados, no autentica firmas, acciones ni juicios. No escribe en Backlog.md. Si se usa otra herramienta conserva las mismas comprobaciones. Ninguna prioridad del tablero sustituye la aceptación.

Para preparar un paquete incluye intención y exclusiones, contratos que cambian, referencias con huellas, escenarios reproducibles y matriz requisito → tarea → prueba → evidencia. Antes de entregar intenta satisfacer literalmente cada tarea con una solución equivocada. Si es posible, precisa el criterio y registra el contraejemplo.

## Comparación opcional tras importar o replanificar

Si ya tienes ambos contratos en el formato `required` y `expected` anterior, usa `python3 scripts/check_review.py --compare-scope propuesta.json vigente.json`. Obtén las obligaciones vigentes del tablero efectivo, incluso las ya cerradas. Para pocas filas compara directamente las fuentes.

El diagnóstico emite JSON por ID original. `MATCH` conserva identificador y texto salvo espacios. `CHANGED` cambia el texto y `MISSING` no encuentra el criterio. Cada `MATCH` reserva su destino. Entre los restantes, `RENUMBERED` propone una correspondencia textual uno a uno. Si varios originales compiten por un candidato o hay varios candidatos, indica `AMBIGUOUS`. Comprueba canal, efecto y autoridad antes de reconocer una sustitución o denunciar una omisión. Las altas ajenas se ignoran. En este modo cero significa comparación realizada incluso con diferencias, y 2 indica entrada inválida. El diagnóstico no acepta tareas ni modifica contratos.
