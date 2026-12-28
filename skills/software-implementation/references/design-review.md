# Decidir antes y contrastar el candidato

Usar este recorrido al tocar código si el host permite el análisis y aporta evidencia útil. Mantener el router puro. El implementador elige los ficheros relevantes, incluidos consumidores y destinos nuevos, nunca una exploración global por defecto. Ejecutar desde la raíz de un worktree limpio. Si hay trabajo previo, preservarlo y revisar manualmente el delta. Mantener la evidencia en un directorio privado externo al repo. No publicar fuentes ni informes brutos en el backlog.

## Antes

Usar la sesión real del selector con ubicación pendiente, autoridad confirmada y operación resuelta. Respetar límites de herramientas y datos. Descubrir versiones y ayuda de los binarios autorizados antes de invocarlos. Si ya hay evidencia vigente del host, aprovecharla en la revisión manual sin repetir el análisis. Sin binarios, omitir las opciones correspondientes.

Ejemplo para Bash con S apuntando al directorio de esta guía de implementación (raíz de la skill), D al directorio privado y C al binario absoluto de CogniCode.

```bash
review="$S/scripts/design_review.py"
python3 -B "$review" before "$D/session.json" src/a.ts src/b.ts src/shared.ts --cognicode "$C" > "$D/before.json"
```

Leer guidance y seguir sus enlaces. Los indicios se unen a los de sesión. El texto local sugiere API obsoleta, función sin implementar, estado ambiguo, lectura desde tests o trabajo repetido en un bucle cercano. Hay falsos positivos, por ejemplo una prueba que lee datos. CogniCode inspect v1 aporta declaraciones. Dos funciones homónimas en ficheros distintos sugieren duplicación y requieren comparar cuerpos y contratos. Conservar state incluso si es unknown. Sin símbolos no se deduce código muerto.

Para Guard, añadir en ambas fases de observación `--guard "$G" --pack "$P" --mapping "$D/rules.json"` solo si se autoriza analizar **todo el workspace**. G es un binario absoluto. P es un pack existente autorizado. La adaptación usa scan JSON de 0.27.5. El mapa local asocia identificadores reales del pack con señales del catálogo, por ejemplo `{"mi-regla-de-unidades":"mixed-units"}` únicamente si esa regla mide esa condición. Sin mapa se conservan observaciones del ámbito sin activar lentes por ellas. No inferir significados de mensajes o severidades. Revisar exit, summary, coverage, unsupported y provenance. 3 indica incompletitud. Errores y NOT_RUN dejan lagunas. Nunca lanzar check ni instalar por esta ruta.

## Decisión y contraste

Antes de editar, escribir decision.json. Separar ficheros observados de los que se permite modificar. Elegir restricciones sencillas que una regresión concreta pueda romper. Documentar el descarte de falsos positivos en why.

```json
{"scope":["src/a.ts","src/b.ts","src/shared.ts"],
 "why":"Un decodificador compartido preserva la diferencia entre vacío y error.",
 "test":"Probar entrada inválida, vacía y ausente en ambos consumidores.",
 "functions":[{"path":"src/shared.ts","name":"decode","count":1}],
 "checks":[{"path":"src/shared.ts","literal":"function decode(","count":1},
           {"path":"src/a.ts","literal":"function decode(","count":0},
           {"path":"src/b.ts","literal":"function decode(","count":0}]}
```

```bash
python3 -B "$review" decide "$D/before.json" "$D/decision.json" > "$D/plan.json"
# Conservar el plan original. Implementar y probar antes de crear el commit.
python3 -B "$review" after "$D/plan.json" --cognicode "$C" > "$D/after.json"
```

La lista opcional functions contrasta nombres de funciones y recuentos en CogniCode, incluso si un comentario engaña al control literal. Leer function_checks aparte. OBSERVED refleja el recuento devuelto, REVIEW una diferencia y NOT_RUN falta de datos. Con state unknown, una lista vacía o cobertura parcial, confirmar manualmente toda ausencia.

El supervisor conserva el plan previo y contrasta hashes, diff, pruebas y resultados. STALE exige revisar la nueva base. DRIFT identifica índices de checks desde cero o ficheros fuera de alcance (incluye nuevos sin seguimiento salvo ignorados). UNCHANGED indica ausencia de cambio medido. MATCH solo confirma alcance y recuentos literales, sensibles a comentarios y formato. Confrontar también los símbolos, consumidores, comportamiento y AC. El informe no autentica el orden de edición. Repetir si cambia el candidato. Ante discrepancias corregir o explicar y acordar una nueva decisión, sin retocar la anterior para forzar coincidencia.

new_candidates agrupa por origen, señal y ubicación de fichero o nombre, ignorando desplazamientos de línea. No mide cardinalidad ni demuestra resolución. guard_context compara versión, pack, perfil y mapa. Incluso con contexto igual comprobar cobertura y procedencia antes de interpretar el delta. Un cambio de observaciones es asesoramiento y nunca un gate. El proceso termina normalmente al emitir un informe, incluso con DRIFT. Un fallo del adaptador requiere revisión manual.
