# Responsabilidad, cohesión y SOLID

Identifica la decisión que puede cambiar y quién tiene autoridad para cambiarla. Compara los consumidores, efectos y dependencias de la unidad anfitriona y la nueva función.

- SRP. Si cambiar la política de negocio y cambiar el transporte exigen editar la misma rama, separa primero la decisión pura detrás de la interfaz actual.
- OCP. Ante una nueva variante, busca el registro o punto de extensión ya empleado. Una variante hipotética no justifica un framework.
- LSP. Comprueba resultados, precondiciones, errores y efectos en cada implementación afectada. Un método imposible de ejecutar es señal de contrato incorrecto.
- ISP. Si un consumidor necesita dos operaciones y simula otras treinta, reduce su dependencia a esas dos.
- DIP. Haz que el propietario de la regla reciba los datos o capacidades mínimas. Aísla acceso externo en el adaptador vigente.

En un fichero grande distingue código generado, pruebas, datos y producción. Mira qué símbolos cambian juntos y qué flujos se prueban de forma independiente. Extrae una responsabilidad completa con una entrada pequeña. Una fachada que reenvía todos los parámetros suele añadir coste. Preserva rutas públicas y deja el resto intacto.
