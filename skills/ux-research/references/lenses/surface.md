# Elegir una superficie útil

Usa el host y las herramientas que ya estén disponibles. Comprueba la capacidad mediante una observación inocua, por ejemplo obtener el nombre y estado inicial de la vista. Una herramienta anunciada o un binario en PATH pueden no funcionar.

| Disponibilidad observada | Ruta |
|---|---|
| Navegador o escritorio interactivo autorizado | Control nativo del host o navegador ya configurado. Fija ventana, tamaño útil, entrada, idioma y datos iniciales si se conocen. |
| Proyecto local ya ejecutable | Usa el lanzador y entorno de pruebas previstos, con perfil temporal. Limita la preparación a arrancar y reconocer la app. No abras tests con la solución. Reutiliza el proceso vigente. |
| Prueba web autónoma en segundo plano | Para un sitio estático de confianza, descubre el [laboratorio aislado](background.md). Si se pide aislamiento y falta, declara el límite. Evita pasar al escritorio personal. |
| Control visual de precisión | Un proveedor visual existente puede elegir una acción corta. El host ejecuta y devuelve la pantalla. Comprueba el efecto antes de continuar. |
| Solo vídeo, captura o trazas | Analiza lo visible en el intervalo aportado. Identifica el origen real o desconocido y omite métricas imposibles. |
| Solo fuentes o sin acceso | Explica el límite, aporta una hipótesis si está fundada y pide únicamente la URL, montaje o evidencia que falte. Interacción NOT_RUN. |

Descubre capacidades por nombre y comportamiento. Playwright, CDP o Midscene pueden actuar como transporte si el host lo permite. Holo o UI-TARS pueden proponer acciones visuales. Dexter puede servir para gestos breves si cliente y servidor son operativos. Verifica por separado teclado, arrastre y plataforma. Ningún modelo confirma por sí mismo el éxito. Evita crear una infraestructura paralela o enviar imágenes a un proveedor externo sin permiso.

Si necesitas ayuda de instalación o un conector ejecutable en una web local, consulta [adaptadores](adapters.md). No conviertas una sesión de primer uso en una repetición dirigida.

Haz el primer recorrido en una sesión limpia o documento nuevo protegido del autoguardado del documento anterior. Si esto no es posible, observa sin editar y expón el límite. Antes de guardar comprueba destino, propiedad y posibilidad de crear una copia. Conserva los archivos pedidos y libera solo los recursos temporales propios. Continúa por [recorrido](journey.md).
