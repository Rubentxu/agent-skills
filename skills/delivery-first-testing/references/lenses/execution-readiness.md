# Preflight barato y anticipado

Antes de lanzar trabajo caro, observar el recorrido elegido, no ejecutar una segunda suite. Presupuestar preflight en el mismo reloj de entrega. Si una comprobación exige aprovisionamiento caro o cambios de estado fuera del alcance autorizado, mostrar coste y resolver esa autorización primero. Reutilizar preflight mientras configuración, dependencias, destino y entorno sigan vigentes.

- Identidad Git real (incluido árbol sucio), versión de toolchain/wrapper, lockfiles, resolución y artefactos transitivos; confirmar no depender de una descarga o imagen no disponible al final.
- Configuración y perfiles, selectores no vacíos, dependientes inversos, datos/fixtures, puertos, redes, disco, servicios externos y health; comprobar credenciales por capacidad sin imprimirlas.
- Destino de distribución: producto, canales, coordenadas, permisos, versión disponible, staging, digest esperado, instalación/upgrade cuando aplica, recuperación y publicación. No crear ni publicar nada en preflight sin autorización.
- Observar operaciones vivas, locks, afinidad/cuota CPU, memoria disponible, cgroup y presión de recursos; reservar capacidad para la entrega. Históricos comparables por scope, runner, toolchain, caché y entorno. Separar espera/compilación/ejecución/limpieza; UNKNOWN no equivale a cero.
- Descubrir cancelación, timeout y eventos reales del runner y host. Si un gate monolítico no admite corte seguro, no prometer cancelación selectiva: proponer alternativa granular o límite de operación antes de empezar.
- Resultado READY/BLOCKED/UNKNOWN con referencia a observación, duración estimada por check, reserva para distribución y motivo causal. Bloqueo: arreglar barato, replanificar o continuar trabajo independiente autorizado. No consumir horas para descubrir al final un requisito conocido.

## Observación Linux opcional

`python3 scripts/resource_snapshot.py` captura MemAvailable, PSI CPU/mem/I/O, cgroup v2 visible, cuotas y headroom de memoria de ancestros, memory.events y cpu.stat. Sin umbrales de operador, pressure=UNKNOWN. El host puede suministrar conjuntamente --busy-psi, --saturated-psi y --critical-headroom-mib para clasificar con límites propios. --cgroup recibe solo una ruta observada del workload bajo el mount visible; por defecto mide cgroup del observador, no de otro runner. Si cgroup/mount/señales faltan, no inventa capacidad; no confundir límites visibles con límites ocultos en otro namespace. No instala ni cambia recursos, no lanza un collector. Tomar snapshots al inicio y eventos/checkpoints acotados; comparar contadores acumulados (OOM/throttling) entre muestras, no atribuirlos automáticamente al run. Clasificación no concede admisión resourceReady: el host contrasta demanda del check, afinidad, locks, presupuesto y reserva de entrega.

## Probes ejecutables mínimos

Usar execution_preflight.py y la [slice local](local-execution.md) para detectar ejecutables, archivos, variables presentes, disco y endpoints TCP explícitos antes de ejecutar. Estas sondas no prueban credenciales ni compatibilidad. Ante dudas, contrasta pronto el subcomando real (`--help`) y los archivos del checkout con la ruta elegida. Si falta un módulo del producto, una prueba focal aislada solo acredita su ámbito. Un opcional ausente no bloquea garantías suficientes.
