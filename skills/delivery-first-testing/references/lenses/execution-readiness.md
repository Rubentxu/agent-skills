# Preflight barato y anticipado

Antes de aprobar y lanzar trabajo caro, observar TODO el recorrido elegido, no ejecutar una segunda suite. Presupuestar preflight en el mismo reloj de entrega. Si una comprobación exige aprovisionamiento caro o cambios de estado, mostrar coste y pedir autorización primero. Reutilizar preflight mientras configuración, dependencias, destino y entorno sigan vigentes.

- Identidad Git real (incluido árbol sucio), versión de toolchain/wrapper, lockfiles, resolución y artefactos transitivos; confirmar no depender de una descarga o imagen no disponible al final.
- Configuración y perfiles, selectores no vacíos, dependientes inversos, datos/fixtures, puertos, redes, disco, servicios externos y health; comprobar credenciales por capacidad sin imprimirlas.
- Destino de distribución: producto, canales, coordenadas, permisos, versión disponible, staging, digest esperado, instalación/upgrade cuando aplica, recuperación y publicación. No crear ni publicar nada en preflight sin autorización.
- Observar operaciones vivas, locks, afinidad/cuota CPU, memoria disponible, cgroup y presión de recursos; reservar capacidad para la entrega. Históricos comparables por scope, runner, toolchain, caché y entorno. Separar espera/compilación/ejecución/limpieza; UNKNOWN no equivale a cero.
- Descubrir cancelación, timeout y eventos reales del runner y host. Si un gate monolítico no admite corte seguro, no prometer cancelación selectiva: proponer alternativa granular o límite de operación antes de empezar.
- Resultado READY/BLOCKED/UNKNOWN con referencia a observación, duración estimada por check, reserva para distribución y motivo causal. Bloqueo: arreglar barato, replanificar o continuar trabajo independiente autorizado. No consumir horas para descubrir al final un requisito conocido.
