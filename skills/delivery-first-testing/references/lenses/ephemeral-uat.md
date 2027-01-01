# UAT/E2E efímero de un ciclo con Harness Base

Antes de construir, escribe criterios observables desde el consumidor. Solo él acepta. El agente aporta evidencia y marca `ACCEPTANCE_PENDING` hasta entonces. Los checks de desarrollo no son UAT. Elige la menor frontera real (CLI, API, gRPC, navegador o instalación). Planifica el check decisivo del supervisor y la revisión o artefacto objetivo. Verifica binario/HEAD antes de contar evidencia. Sin herramienta necesaria o artefacto vigente, marca `BLOCKED`.

## Alcanzabilidad y prueba negativa de conexión

- Desde la entrada pública, prueba descubrimiento, configuración o instalación según corresponda, operación y resultado visible. Usa fixtures solo para datos auxiliares. No precargues la capacidad si se prueba su aprovisionamiento ni sustituyas el cliente requerido por HTTP simulado.
- Para validar una receta, ejecuta en aislamiento sus bloques literales revisados y autorizados. Si el binario instalado rechaza una opción, registra versión y fallo. Eso prueba incompatibilidad con esa versión. Si queda fuera del contrato, deja pendiente la prueba con la CLI prometida. Si está cubierta, corrige la causa y repite la receta sin retoques manuales.
- Distingue protocolo, persistencia y pantalla. Para restauración, contrasta el estado guardado con la vista tras cerrar y reabrir.
- Ante conexiones nuevas o cobertura dudosa, retira en aislamiento el registro, ruta o flag y restaura después, sin tocar ramas publicadas. Si la aceptación sigue verde, no mide la conexión. Sin mutación rutinaria ni batería completa por defecto para cambios internos.

## Ejecución y cierre

Reutiliza `test-harness/` o `v2/test-harness/`. Si falta, adapta la [plantilla portable](../../assets/test-harness-base/README.md) sin añadir otro framework ni trasladar infraestructura al repo de la skill. Reutiliza drivers, fixtures, perfiles, aserciones, observabilidad y limpieza. Crea solo escenarios específicos repetibles en `.sessions/` ignorado por Git o `mktemp` externo.

1. PREPARE. Aísla entorno, datos y estado mutable por sesión, con puertos dinámicos, servicios identificados y timeout.
2. EXECUTE y ASSERT. Ejecuta el producto real. Comprueba resultados públicos y negativos discriminantes con esperas condicionadas. Salir con 0 antes de la aserción es falso verde.
3. EVIDENCE. Guarda sesión, SHA/digest, resultado, fallos, omisiones y cobertura efectiva. Compara localmente y devuelve solo diferencias relevantes, identidad y referencia a la evidencia, sin volcar logs ni histogramas. Ante truncamiento, recupera solo el tramo ausente. No conserves secretos, datos personales ni logs sensibles.
4. CLEANUP. Incluso tras fallo o señal, limpia solo procesos, grupos y contenedores propios. No cierres con huérfanos o fixtures contaminados.
5. Reproduce, corrige y revalida defectos. Registra por escenario artefacto vigente, quién aceptó o `ACCEPTANCE_PENDING` y limpieza verificada. Con evidencia guardada, decide `PROMOTE | REPLACE | RETIRE | DEFER` por garantía. Retira scripts efímeros al acabar el bloque. Conserva el harness y toda garantía crítica sin sustituto equivalente.
