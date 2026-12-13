# Informe de asesoría

Una observación útil lleva: proyecto y revisión/dirty scope, versión de productor, pack/intent/perfil y digest si observado, regla, fingerprint si existe, ubicación o identidad, evidencia recuperable, cobertura/gaps, severidad original, clasificación (candidato, confirmado, descartado, pendiente), consecuencia y siguiente acción opcional. Para hechos confirmados, explicar el contraste. Si la fuente solo ofrece evidencia raw, conservar esa limitación. No crear identificadores que parezcan fingerprints del motor.

La comparación de base/candidato requiere misma identidad de proyecto, ámbito, regla/versión, perfil, cobertura y semántica; distinguir cambios de configuración. Un hallazgo solo se marca resuelto si una reobservación pertinente lo demuestra; una desaparición por archivo omitido es no comparable. No sumar alertas repetidas; usar fingerprint y scope observados.

Formato humano compacto: objetivo; cambios relevantes; hallazgos confirmados; candidatos y gaps; acciones sugeridas; coste observado. Cero observaciones no significa cero defectos. Enlazar diagramas de cognicode-diagrams solo si existen y corresponden a su ledger; las alertas no son aristas ni evidencia del diagrama. Mantener informes privados en el destino autorizado, preferir referencias frente a copiar raw. No crear tareas por cada alerta ni bloquear aceptación.

Si se decide actuar, el cambio sigue el workflow vigente con autorización, tests proporcionales y evidencia independiente. El asesor no modifica código o gates.
