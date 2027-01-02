# ¿Qué evidencia basta y qué límites rigen?

## Invariantes

- Fija repositorio, revisión, base del diff, árbol de trabajo, alcance y límites de acceso. Conserva políticas aplicables y distingue regla humana comprobada, documento no autenticado, preferencia del auditor y comportamiento observado.
- Etiqueta evidencia como `EJECUTADO`, `CÓDIGO`, `DOCUMENTADO`, `HISTÓRICO`, `INFERIDO` o `NO VERIFICADO`. Un test presente no ha pasado; un recibo de otro SHA no acredita el actual; una alerta automática es un candidato.
- Ninguna ausencia, porcentaje, CVE o estado de CI se presenta como medido sin respaldo. Contrasta productor y consumidor, exclusiones, generados y carga dinámica antes de concluir.
- Respeta la autorización existente para ejecutar, instalar, modificar o enviar datos a terceros. Una revisión de solo lectura puede terminar con evidencia estática y límites explícitos. No expongas secretos en los hallazgos.
- Comparte el plan y presupuesto de validación vigente. Una revisión focal no dispara doce dimensiones, herramientas adicionales, suite completa ni un gate nuevo.

Al revisar un evolutivo activa `evolution-review` para reconstruir la intención, cuestionar el instrumento y separar lo ejecutado, inspeccionado e inferido. Intenta refutar la conclusión con datos crudos antes de recomendar cierre.

## Ruta mínima

1. Recupera el diff o componente y las fuentes necesarias. Reutiliza evidencia cuando su revisión, alcance y condiciones sigan siendo válidos; consulta [método y severidad](01-evidence-workflow.md) para clasificarla.
2. Formula la hipótesis y el resultado que la refutaría. Selecciona las dimensiones afectadas por el diff, consumidores y riesgos transversales; declara el resto fuera de alcance. Las doce dimensiones corresponden a una auditoría global solicitada.
3. Lee ambos lados del contrato y descarta falsos positivos. Usa herramientas disponibles solo si resuelven una incertidumbre concreta. Los comandos, versiones, configuración y límites deben permitir repetir la comprobación.
4. Ejecuta las verificaciones autorizadas necesarias. Conserva los gates exigidos para integración/release y evidencia del SHA pertinente; distingue fallo, timeout, flakiness, omitido y no ejecutado.
5. Termina al resolver la pregunta o agotar el límite. Entrega defectos confirmados, riesgos y pendientes por separado, con siguiente acción. **Cero defectos confirmados** es una salida válida; no completes cuotas.
