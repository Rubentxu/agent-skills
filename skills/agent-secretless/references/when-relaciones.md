# ¿Qué significan los modos, el sobre y sus relaciones?

ASV es la autoridad determinista. Esta skill **navega** el producto; no reimplementa vault, policy ni workflows.

> Entrada canónica: `asv agent discover --json`.

## Modos

| Modo | Cuándo | Referencia |
|---|---|---|
| `discover` | saber si ASV está disponible y qué puede hacer | [`references/01-discovery-hypermedia.md`](01-discovery-hypermedia.md) |
| `setup` | instalar/bootstrap, broker ausente, instalación legacy | [`references/02-install-setup.md`](02-install-setup.md) |
| `execute` | ejecutar trabajo protegido por ASV | [`references/03-execution.md`](03-execution.md), y sólo si hace falta `04-integrations.md` |
| `diagnose` | error, schema/protocol mismatch, estado degraded/blocked | [`references/06-diagnostics.md`](06-diagnostics.md) |
| `operator` | approvals/audit/metadata con intervención humana | [`references/05-approvals-audit.md`](05-approvals-audit.md) |

Si la intención es ambigua, empieza por `discover`. Carga `00-decision-tree.md` sólo al decidir el modo.

## El sobre que devuelve el runtime

Cada respuesta agent-facing es el mismo sobre. Estos son los ocho campos y
ninguno más; lo que no está aquí no viene del producto.

```text
schema            asv.agent/v1
product_version   versión del producto instalado
protocol_version  entero del protocolo de enlace
status            ok | blocked | degraded
data              carga útil de la respuesta
error             { code, message }, presente cuando status no es ok
links             relaciones que el runtime ofrece ahora
warnings          [{ code, message }], no bloquean
```

`data` lleva `broker`, `installation` y `capabilities` en discovery, y el
resultado de la operación cuando invocaste un `link`. El `result` de la
aplicación (`ok` o `refused`) lleva en su `data` las `entries` de una lista.

## Relaciones publicadas

El runtime publica trece y sólo trece. Si una no aparece en `links`, no existe
para ti en esta máquina.

| Rel | Para qué |
|---|---|
| `asv://rels/status` | estado del broker y de la instalación |
| `asv://rels/doctor` | salud de instalación y broker |
| `asv://rels/setup` | crear layout runtime, vault y servicio |
| `asv://rels/capabilities` | capacidades reales, no documentadas |
| `asv://rels/credentials/list` | metadatos de credenciales almacenadas |
| `asv://rels/session/run` | ejecutar un programa dentro de una sesión |
| `asv://rels/github/issue/read` | leer un issue con credencial prestada por el broker |
| `asv://rels/github/issue/create` | crear un issue con credencial prestada por el broker |
| `asv://rels/github/release/create` | crear un release con credencial prestada por el broker |
| `asv://rels/registry/manifest/read` | leer un manifiesto OCI |
| `asv://rels/registry/blob/read` | leer un blob por su digest |
| `asv://rels/registry/manifest/push` | subir un manifiesto OCI |
| `asv://rels/registry/blob/push` | subir un blob; el CLI calcula el digest |

Las tres de GitHub son el camino fuerte: el token nunca entra en un proceso que
tú controlas. El broker lo presta a una cabecera HTTP durante una petición y lo
devuelve, así que **no** debes sustituirlas por `gh` con `GITHUB_TOKEN` en el shell.

Las cuatro de registry hacen lo mismo, con una diferencia que no lo es. Al
**leer** un blob se verifica el `--digest` que se pasó, y la cabecera
`Docker-Content-Digest` que lo nombra se ignora en vez de creerse. Al **subir** no
se pasa `--digest`: lo calcula el CLI desde los bytes.

`--credential` es un **id del vault**, nunca el token. `asv credentials` imprime
los ids; ése es el valor que se pasa.

El producto declara más relaciones —PostgreSQL, firma SSH, approvals y audit—
pero **no las publica todavía**: aparecen como *withheld*. No las sigas ni las
simules con otro camino.
