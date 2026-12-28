# Reutilización, código inactivo y obsolescencia

Busca implementaciones por símbolos, errores, comportamiento y llamadas. Compara significado, propietario y evolución. Dos fórmulas parecidas con políticas distintas pueden necesitar vidas separadas.

Antes de retirar algo comprueba exports, consumidores externos conocidos, registros, macros, reflexión, serialización, carga dinámica y configuraciones de compilación relevantes. Una búsqueda vacía solo identifica un candidato. Si falta evidencia, evita ampliar la ruta antigua y conserva compatibilidad.

Si existe sustituto, usa su contrato probado. Para migrar, cubre un consumidor antiguo y otro actual, migra llamadas internas y conserva un adaptador temporal cuando haga falta. Eliminar API pública o datos persistidos requiere autoridad compatible. Verifica los destinos afectados y documenta lo pendiente.
