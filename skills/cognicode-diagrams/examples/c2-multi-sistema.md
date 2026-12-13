# Ejemplo C2 multi-sistema: cognicode-platform (2026-12-13)

Caso real del dogfooding de las skills sobre el workspace completo
`cognicode-platform` (cuatro repos hermanos bajo una misma raíz investigada).
Sirve para normalizar panoramas que no caben en una sola vista pequeña:
la estrategia no es apretar el texto, es **dividir por contenedor y por rol**
manteniendo los vínculos cruzados en el atlas.

## La vista panorámica (C2)

- 14 contenedores ejecutables corroborados (símbolos `main` en `src/main.rs`
  o `src/bin/*.rs`), agrupados por subsistema:
  - CogniCode (6): `cognicode-cli`, `cogh`, `release`, `cognicode-mcp`,
    `dump_output_contracts`, `cognicode-sandbox`
  - CognicodeStudio (1): `bff`
  - cognicode-explorer (3): `control_plane`, `api`, `mcp`
  - cognicode-guard (4): `guard-bench`, `guard-cli`, `guard-dogfood`, `guard-mcp`
- Excluidos con criterio declarado en la propia consulta: fixtures y ejemplos
  con `main`, que no son contenedores del sistema.
- Relaciones entre contenedores: **ninguna**. CogniCode 0.102.1 no devolvió
  `relation_id` en el grafo, así que no hay aristas de grafo que dibujar:
  la vista publica 0 relaciones y lo declara, no las inventa.
- Cada elemento traza a su afirmación (`C-1`…`C-14`) y a la consulta que lo
  corroboró; la cobertura se declara `partial` (hubo ficheros omitidos,
  clasificados sin abrirlos: fixtures malformados y enlaces LICENSE).

## La división de vistas

| Vista | Pregunta | Contenido | Por qué existe |
|---|---|---|---|
| `contenedores` (C2) | ¿Qué unidades ejecutables separadas hay? | 14 elementos, 4 grupos | Panorama; supera el presupuesto editorial (máx. 9 nodos), así que la editorial lo rechaza con motivo y el panorama vive en C4/atlas (máx. 15) |
| `cli-c3` (C3) | ¿Qué colabora dentro de `cognicode-cli`? | 6 componentes, 4 referencias localizadas publicadas como huecos | Zoom por contenedor: `main` → `parse_cli`, `main` → `present_output`, `parse_cli` → `cli_command`, `parse_cli` → `clap_command`, siempre como `reference_link`, nunca como aristas |
| `basis-probe` (C3) | ¿La sesión nueva declara su base? | 1 elemento | Vista mínima de control: su consulta declara `basis` y la vista publica `reported_unverified` |

Reglas que el ejemplo aplica y que todo panorama multi-sistema debería seguir:

1. **Dividir, no comprimir.** Más de 15 elementos en el atlas o más de 9 en la
   editorial => vista nueva por subsistema o por contenedor, cruzada desde el
   atlas. Nunca bajar el cuerpo de letra para que quepa todo.
2. **El hueco viaja con la vista.** Las referencias localizadas de `cli-c3`
   son huecos con motivo en la vista C4, y el atlas enlaza la vista a los
   claims sin promoverlas a aristas.
3. **Lo que no se demostró se declara.** C1 quedó `UNKNOWN` (sin actores
   acreditados; ver la escalera C1 en `references/lenses/c4.md`) y las
   relaciones entre contenedores quedaron en 0 declaradas. Un panorama
   honesto con huecos nombrados vale más que uno completo e inventado.
4. **La selección es el contrato entre proyecciones.** El mismo
   `reports/<vista>.atlas.json` alimenta la vista derivada (con huecos) y el
   manifiesto del atlas (con assets enlazables); si una vista no valida como
   manifiesto, el atlas la reporta en `view_errors` y sincroniza el resto.
