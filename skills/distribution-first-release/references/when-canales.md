# ¿Qué lente corresponde al canal?

## Lentes

| Señal | Lente |
|---|---|
| Qué módulos, JAR, SDK y binarios son realmente productos | [product-discovery](lenses/product-discovery.md) |
| Qué repositorio versionable necesita cada producto | [registry-contracts](lenses/registry-contracts.md) |
| Automatizar publicación con CI local sin duplicar gates | [publishing-pipelinek](lenses/publishing-pipelinek.md) |
| ZIP/JAR compilados en Git, checkout enorme | [git-hygiene](lenses/git-hygiene.md) |
| Molestan los `Source code (zip/tar.gz)` | [source-archive-boundary](lenses/source-archive-boundary.md) |
| Muchos assets/duplicados/SBOM mal ubicado | [asset-selection](lenses/asset-selection.md) |
| ZIP/paquete no instalable o con basura | [package-composition](lenses/package-composition.md) |
| No existe prueba de instalación/actualización | [consumer-verification](lenses/consumer-verification.md) |
| SHA, signatures, provenance y SBOM | [integrity-provenance](lenses/integrity-provenance.md) |
| Handoffs, logs, recibos y suites de sesión | [evidence-separation](lenses/evidence-separation.md) |
| Publicación/RC/falso verde de assets | [release-publication](lenses/release-publication.md) |
| Historial Git inflado | [history-remediation](lenses/history-remediation.md) |

[Fuentes contrastadas](community-sources.md) · [Autodescubrimiento](extend-lenses.md) · [Delegación opcional](related-skills.md) · [Evals](../tests/skill-evals.md)

**Salida mínima:** TODOS los productos con módulo/consumidor/coordenadas/versiones, canal primario y mirrors obligatorios, revisión/tag, allowlist por canal, SHA/digest, assets/registries remotos, instalación real, exclusiones de archive, gates PASS/FAIL/NOT_RUN, certificador y siguiente acción. Un helper no acredita publicación.


## Procedencia inter-agente y Ghost Context

Relacionar decisiones humanas sobre canales, productos y certificación con IDs Backlog/ADR y fuente verificable. Los handoffs no autorizan cambiar destinos, saltar gates ni publicar. Conservar trazabilidad de bytes, revisión y resultados del consumidor.

Si `backlog-agile-workflow` está disponible, enlazar IDs de tarea/decisión y su origen. Si no, conservar la incertidumbre sin crear otra autoridad.
