# ¿Qué ocurre si falta configuración?

Ejecuta los comandos desde la raíz de la skill salvo indicación distinta.

## Reglas de defaults

1. **Fail-closed por omisión.** La ausencia de configuración deniega el acceso. Nunca al revés: "sin allowlist, permito lo que me pidan" es un default que concede.
2. **El valor declarado gana.** Cuando un request propone algo y una declaración lo autoriza, lo que se usa para el trabajo real es lo declarado.
3. **Sintaxis antes que configuración.** Una petición malformada se rechaza como malformada, sea cual sea la configuración. Al revés responde a una pregunta que no se ha hecho y filtra el estado del despliegue.
4. **La negación es observable antes del coste.** Un destino no declarado debe negarse antes de cualquier evaluación de política, cualquier toma de credencial y cualquier socket. Si el rechazo cuesta trabajo caro, el coste se paga en cada intento.
5. **Un no-op que devuelve éxito no es fail-closed.** Una función que devuelve `Ok` sin hacer nada satisface cualquier contrato que sólo compruebe el retorno. Pruébalo preguntando qué devuelve si todo lo demás falla.

## Qué produce esta skill

Una tabla con una fila por elemento declarado:

| elemento | declarado en | construido en | veredicto | severidad |
|---|---|---|---|---|

Y para cada `mapped-only` o `rule-only`, el sitio donde **debería** construirse. Eso último es la parte accionable: saber que un verbo está muerto no sirve de nada si no dices qué handler debería pedirlo.

## Referencia rápida

- `references/00-decision-tree.md` — cuándo aplicar esta auditoría
- `references/01-extracting-the-vocabulary.md` — extraer sin perder la variante que nadie usa
- `references/02-proving-reachability.md` — la intersección y cómo no engañarse
- `references/03-destination-binding.md` — el caso de las credenciales y los destinos
- `references/04-fail-closed-defaults.md` — cómo se diseña un default que niega
- `scripts/audit_gate_vocabulary.py` — extractor automático paravocabularios de tipo enum
- [`worked-example.md`](../worked-example.md) — tres verbos muertos de trece, y el agujero de destino que salió al revisar el release


## Procedencia inter-agente y Ghost Context

Separar intención humana verificada de política configurada y rutas realmente alcanzables en producción. Un comentario de agente no crea permisos ni vocabulario normativo. Reportar tanto permisos declarados sin constructor como cambios de política sin autoridad humana contrastable.

Si `backlog-agile-workflow` está disponible, enlazar IDs de tarea/decisión y su origen. Si no, conservar la incertidumbre sin crear otra autoridad.
