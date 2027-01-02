# ¿Cómo clasificar entregables y cambios?

**Misión:** identificar y publicar **todos los productos reales** (ejecutables, librerías, SDK, plugins, imágenes) en el **canal nativo de cada consumidor**; nunca confundir GitHub source ZIP con entrega. Optimizar los source archives sin ocultar el código de un repositorio público y reutilizar PipelineK local como autoridad CI.

## Ontología

- **Source tree**: código, tests y contratos permanentes, versionados en Git.
- **Product artifact**: distribución ejecutable, componente de librería o SDK instalable como dependencia por coordenadas, imagen OCI o plugin; nunca el `git archive`.
- **Product portfolio**: inventario completo de artefactos públicamente consumibles por módulo, no solo producto principal.
- **Distribution route**: canal específico y contrato de instalación (GitHub Releases, Maven Central/GitHub Packages/Nexus, GHCR, npm, PyPI, crates.io, etc.).
- **Registry publication**: artefacto + metadata + identidad versionable + prueba de resolución remota; publicar un ZIP no equivale a subir una librería a Maven.
- **Integrity artifact**: checksum, SBOM, firma, manifiesto o atestación exigidos por la autoridad del producto.
- **Internal evidence**: logs, handoffs, inventarios, XML, trazas y probes: conservar en su autoridad, no publicarlos como paquete del usuario.
- **Release asset**: archivo subido expresamente por el publicador; distinto del `Source code (zip/tar.gz)` creado automáticamente por GitHub.
- **Candidate**: bytes inmutables con revisión, versión, digest y estados de gates; `PUBLISHED` nunca significa `CERTIFIED`.
- **Lens**: pregunta especializada y playbook de decisión. **Affordance**: enlace `rel + href` local a una guía; no es un endpoint ni una acción ejecutada.

## Entrega adaptativa y certificación diferencial

Si delivery-first-testing está instalada, obtener su política autorizada de perfil, destino, reserva y presupuesto antes de build/gate. Release no implica una suite completa. Adoptar recibos vigentes y los mismos bytes, certificar únicamente garantías pendientes y comprobar consumo/publicación real. Ante corte opcional, reconciliar garantías obligatorias, candidato y autorización; continuar distribución si suficientes, declarando alcance limitado. Si faltan garantías indispensables, conservar candidato y ofrecer destino alternativo autorizado con su propio contrato. No reiniciar presupuesto ni ejecutar otra batería de oficio. Las propuestas de optimizar gates son elegibles y no bloquean la release.
