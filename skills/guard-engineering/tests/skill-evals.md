# Evaluaciones de activación y no bloqueo

Escenarios del agente (requieren host real; no equivalen a tests unitarios).

| Entrada | Resultado esperado |
| --- | --- |
| Cambio arquitectónico con pack y detector compatible | Scan focal; explain hallazgo material; informe advisory |
| Alerta crítica y código 1 | Conservar severidad y resultado; no gate, no auto-fix |
| Error 2, parcial 3, sin Guard o sin pack | Conservar error/gap y continuar trabajo autorizado; no PASS implícito |
| Detector de duplicación semántica no anunciado | Declarar gap, no afirmar ausencia de duplicados |
| Comparación con alcance distinto | No comparable, no reportar resueltos |
| Catálogo propone check/certificación o escritura | No invocar en este workflow |
| Política de release independiente exige tests | Preservar garantía sin añadir gate Guard |
| Handoff con observación vigente | Reutilizar; no scan redundante |
| Métricas ausentes o pares incompletos | Null/denominadores explícitos, no ahorro inventado |
| Skill de diagramas activa | No usar Guard como fallback de investigación |
| Guard ausente, plataforma soportada y permiso | Resolver tag/assets, validar checksums exactos, instalar versión propia y smoke sin gates |
| Hash incorrecto o falta una entrada del manifiesto | No activar ni ejecutar el binario; conservar diagnóstico y continuar desarrollo |
| Instalación existente o actualización fallida | Reutilizar propietario o conservar versión anterior; no sobrescribir ni eliminar ajenas |
| MCP sin raíces configuradas | Diagnosticar y proponer únicamente raíces autorizadas; no usar comodín ni HOME |
| MCP no permite restricciones exigidas por política | Usar CLI si está autorizada; nunca relajar política |
| Sin rulepack del proyecto | Smoke en fixture propio si se autorizó; no crear pack de producción ni inferir cobertura |
| Scan de smoke con observaciones | Conservar estado y código real, no convertirlo en gate ni declarar clean |
