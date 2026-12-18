# Lentes de ingeniería (intenciones, no capacidades prometidas)

Abrir solo la fila relacionada con la pregunta. Los detectores concretos se seleccionan desde el catálogo de Guard/CogniCode instalado; una ausencia se reporta como gap, no como hallazgo negativo. Para una revisión cualitativa complementaria, descubrir code-quality-evidence-review por nombre y salir del alcance estricto de diagramas si procede.

| Lente | Pregunta y evidencia | Precaución |
| --- | --- | --- |
| Architectural Drift | ¿Cambió una frontera, dependencia o relación respecto a intención aceptada/base? Comparar mismo alcance y perfil; separar nuevos huecos | Sin intención autorizada no hay infracción; sin comparabilidad no hay delta |
| Responsibility Intelligence | ¿Hay dos razones de cambio, ownership ambiguo o múltiples efectos en una unidad? Contrastar símbolos, colaboradores y contratos | Tamaño y número de métodos no demuestran SRP |
| Semantic Duplication | ¿Dos componentes resuelven la misma decisión del dominio? Comparar invariantes, entradas/salidas, consumidores y evolución | Similitud textual/estructural solo genera candidatos |
| Seam Intelligence | ¿El límite oculta complejidad, aísla efectos y permite sustituir implementación? Contrastar ambos lados del contrato y dependencias | No introducir interfaz por cuota; distinguir seams de simple separación de archivos |
| Connascence Mapping | ¿Qué deben conocer o cambiar juntos los componentes? Evidencia de nombre, tipo, significado, posición, algoritmo, ejecución, timing, valor o identidad | El grafo estático no demuestra timing/orden runtime; registrar grado, localidad y fuerza cualitativos |
| Smells y economía | ¿Un indicador de complejidad, acoplamiento o tamaño conduce a impacto demostrable? Medidas con ámbito, regla y lenguaje | No exigir umbrales universales ni elevar heurística a defecto |
| Evidence Flow | ¿Qué afirmación, consulta, fingerprint, versión y scope sustentan una recomendación? ¿Qué falta? | No mezclar fuentes ni convertir una alerta en test ejecutado |

Reconciliar una regla observada con la política/intención original, no con la preferencia del agente. Las capacidades no medidas (incluida duplicación semántica y análisis de seams si no existe detector) son trabajo de evolución del motor, no features ya implementadas en esta skill. Entregar una hipótesis contrastable, no un score global de salud.

## Composición opcional con Begira

La evidencia de Begira puede contextualizar asesoría arquitectónica; descubre `begira` bajo demanda. Correlación no prueba causalidad; Guard no bloquea ni crea tareas automáticamente.
