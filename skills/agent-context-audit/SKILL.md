---
name: agent-context-audit
description: "Audita el contexto de un harness: carga fija, skills, herramientas, memoria y compactación. Úsala cuando se agota la ventana, se repiten compactaciones o se quiere reducir contexto con mediciones comparables."
metadata:
  version: "1.0.0"
---

# Auditoría del presupuesto de contexto

Fija host, modelo, tarea y presupuesto. Separa carga fija, lectura bajo demanda, resultados de herramientas y compactación. Mide antes y después con el mismo caso. Distingue estimación de consumo observado. Trabaja en lectura salvo autorización, protege datos privados y conserva reversión. Descarta recortes que pierdan reglas o resultados.

Consulta solo lo que falte.

- [¿Dónde se pierde contexto?](references/01-diagnostico.md)
- [¿Cómo medir el proyecto en lectura?](references/when-inventario.md)
- [¿Qué recorte supera la comparación?](references/when-recorte.md)
- [¿Qué fuentes y unidades son comparables?](references/when-alcance.md)
