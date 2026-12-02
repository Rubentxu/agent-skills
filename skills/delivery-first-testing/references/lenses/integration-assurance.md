# Lente: integración posterior a merge

**Pregunta:** ¿la composición del sistema permanece estable? Componer las garantías de integración por impacto y perfil autorizado; seleccionar integración entre módulos, E2E de recorridos críticos y escenarios de incompatibilidad reales solo donde aporten evidencia necesaria o assurance elegida. Adoptar recibos vigentes antes de ejecutar. Suite amplia únicamente si la política/garantías la exigen y el presupuesto está aprobado. No duplicar todos los UAT efímeros ya cubiertos en niveles más bajos. Si la suite de frontera (p. ej. E2E de UI) corre contra dobles, aquí corre al menos un recorrido crítico contra el proveedor real, o un control de paridad doble↔proveedor; un E2E verde sobre mocks que divergen del servidor es falso verde de integración. Distribuir/parallelizar cuando no rompe aislamiento; usar caché válida y trazabilidad de artefactos.

Un rojo posterior a merge exige arreglar o revertir antes de liberar; no se ignora como advisory cuando la garantía es obligatoria. Distinguir fallos de entorno de fallos de producto. Recalcular el mínimo de pruebas de smoke que deben permanecer en merge si una regresión escapa sistemáticamente.

**Cierre:** versión, módulos cubiertos, skips, rojo/verde honesto y acción de recuperación.

Aplicar [presupuesto y corte](budget-governance.md). Un corte de checks opcionales no bloquea integración suficiente; un fallo real no se oculta. Si la suite integral era obligatoria, preservar el candidato y ofrecer otro destino o cambiar política con autoridad antes de declarar integración aprobada. No reiniciar el reloj al pasar de desarrollo a integración.
