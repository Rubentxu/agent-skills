# Runner y oráculo del producto Hodei Boards

Esta skill **no duplica** el runner ni el oráculo: referencia los artefactos versionados del producto.

## Anclas del producto

- Runner: `compat/runner/run_compat.py`.
- Lock del oráculo: `compat/oracle.lock` — snapshot `MrLesk/Backlog.md` commit `236629be15381f6c3694026854d6e53441b2280c`, paquete `backlog.md` 1.57.4, digest de árbol `90aded65de7f48a820a8e004b7331cadf5101721ab661dc3890d3810527e054c`, ejecutable `lab/oracle-bin/backlog-oracle-236629be` (sha256 `16d9b07ee5fded4827002ba065d2638b85377c96bedfde58e3ed52bc02f7b62b`), Bun 1.3.13.
- Escenarios: `compat/scenarios/create-view-edit.json` y `compat/scenarios/par02-*.json`; fixtures asociados en `compat/fixtures/`.
- Evidencia por defecto de una ejecución: `compat/evidence/latest/<escenario>/` con `receipt.json`, `comparison.json` y capturas por paso. Usar `--output <dir>` para no ensuciar el árbol de trabajo.

## Comandos

```bash
cd <hodei-boards>
python3 compat/runner/run_compat.py oracle-selfcheck [--scenario compat/scenarios/<x>.json] [--output <dir>]
python3 compat/runner/run_compat.py self-test [--output <dir>]
python3 compat/runner/run_compat.py oracle-selfcheck --candidate-bin <ruta> [--output <dir>]
python3 compat/runner/run_compat.py compare --expected <evidence.json> --actual <evidence.json>
```

- Sin `--candidate-bin` ejecuta original-contra-original en copias independientes del fixture.
- Con `--candidate-bin` ejecuta el candidato sobre una copia fresca equivalente y compara los mismos canales; sirve para el binario Rust release de `hodei-boards` o para un mutante que altere una salida significativa.
- El runner comprueba commit/digest del escenario, digest de configuración del fixture y sha256 del oráculo; no descarga ni instala nada.

## Clasificación

| Estado | Cuándo | Tratamiento |
| --- | --- | --- |
| `PASS` | Evidencia comparada sin diferencias en los canales declarados | Acredita solo ese escenario/configuración |
| `FAIL` | Diferencias localizadas (`step[i:nombre].canal:Ln` o campo de fichero) | Corregir o mantener pendiente; nunca éxito |
| `BLOCKED` | Falta ejecutable, fixture o recurso | Registrar condición de desbloqueo |
| `NOT_RUN` | Ejecución omitida (`--skip-execution`) | No hacerlo pasar por `PASS` |
| `STALE` | Escenario o ejecutable difieren del lock | Reconciliar fijación antes de evaluar |

La autoprueba `self-test` demuestra los cinco estados y los mutantes de ID, orden, campo de fichero, stderr y código de salida. El runner vive en el producto y el producto debe poder ejecutarse sin esta skill instalada.
