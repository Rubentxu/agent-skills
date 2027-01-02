# Decidir antes de delegar

Resuelve sobre el código observado los apartados que cambien una decisión. Sustituye «seguir buenas prácticas» por instrucciones que permitan detectar una solución incorrecta.

| Señal | Resolución a entregar |
|---|---|
| Dos términos para una entidad | Define término canónico, identidad, ciclo de vida, cardinalidad y traducción en cada frontera. Diferencia ausencia, vacío, desconocido y borrado. Aclara si tipos y nombres ya existen. |
| Primitivas intercambiables | Muestra firma, unidad, rango, constructor validado y errores. Ejemplo propuesto en Rust, FrameIndex y Millis distintos con conversión explícita mediante la base temporal del proyecto. Elige enum para estados mutuamente excluyentes. No dupliques tipos nominales existentes. |
| Mezcla de responsabilidades | SRP. Nombra la regla, su propietario y qué cambios deberían ocurrir por separado. Mueve la regla al propietario y deja traducción en el adaptador. Señala quién pasa a llamarlo y qué duplicado se retira. |
| Variantes reales | OCP y LSP. Describe la extensión y el comportamiento que todos los sustitutos deben preservar, incluidos errores y orden. Da un test común. Evita factorías para una sola variante hipotética. |
| Consumidor obligado a depender de operaciones ajenas | ISP y DIP. Expón solo las capacidades que consume. La aplicación define el contrato de efectos si necesita desacoplarse. Infraestructura lo implementa. No añadas un puerto si una función local ya aísla el cambio. |
| Dependencia implícita | Nombra los extremos, fuerza, distancia y número de afectados. Parámetros posicionales similares → campos con nombre. Algoritmo repetido → una regla con pruebas compartidas. Orden o timing → transición explícita y prueba de mensajes tardíos. No introduzcas esperas fijas. |
| Persistencia o concurrencia | Decide compatibilidad, lectura de versiones anteriores, repetición, conflicto, efectos parciales, recuperación y reversión. Incluye un fallo concreto y el estado que debe permanecer intacto. |
| Refactor de fichero grande | Enumera símbolos, destino por responsabilidad, visibilidad, dependencias permitidas, consumidores y orden de traslado. Empieza por caracterizar el contrato. Elimina la implementación sustituida tras migrar consumidores. Tamaño por sí solo no demuestra mejor diseño. |

Ejemplo de recomendación verificable. Si dos adaptadores interpretan por su cuenta una fecha sin zona, documenta qué zona autoriza el proyecto y ubica la conversión en un único propietario. Prueba el mismo instante desde ambos. Si la zona no está decidida, no la inventes.

Para rendimiento describe carga representativa, referencia comparable, métrica y límite acordado. Para seguridad indica actor, recursos, rechazo esperado y ausencia de efectos. Para SDK, CLI o MCP comprueba descubrimiento, llamada real, error y relectura. No supongas que una prueba interna cubre una superficie pública.
