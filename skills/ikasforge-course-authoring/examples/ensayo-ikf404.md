# Ensayo IKF-404: comprobación «jerga no presentada» (2026-12-22)

Ensayo ejecutado por el autor de la actualización de la guía, siguiendo solo la guía ya actualizada —no es la comprobación por una persona—. Pasada local sobre el texto, sin GPU, navegador ni modelo de lenguaje: `scripts/jerga_check.py` (solo biblioteca estándar) contra el [glosario-fixture](glosario-fixture-ikf404.json).

| Caso | Esperado (AC) | Evidencia observada | Veredicto |
|---|---|---|---|
| JERGA-REG-01 «SSE sin presentar»: primera mención desnuda en `L1-S1`, definición recién en `L1-S3` | Aviso con término, capítulo, segmento y sugerencia; la definición posterior no lo retira (AC#4, regresión AC#3) | Aviso `SSE · Lección 1 · Transporte de eventos · L1-S1`; el informe anota `definicion_posterior: L1-S3` y el aviso permanece | PASS |
| API definida en `L1-S1` («La API es la interfaz de programación…») y reusada en `L1-S2` | Sin aviso: definición anterior en la pieza (AC#5) | `API → DEFINIDO_EN_PIEZA` en Lección 1, ningún aviso | PASS |
| JWT usado sin definir en `L1-S2`, declarado prerrequisito de la lección | Sin aviso y clasificado asumido (AC#2, AC#5) | `JWT → ASUMIDO` en Lección 1, ningún aviso | PASS |
| `WS`/`WebSocket` solo dentro de `codigo_literal` en `L1-S2` | Sin aviso: el código literal no cuenta como mención (AC#5) | Lección 1: `sin_mencion_en_prosa: [WS]`, ningún aviso | PASS |
| CLI en su primera mención con explicación inmediata en la misma frase (ejemplo fijado) | Sin aviso: definición en la misma frase (AC#5) | `CLI → DEFINIDO_EN_PIEZA` en `L1-S3`, ningún aviso | PASS |
| Lección 2 relee API y CLI sin declarar prerrequisitos | Avisos en la primera mención de cada una: la lección siguiente arranca sin supuestos ocultos (AC#4) | Avisos `API · L2-S1` y `CLI · L2-S2` | PASS |
| Una persona comprueba que la explicación se entiende | Lectura en orden con respuestas escritas (AC#5) | Pendiente de una persona: procedimiento exacto en [validation](../references/validation.md), sección «Comprobación por una persona». El autor no se lo atribuye | NOT_RUN |

**Dónde se detuvo un agente sin esta comprobación:** al leer el fixture como texto plano, SSE «ya está definido en `L1-S3`» y el defecto de `L1-S1` se vuelve invisible; la pasada en orden lo conserva como aviso y nombra el caso JERGA-REG-01 para que no se «arregle» mirando atrás.

**Comandos repetibles** (desde `skills/ikasforge-course-authoring/`):

```bash
python3 scripts/jerga_check.py examples/glosario-fixture-ikf404.json  # sale 1: hay 3 avisos
python3 -m unittest discover -s tests  # 8 pruebas en verde
```

**Veredictos por criterio:** AC#1 PASS (la lente Ensayo nombra la comprobación «jerga no presentada» y su procedimiento en seis pasos); AC#2 PASS (el fixture distingue `DEFINIDO_EN_PIEZA` de `ASUMIDO` por término y lección); AC#3 PASS (JERGA-REG-01 «SSE sin presentar» nombrada en la propia lente como regresión permanente); AC#4 PASS (avisos con término/capítulo/segmento/sugerencia, sin retroactividad y con reinicio por lección); AC#5 PASS en la parte automática y NOT_RUN en la comprobación por una persona, que queda con su procedimiento exacto publicado y sin ejecutar por el autor.
