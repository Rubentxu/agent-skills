# ¿Cómo elegir recursos y dirección de arte?

Ejecuta los comandos desde la raíz de la skill salvo indicación distinta.

**Meta:** entregar una experiencia web **ejecutable y memorable**, no una maqueta ni cuestionarios con medallas. Diseñar como un pequeño videojuego educativo: arte, escena, decisiones, feedback, progreso real y acceso para todos.

## Routing

1. Observa intención `create|improve|repair|polish|audit|catalog`, HTML real si existe, material objetivo, datos del usuario, navegador disponible y riesgos. **No asumir** que Atlas Quest es el stack de otras apps.
2. Lee [navigation](navigation.md) y [lens-registry](lens-registry.json); una lente `ready` por pregunta. El helper [affordances](../scripts/affordances.py) es puro y opcional.
3. Exige objetivo/actividad/evidencia mínimos, mediante [design-brief](../assets/design-brief.md) o brief de otra skill instalada. Si no existe, especifica uno pequeño y continúa.
4. Selecciona metáfora y lenguaje visual propio ([art direction](lenses/art-direction.md)); idea **wow** con interacción, no decoración. Diseña estados de actividad y transición antes de dibujar.
5. Construye una **vertical jugable**: inicio → acción → evaluación → feedback → nueva oportunidad → cierre/repetición. Separa contenido, `reducer` puro y efectos de DOM/sonido/almacenamiento.
6. Aporta una escena verdaderamente manipulable ([interactive-scene](lenses/interactive-scenes.md)): SVG, diagramas, mapa, simulador, timeline u objeto físico simplificado. Usa CSS y transiciones proporcionadas, no loops ornamentales permanentes.
7. Comprueba estados extremos, historial/progreso, permisos, accesibilidad, ausencia de red y experiencia móvil. Preserva datos y funciones existentes; `Reiniciar ronda` nunca borra progreso por accidente.
8. Revisa **visualmente en navegador y haciendo clic** ([visual-qa](lenses/visual-qa.md), [browser-acceptance](lenses/browser-acceptance.md)). Si no hay navegador, declarar `NOT_RUN`. Pruebas temporales selectivas; conservar solo regresiones críticas.
9. Entrega **HTML/ZIP real** o cambio real al proyecto, instrucciones y evidencia/limitaciones. Proponer release y merge solo tras autorización.
