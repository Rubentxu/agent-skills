# Piloto de aceptación de Studio · 1 de enero de 2027

Reproducción independiente sobre el [árbol 3a99883](https://github.com/Rubentxu/bevy-2d-editor/tree/3a99883eeb9689b5cfd5daf55d6c742bf05c1337). Se reutilizaron los criterios del paquete 05 y la evidencia de la GUI nativa de Islas de Bronce de la revisión 07. Estos archivos externos no se redistribuyen aquí.

```sh
python3 pilot8.py "$CHECKOUT" "$R05/Criterios.csv" "$R07/datos/paridad.csv"
```

Usar el checkout Git completo con backlog y ambos paquetes descomprimidos. El comando usa la biblioteca estándar y solo lee datos. Su salida JSON documenta observaciones. Completar la lectura no acepta ninguna tarea.

| Contraste | Resultado observado |
|---|---|
| Propuesta frente a tareas | 105 criterios heredados coinciden por clave, número y texto. Faltan 20 ampliaciones y ocho criterios de UI01/UI02 bajo sus claves previstas. Comprobar equivalencias antes de importar. |
| Cierres TASK-811 a TASK-831 | 21 Done. Al menos 12 resúmenes reconocen criterios abiertos mediante frases explícitas. Revisar esas contradicciones. La mera aparición de NOT_RUN no dispara el hallazgo. |
| TASK-831 | 74 PASS, 0 FAIL, 9 NOT_RUN, veredicto global NOT_VERIFIED. En el script D04 revisado, la última condición solo consulta FAIL y permite salida 0. Se infiere de la fuente fijada por SHA-256 sin volver a ejecutar la batería. |
| UI-S09 | La secuencia derecha, Mayús+derecha y arriba termina en (−259, −115) según el borrador registrado. La matriz califica este movimiento como PASS. No acredita guardar ni todo el editor. |
| UI-C02 | Las cuatro capturas nativas son idénticas byte a byte dentro de cada resolución (1280 y 1440 de ancho). La matriz registra FALLO al cambiar de herramienta. No se infiere que falte la lógica de dominio. |

Estas comprobaciones verifican evidencia ya recogida. No miden rendimiento ni el comportamiento de una nueva compilación. El detector de frases está limitado al idioma y formato de estos resúmenes. La ausencia de una coincidencia deja el caso indeterminado.

SHA-256 de los insumos externos

- R05 Criterios.csv `51b7455dd0c9a3f8bab9b450447b860c665d983e2a9b777bdb935100f03681fc`
- R07 paridad.csv `01edc9032e92503254862c37a3667a825c52f25d1a8c8e874b28a2e1ec2d8586`

## Contraste con la decisión de cierre

Desde esta carpeta, en el checkout de agent-skills, ejecuta la comprobación opcional con los mismos insumos.

```sh
python3 replay8.py "$CHECKOUT" "$R05/Criterios.csv" "$R07/datos/paridad.csv"
```

El ensayo conecta la comparación de alcance, la proyección de aceptación y el plan de transición del tablero. Los contratos de prueba aíslan una observación cada vez. Simulan casillas completas, revisión integrada y comprobaciones auxiliares verdes para que ninguna de ellas encubra el resultado. No hay permiso de escritura. Se usan las funciones de prueba del repositorio y no se requieren como dependencia de una instalación individual.

| Entrada | Proyección | Plan del tablero |
|---|---|---|
| Movimiento real UI-S09 | CANDIDATE_READY | PROPOSE_ONLY |
| Navegación real UI-C02 | FAIL | BLOCKED |
| Sustituir solo el canal del positivo por web | NOT_RUN | INSPECT_MORE |
| Aplicar el veredicto D04 a comprobaciones verdes | NOT_RUN | INSPECT_MORE |

Los dos últimos casos son controles construidos a propósito. El primero solo acredita el movimiento. La salida de estos ejemplos nunca cierra una tarea. Si un adaptador omite el veredicto o si el proceso salta la comprobación y cambia el estado directamente, el sistema no puede detectar esa omisión.

## Repetición en ventana nativa

Se abrió otra copia del muelle de Islas de Bronce con `play-window --editor --project` en Xvfb 1440 × 900, escala 1, Vulkan y repetición de teclado desactivada. El binario de desarrollo tiene SHA-256 `35c97a6c3fb52fa44ef4b161b5fb5fd376ce165d7f13026f14feb2a69598e4a8`. Tras 2, 3, 4 y 1 con foco en la ventana, las capturas RGB conservaron el hash inicial `e3a6a6fd1f576bf77d355a899f23c50254899ab3461e73cd38b04214e1b9f8ab`. Las flechas sí cambiaron la pantalla y el borrador pasó por (−269, −116), (−259, −116) y (−259, −115). La escena guardada permaneció en (−270, −116). Este contraste confirma dos casos del mismo binario y no evalúa una versión posterior.
