# Política Adaptive Lean Delivery

Autoridad de planificación: delivery-first-testing. El objetivo es entregar dentro de un presupuesto, no completar una lista acumulativa de gates. Esta política prevalece sobre recomendaciones genéricas de suite amplia, nunca sobre garantías indispensables, permisos o reglas vigentes del proyecto.

## Elección antes de ejecutar

Hacer descubrimiento de solo lectura barato (políticas, dependencias, históricos, operaciones vivas, destino). Reutilizar primero instrucciones y autorización vigentes del usuario, objetivo, sesión o milestone: no necesitan repetirse con un formulario ni por cada test. Si falta una elección material, ofrecer opciones viables con estimación total (p50/p95 si existen, UNKNOWN si no), garantías obligatorias, comprobaciones adicionales, reserva, riesgos y alternativas. Pedir nueva decisión cuando cambie materialmente destino, garantías, autoridad o presupuesto. La autonomía para elegir método no amplía permisos; una auditoría de solo lectura no exige elegir un perfil de ejecución.

| Perfil | Validación / entrega total (min, objetivos no medidos) | Instrumentos candidatos según riesgo |
|---|---|---|
| V0 Smoke | 2 / 5 | build/sintaxis y smoke mínimo |
| V1 Basic | 5 / 10 | unitarios afectados e integración básica |
| V2 Agentic | 10 / 15 | contratos afectados y revisión focal si resuelven incertidumbre |
| V3 Assurance | 20 / 30 | integración ampliada, E2E críticos o revisión independiente según garantías |
| V4 Deep | 45 / 60 | controles profundos seleccionados por riesgo, nunca todos por reflejo |

Permitir ajustar ambos presupuestos y reserva; release es destino, no nivel V4. Los perfiles son límites de esfuerzo y profundidad disponibles, no listas acumulativas de pruebas o agentes. Goldfish, UAT y mutación se eligen por garantía, incertidumbre o política; no por el nombre del perfil. Elegir política de exceso deliver (cortar opcionales y entregar si suficiente) o ask; destinos alternativos autorizados expresamente; optimización disabled/suggest (por defecto)/auto-optional/campaign. No crear tareas por defecto. Un check de nivel superior solo entra si es indispensable o el usuario lo elige. Explicar incompatibilidades antes de empezar. No usar perfil para suprimir una obligación real.

## Ayuda al modelo

Mantener independientes el contrato de aceptación y la ayuda para resolverlo. Empezar con objetivo, garantías, evidencia disponible y presupuesto. Ofrecer recetas o ejemplos bajo demanda cuando haya errores observados (comandos inventados, pérdida de evidencia, relecturas o bloqueos repetidos), y reducirlos cuando dejen de aportar valor. La marca, tamaño o precio del modelo no prueba su autonomía para esta tarea. Un cambio de modelo o de nivel de ayuda no modifica garantías, permisos ni presupuesto total, y no obliga a cambiar de runtime.

## Composición

Usar verification-plan existente para inventario, selección por garantías y Evidence Relay. Derivar de él un plan adaptativo ligado al alcance y revisión/artefacto: REQUIRED para instrumentos obligatorios por política o necesarios para cubrir una garantía de destino; ASSURANCE para confianza adicional; ADVISORY para información; CAMPAIGN para auditorías separadas. Redundantes se excluyen antes de ejecutar demostrando equivalencia; obsoletos se proponen para retirar, no se borran sin autorización. REQUIRED no significa necesariamente full; si el proyecto exige un gate integral, no omitirlo: proponer cambio autorizado de política por garantías equivalentes antes del run. Nunca eliminar cobertura crítica, independencia exigida o prueba de consumidor para aparentar verde. Toda garantía requerida debe mapear a instrumentos REQUIRED y todo check obligatorio/independiente exigido debe estar en mandatoryCheckIds. Una comprobación opcional no es la única prueba de una garantía requerida.

Reutilizar resultados primarios vigentes, adoptar operaciones equivalentes; componer preparación/build por entradas y autoridad compatibles, separar oráculos realmente independientes. No convertir resultado parcial, cero tests, caché no trazable ni revisión agentica en evidencia funcional. No añadir regresiones permanentes sin garantía nueva no cubierta. No exigir full suite periódica si la política no la exige; proponer campaña elegible fuera del camino crítico, sin eliminar la red de seguridad de un selector no validado.

## Autorización

El host comprueba scopeDigest (identidad de proyecto, objetivo, generación, contrato, destino, política, revisión/artefacto y garantías) y aprobación real. Un plan refinado puede conservar autorización si no cambia ese alcance ni excede presupuesto. planDigest liga el conjunto de instrumentos exactos y sus observaciones. Ningún JSON, digest, recomendación o etiqueta concede permisos, PASS, merge o publicación. Registrar solo referencia compacta en tarea/checkpoint existente. Si no está disponible un host con cancelación y presupuesto efectivo, declarar limitación y ofrecer ejecución acotada manual; no afirmar cortocircuito garantizado.
