---
name: gate-vocabulary-reachability
description: "Audita acciones, roles, permisos, destinos y errores de una política de autorización. Detecta reglas inalcanzables en producción y defaults que conceden acceso."
metadata:
  version: "1.0.0"
---

# Alcanzabilidad del vocabulario de una puerta

Cruza cada valor declarado con los productores alcanzables en producción y comprueba también el sentido inverso. Separa tests, configuración y rutas reales.

Identifica quién debería construir cada valor muerto. Verifica denegación por defecto y errores. Solo pruebas autorizadas en entornos desechables, sin efectos destructivos. Registra evidencia, incertidumbre y corrección por hallazgo.

Consulta solo lo que falte.

- [¿Qué valores tienen productor real?](references/when-inventario.md)
- [¿Qué ocurre si falta configuración?](references/when-defaults.md)
- [¿Qué produce el sistema fuera del vocabulario?](references/when-inversa.md)
- [¿Cómo documentar un caso?](worked-example.md)
