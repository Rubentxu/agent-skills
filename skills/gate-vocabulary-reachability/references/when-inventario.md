# ¿Qué valores tienen productor real?

## Procedimiento

### 1. Extraer el vocabulario declarado

Localiza la fuente única de verdad: el `enum`, el esquema, el catálogo, el fichero de reglas. No uses los `grep` sueltos como fuente; necesitas **la lista completa**, incluida la variante que nadie usa.

```bash
# el enum que mapea a nombres de motor
grep -n -A80 "fn action_name" src/policy.rs
# las reglas del motor
grep -n "permit\|forbid" src/policy.rs
```

Anota el total. El número importa: "3 de 13 verbos muertos" es un recibo; "hay verbos muertos" no lo es.

### 2. Enumerar los sitios de evaluación

**Este es el paso que encuentra el hallazgo.** Lista cada llamada al motor en código de producción —no en tests— y anota qué valor evalúa cada una.

```bash
grep -rn "\.authorize(\|evaluate(\|check(\|enforce(" src/ --include=*.rs | grep -v "/tests/"
```

Una tabla de dos columnas. En un proyecto real de autorización esta tabla suele tener entre 2 y 6 filas, frente a una lista de declarados que suele pasar de diez.

### 3. La intersección

Un elemento es **vivo** si aparece en la columna de la tabla. Todo lo demás es:

- **mapped-only**: sólo en el `match` que le da nombre. El motor lo soporta; nadie lo pide.
- **rule-only**: sólo en una regla de política. Una regla sobre un verbo que nadie construye no se puede disparar nunca.
- **test-only**: sólo en tests. Cobertura de algo que producción no hace.

Los tres son el mismo defecto con distinta gravedad, y la gravedad la decide el default.

### 4. El default decide la urgencia

Antes de calificar nada, responde: **¿qué pasa por defecto cuando este valor se pide?**

- Si el default **concede**, el elemento no es sólo decorativo: es un **falso control**. El operador cree que puede negar algo que no se puede negar. HIGH.
- Si el default **niega**, el elemento es inerte pero inofensivo. MEDIUM.
- Si el default es fail-closed y el elemento está en un camino que sí se ejecuta, es correcto. NONE.

### 5. Defaults: la segunda auditoría

Un default que concede convierte en vacua **toda** prueba negativa a través de esa puerta. Compruébalo:

- ¿El permiso por defecto concede? ¿La política por defecto permite? ¿El flag por defecto está on?
- Y la pregunta experimental: **borra la implementación y ejecuta la prueba.** Si sigue verde, la prueba no dependía de la puerta.

Un default que concede es un hallazgo por sí mismo, independiente de la puerta.

### 6. El caso del destino

Si el sistema presta un **recurso** a algo, y el *destino* de ese algo viene en el request, entonces el solicitante elige adónde va el recurso. Este caso merece su propia pasada porque la forma habitual de arreglarlo está incompleta.

**Peligro: un allowlist sobre la mitad del par.** Si el par es `(host, address)` y el allowlist comprueba `host`, el solicitante conserva el nombre declarado y cambia la dirección. El control pasa las pruebas y no cierra el agujero.

Regla: **la declaración ata el par completo, y el sistema usa el valor declarado —no el del request— para todo lo que sigue.** Si el nombre que se comprueba contra el certificado viene del request, el atado no existe.
