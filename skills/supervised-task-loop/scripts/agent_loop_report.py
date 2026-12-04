#!/usr/bin/env python3 -I
"""Informe de una iteracion: atribucion, continuidad y evidencia externa de entrega.

La telemetria describe observaciones, no prescribe herramientas. read_ratio es una
distribucion de llamadas; no mide volumen de contexto, eficiencia ni calidad. Los
tokens de entrada requieren un esquema de usage explicitamente observado; los
contadores ausentes permanecen desconocidos. Ninguna metrica concede aceptacion.

CÓDIGOS DE SALIDA

    0  se produjo el informe
    1  mal uso
    2  no pude medir
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import hashlib
import os
import re
import subprocess
import sys

# Codigo de salida del veredicto (el vocabulario del workspace).
PASS, FAIL, BLOCKED, NOT_RUN = "PASS", "FAIL", "BLOCKED", "NOT_RUN"

# Extensiones que cuentan como codigo. Un cambio que solo toca .md no es una entrega.
CODIGO = {".kt", ".kts", ".java", ".ts", ".tsx", ".js", ".jsx", ".py", ".go", ".rs",
          ".sh", ".sql", ".yaml", ".yml", ".gradle", ".tf", ".rb", ".cs"}

# Heuristica de llamadas que leen codigo; no compara su volumen ni utilidad con Read.
# Logs, veredictos y estado del sistema quedan fuera de esta categoria diagnostica.
CODIGO_FICHERO = re.compile(
    r"\S+\.(kt|kts|java|ts|tsx|js|jsx|py|go|rs|sh|gradle|toml|ya?ml|json|xml|sql|tf|properties)\b",
    re.IGNORECASE,
)
LECTURA_BASH = re.compile(
    r"(^|\s|\||;|&&)(sed\s+-|cat\s+|head\s|tail\s|less\s|more\s|awk\s|grep\s+)",
    re.IGNORECASE,
)
# Un log o un veredicto no es codigo: leerlos es correcto.
NO_ES_CODIGO = re.compile(r"(/tmp/|\.log\b|\.verdict\b|\.out\b|\.err\b|/proc/|/sys/)", re.IGNORECASE)


def bash_que_lee_codigo(comando: str) -> bool:
    """True si el comando explora codigo con la shell en vez de con la herramienta Read."""
    if not LECTURA_BASH.search(comando):
        return False
    if not CODIGO_FICHERO.search(comando):
        return False
    return not NO_ES_CODIGO.search(comando)

# QUE ES UN SONDEO
#
# Se detecta la FORMA de una espera repetida, no su coste ni el volumen enviado al LLM.
# Un bucle interno silencioso no equivale a veinte consultas del modelo.
#
#   - un bucle (`until`, `while`, `for ... in`) que ademas espera (`sleep N`) -> sondeo;
#   - `watch` o `tail -f` -> sondeo (esperan y vuelven a mirar);
#   - un `sleep N` suelto -> NO es sondeo: es una pausa, y no repite nada;
#   - un `while read` de un pipe -> NO es sondeo: consume la entrada una vez;
#   - un `grep -c` sobre un log -> NO es sondeo: cuenta una vez.
#
# Las pausas sueltas se cuentan aparte (`sleep_calls`), para que una regresion visible —volver a
# lanzar cinco veces la misma medicion— siga viéndose sin ensuciar la guarda.
SONDEO_ESPERA = re.compile(r"(\bsleep\s+\d+)|(\btail\s+-f\b)|(\bwatch\b)", re.IGNORECASE)
SONDEO_BUCLE = re.compile(r"(^\s*|\|\s*|;\s*|&&?\s*|\(\s*)(until|while)\b", re.IGNORECASE)
SONDEO_FOR = re.compile(r"\bfor\b[^\n|;]*\bin\b", re.IGNORECASE)
# Una espera suelta: pausa de una vez, sin bucle.
PAUSA = re.compile(r"\bsleep\s+\d+", re.IGNORECASE)


def es_sondeo(comando: str) -> bool:
    """True si el comando parece esperar y volver a comprobar; no mide su salida."""
    if re.search(r"(\btail\s+-f\b)|(^\s*watch\s)", comando, re.IGNORECASE):
        return True
    if SONDEO_ESPERA.search(comando) and (SONDEO_BUCLE.search(comando) or SONDEO_FOR.search(comando)):
        return True
    return False


# --------------------------------------------------------------------------------------
# Utilidades
# --------------------------------------------------------------------------------------

def ahora_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def parsear_hora(texto: str | None) -> dt.datetime | None:
    if not texto:
        return None
    try:
        return dt.datetime.fromisoformat(texto.replace("Z", "+00:00"))
    except ValueError:
        return None


def ejecutar(argv: list[str], cwd: str | None = None) -> tuple[int, str]:
    """Ejecuta un comando y devuelve (codigo, salida). Nunca lanza excepcion."""
    try:
        hecho = subprocess.run(
            argv, cwd=cwd, capture_output=True, text=True, timeout=120, check=False
        )
    except (OSError, subprocess.SubprocessError):
        return 1, ""
    return hecho.returncode, hecho.stdout


def leer_json(ruta: str) -> dict:
    try:
        with open(ruta, encoding="utf-8", errors="replace") as flujo:
            datos = json.load(flujo)
    except (OSError, ValueError):
        return {}
    return datos if isinstance(datos, dict) else {}


# --------------------------------------------------------------------------------------
# El tablero: la unica autoridad. El progreso se ve en su diff.
# --------------------------------------------------------------------------------------

def estados_del_tabulario(documento: dict) -> dict[str, dict]:
    tareas = documento.get("tasks")
    if not isinstance(tareas, list):
        return {}
    estados: dict[str, dict] = {}
    for tarea in tareas:
        if not isinstance(tarea, dict):
            continue
        identificador = str(tarea.get("id", ""))
        if not identificador:
            continue
        estados[identificador] = {
            "id": identificador,
            "title": str(tarea.get("title", "")),
            "status": str(tarea.get("status", "")),
            "ac_completados": tarea.get("acceptanceCriteriaCompleted"),
            "ac_total": tarea.get("acceptanceCriteriaCount"),
            "dod_completados": tarea.get("definitionOfDoneCompleted"),
            "dod_total": tarea.get("definitionOfDoneCount"),
            "labels": tarea.get("labels") or [],
        }
    return estados


def diff_del_tabulario(antes: dict[str, dict], despues: dict[str, dict],
                       terminal: set[str]) -> dict:
    """Que cambio en el tablero: que tarea se abrio, que tarea se cerro, que avanzo."""
    abiertas: list[dict] = []
    cerradas: list[dict] = []
    movidas: list[dict] = []

    for identificador, ahora in despues.items():
        antes_del = antes.get(identificador)
        if antes_del is None:
            continue
        if antes_del["status"] == ahora["status"]:
            # La tarea no cambio de estado, pero puede haber avanzado en sus AC.
            if (antes_del.get("ac_completados") != ahora.get("ac_completados")
                    and ahora.get("ac_completados") is not None):
                movidas.append({
                    "id": identificador,
                    "title": ahora["title"],
                    "ac_antes": antes_del.get("ac_completados"),
                    "ac_despues": ahora.get("ac_completados"),
                    "ac_total": ahora.get("ac_total"),
                })
            continue
        movimiento = {
            "id": identificador,
            "title": ahora["title"],
            "de": antes_del["status"],
            "a": ahora["status"],
            "ac_completados": ahora.get("ac_completados"),
            "ac_total": ahora.get("ac_total"),
            "ac_total_antes": antes_del.get("ac_total"),
            "dod_completados": ahora.get("dod_completados"),
            "dod_total": ahora.get("dod_total"),
            "dod_total_antes": antes_del.get("dod_total"),
        }
        if ahora["status"] in terminal:
            cerradas.append(movimiento)
        else:
            abiertas.append(movimiento)

    return {
        "task_closed": cerradas[0] if cerradas else None,
        "task_started": abiertas[0] if abiertas else None,
        "tasks_closed": cerradas,
        "tasks_started": abiertas,
        "tasks_advanced": movidas,
    }


# --------------------------------------------------------------------------------------
# La sesion: lo que el agente hizo de verdad
# --------------------------------------------------------------------------------------

def transcript_de(proyecto: str, session_id: str) -> str:
    """Ruta del transcript de la sesion, o cadena vacia si no se encuentra."""
    if not session_id or not proyecto:
        return ""
    base = os.path.join(proyecto, session_id)
    if os.path.isfile(base + ".jsonl"):
        return base + ".jsonl"
    if os.path.isdir(base):
        principal = os.path.join(base, "main.jsonl")
        if os.path.isfile(principal):
            return principal
    return ""


USAGE_SCHEMAS = ("unknown", "anthropic-messages", "openai-responses", "openai-chat")


def medir_usage(uso: object, schema: str) -> tuple[int | None, int | None]:
    """Return request input and cached-read tokens under a declared provider contract.

    Anthropic's three counters are disjoint; OpenAI's input/prompt total already
    includes cached input. The caller declares the schema after observing the
    provider/adapter contract; field names or model names never select it.
    """
    if schema not in USAGE_SCHEMAS:
        raise ValueError("unsupported usage schema")
    if not isinstance(uso, dict):
        return None, None

    def contador(data: object, key: str) -> int | None:
        value = data.get(key) if isinstance(data, dict) else None
        return value if type(value) is int and 0 <= value < 2**53 else None

    cached = contador(uso, "cache_read_input_tokens")
    if schema == "unknown":
        return None, cached
    if schema == "anthropic-messages":
        counters = (contador(uso, "input_tokens"), cached,
                    contador(uso, "cache_creation_input_tokens"))
        # Missing cache counters are not evidence of zero cached input.
        return (sum(counters) if all(x is not None for x in counters) else None), cached

    key = "input_tokens" if schema == "openai-responses" else "prompt_tokens"
    total = contador(uso, key)
    cached = contador(uso.get(key + "_details"), "cached_tokens")
    if total is not None and cached is not None and cached > total:
        return None, None
    return total, cached


def medir_transcript(ruta: str, usage_schema: str = "unknown") -> dict:
    """Cuenta lo que la sesion leyo y sondeo. Devuelve {} si no hay transcript."""
    if usage_schema not in USAGE_SCHEMAS:
        raise ValueError("unsupported usage schema")
    if not ruta or not os.path.isfile(ruta):
        return {}

    herramientas = collections.Counter()
    bash_lectura = 0
    sondeos = 0
    pausas = 0
    subagentes = 0
    goldfish = False
    entrada_maxima = None
    cache_maxima = None
    entradas_observadas = 0
    filas_invalidas = 0
    turnos = 0

    try:
        with open(ruta, encoding="utf-8", errors="replace") as flujo:
            for linea in flujo:
                linea = linea.strip()
                if not linea:
                    continue
                try:
                    registro = json.loads(linea)
                except ValueError:
                    filas_invalidas += 1
                    continue
                if not isinstance(registro, dict):
                    filas_invalidas += 1
                    continue
                if registro.get("type") != "assistant":
                    continue
                turnos += 1
                mensaje = registro.get("message")
                if not isinstance(mensaje, dict):
                    continue
                entrada, cache = medir_usage(mensaje.get("usage"), usage_schema)
                if entrada is not None:
                    entradas_observadas += 1
                    entrada_maxima = entrada if entrada_maxima is None else max(entrada_maxima, entrada)
                if cache is not None:
                    cache_maxima = cache if cache_maxima is None else max(cache_maxima, cache)
                contenido = mensaje.get("content")
                if not isinstance(contenido, list):
                    continue
                for bloque in contenido:
                    if not isinstance(bloque, dict) or bloque.get("type") != "tool_use":
                        continue
                    nombre = str(bloque.get("name", ""))
                    herramientas[nombre] += 1
                    entrada = bloque.get("input") or {}
                    if nombre == "Bash":
                        comando = str(entrada.get("command", ""))
                        if bash_que_lee_codigo(comando):
                            bash_lectura += 1
                        if es_sondeo(comando):
                            sondeos += 1
                        if PAUSA.search(comando):
                            pausas += 1
                    elif nombre in ("Agent", "Task"):
                        subagentes += 1
                        if "goldfish" in json.dumps(entrada).lower():
                            goldfish = True
    except OSError:
        return {}

    lecturas = herramientas.get("Read", 0)
    bash_total = herramientas.get("Bash", 0)
    ratio = None
    if lecturas or bash_total:
        # Distribution of observed call categories, not an efficiency objective.
        divisor = lecturas + bash_lectura
        ratio = round(lecturas / divisor, 3) if divisor else None

    return {
        "transcript": ruta,
        "assistant_turns": turnos,
        "read_calls": lecturas,
        "bash_calls": bash_total,
        "bash_read_calls": bash_lectura,
        "read_ratio": ratio,
        "poll_calls": sondeos,
        "sleep_calls": pausas,
        "subagent_count": subagentes,
        "goldfish_review_done": goldfish,
        "input_tokens_max": entrada_maxima,
        "cache_read_input_tokens_max": cache_maxima,
        # Compatibility field, now an alias of observed request input rather than cache.
        "context_tokens_max": entrada_maxima,
        "usage_measurement": {
            "schema_version": 1,
            "usage_schema": usage_schema,
            "basis": "request-input-tokens",
            "status": ("UNKNOWN" if not entradas_observadas else
                       "PARTIAL" if filas_invalidas or entradas_observadas < turnos else "OBSERVED"),
            "assistant_records": turnos,
            "records_with_input_tokens": entradas_observadas,
            "invalid_rows": filas_invalidas,
        },
        "tools": dict(herramientas.most_common(12)),
    }


# --------------------------------------------------------------------------------------
# Git y GitHub: que toco la tarea y como se integro
# --------------------------------------------------------------------------------------

def repos_del_workspace(raiz: str) -> list[str]:
    """Los repos del workspace. Un worktree tiene .git como fichero, no como carpeta."""
    repos = []
    try:
        entradas = sorted(os.listdir(raiz))
    except OSError:
        return repos
    for entrada in entradas:
        ruta = os.path.join(raiz, entrada)
        if os.path.exists(os.path.join(ruta, ".git")):
            repos.append(ruta)
    return repos


def commits_de_la_sesion(repo: str, desde: dt.datetime | None) -> list[dict]:
    """Los commits que el agente creo durante la sesion."""
    if desde is None:
        return []
    marca = desde.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")
    codigo, salida = ejecutar(
        ["git", "-C", repo, "log", f"--since={marca}", "--pretty=format:%H\t%s", "--name-only"]
    )
    if codigo != 0:
        return []
    commits: list[dict] = []
    actual: dict | None = None
    for linea in salida.splitlines():
        if "\t" in linea and re.match(r"^[0-9a-f]{40}", linea):
            sha, _, asunto = linea.partition("\t")
            actual = {"sha": sha, "subject": asunto, "files": []}
            commits.append(actual)
        elif linea.strip() and actual is not None:
            actual["files"].append(linea.strip())
    return commits


def cambios_desde_ficheros(ficheros: list[str], commits: int, sha: str | None,
                           asuntos: list[str]) -> dict:
    """La forma de un cambio, sea venga de git o de GitHub."""
    cuenta: collections.Counter = collections.Counter(ficheros)
    total = len(ficheros)
    extensiones = collections.Counter(
        os.path.splitext(nombre)[1].lower() for nombre in cuenta
    )
    return {
        "commits": commits,
        "files_changed": len(cuenta),
        "files_touched": total,
        "by_ext": dict(extensiones.most_common(10)),
        "code_changed": any(extension in CODIGO for extension in extensiones),
        "only_docs": bool(extensiones) and not any(
            extension in CODIGO for extension in extensiones
        ),
        "sha": sha,
        "commit_subjects": asuntos[:5],
    }


def cambios_de_la_sesion(repo: str, desde: dt.datetime | None) -> dict:
    commits = commits_de_la_sesion(repo, desde)
    ficheros = [nombre for commit in commits for nombre in commit["files"]]
    return cambios_desde_ficheros(
        ficheros,
        len(commits),
        commits[0]["sha"] if commits else None,
        [c["subject"] for c in commits],
    )


def cambios_del_pr(repo: str, numero: int) -> dict:
    """Lo que toco un PR, segun GitHub.

    **Por que no basta con el clone local.** El agente fusiona por la API y el `main` local no
    se mueve: `git log --since` entonces no ve el merge y el informe dice "0 ficheros" de una
    entrega que existe. Y la rama puede estar ya borrada, que es justo lo que el prompt pide.
    El PR es el registro que sobrevive a las dos cosas.
    """
    codigo, salida = ejecutar(
        ["gh", "pr", "view", str(numero), "--json", "files,commits,mergeCommit"],
        cwd=repo,
    )
    if codigo != 0:
        return {}
    try:
        datos = json.loads(salida or "{}")
    except ValueError:
        return {}
    ficheros = [str(f.get("path", "")) for f in datos.get("files", []) if f.get("path")]
    if not ficheros:
        return {}
    commits = datos.get("commits") or []
    asunto = ""
    if commits and isinstance(commits[0], dict):
        asunto = str(commits[0].get("messageHeadline", ""))
    sha = (datos.get("mergeCommit") or {}).get("oid")
    return cambios_desde_ficheros(ficheros, len(commits), sha, [asunto] if asunto else [])


def prs_merged_desde(repo: str, desde: dt.datetime | None) -> list[dict]:
    """Los PR que se fusionaron en la ventana de la sesion.

    `gh` deduce el repositorio del cwd, asi que se ejecuta dentro del repo: asking por un
    repositorio que no es el suyo devuelve la lista de otro.
    """
    if desde is None:
        return []
    codigo, salida = ejecutar(
        ["gh", "pr", "list", "--state", "merged", "--limit", "30",
         "--json", "number,url,title,headRefName,mergedAt"],
        cwd=repo,
    )
    if codigo != 0:
        return []
    try:
        prs = json.loads(salida or "[]")
    except ValueError:
        return []
    dentro = []
    for pr in prs if isinstance(prs, list) else []:
        momento = parsear_hora(str(pr.get("mergedAt", "")))
        if momento is None:
            continue
        if momento >= desde.astimezone(dt.timezone.utc):
            dentro.append(pr)
    return dentro


def rama_limpia(repo: str, rama: str) -> bool:
    """La rama ya no existe ni en local ni en remoto."""
    if not rama:
        return False
    codigo, salida = ejecutar(["git", "-C", repo, "branch", "--list", rama])
    if codigo == 0 and salida.strip():
        return False
    codigo, salida = ejecutar(["git", "-C", repo, "ls-remote", "--heads", "origin", rama])
    if codigo == 0 and salida.strip():
        return False
    return True


def id_de_tarea_de_la_rama(rama: str, task_ids=()) -> str | None:
    """Attribute only an unambiguous, observed board ID."""
    matches = [tid for tid in task_ids if isinstance(tid, str) and tid
               and re.search(r"(?<![A-Za-z0-9])" + re.escape(tid) + r"(?![A-Za-z0-9])",
                             rama, re.IGNORECASE)]
    return matches[0] if len(matches) == 1 else None


# --------------------------------------------------------------------------------------
# Veredicto
# --------------------------------------------------------------------------------------

def estado_sesion(session: dict) -> str:
    if not isinstance(session, dict) or not session:
        return "MISSING_OR_INVALID"
    turns = session.get("num_turns")
    if type(turns) is int and turns == 0:
        return "STARTUP_FAILED" if session.get("is_error") is True else "NO_TURNS"
    if type(turns) is int and turns > 0 and isinstance(session.get("session_id"), str) and session["session_id"].strip() and type(session.get("is_error")) is bool:
        return "COMPLETED"
    return "INCOMPLETE"

def extracto_resultado(session: dict) -> str:
    result = session.get("result")
    if not isinstance(result, str):
        return ""
    # Best effort, not a general secret scanner. Never include stderr or tool arguments.
    result = re.sub(r"(?i)\b(bearer|basic)\s+\S+", r"\1 [REDACTED]", result)
    result = re.sub(r"(?i)\b(token|password|api[_-]?key|secret|authorization|credential)s?\s*[:=]\s*\S+", r"\1=[REDACTED]", result)
    result = re.sub(r"(?i)\b(?:sk-[A-Za-z0-9_-]+|gh[pousr]_[A-Za-z0-9]+|github_pat_[A-Za-z0-9_]+)", "[REDACTED]", result)
    result = re.sub(r"(?i)(https?://)[^/\s@]+@", r"\1[REDACTED]@", result)
    lines = [re.sub(r"[\x00-\x1f\x7f]", " ", x).strip() for x in result.splitlines() if x.strip()]
    # Do not copy the whole response to archived reports.
    return lines[-1][:240] if lines else ""

def diagnostico(session: dict, tablero: dict, handoff: dict, verdict: str, exit_code=None) -> dict:
    result = str(session.get("result") or "")
    low = result.lower()
    if exit_code in (124, 137):
        category, action = "DEADLINE_OR_SIGNAL", "RECONCILE_OPERATIONS"
    elif re.search(r"unrecognized_model|model_not_found|unknown model", low):
        category, action = "MODEL_UNAVAILABLE", "RECHECK_PROVIDER"
    elif re.search(r"not logged in|authentication_error|unauthorized|invalid.api.key", low):
        category, action = "AUTH_FAILED", "RECHECK_AUTH"
    elif estado_sesion(session) != "COMPLETED":
        category, action = "STARTUP_OR_INCOMPLETE", "RECONCILE_OPERATIONS"
    elif verdict == PASS:
        category, action = "DELIVERED", "CONTINUE"
    elif tablero.get("task_closed") and not handoff.get("updated"):
        category, action = "HANDOFF_MISSING", "RECOVER_HANDOFF"
    elif verdict == BLOCKED:
        category, action = "REPORTED_BLOCKER", "INVESTIGATE"
    else:
        category, action = "UNCLASSIFIED", "INSPECT_RESULT"
    return {"category": category, "nextAction": action, "lastResultLine": extracto_resultado(session),
            "confidence": "suspected" if category != "DELIVERED" else "observed",
            "sessionState": estado_sesion(session), "exitCode": exit_code,
            "retryAuthorized": False}

def decidir_sesion(session: dict, tablero: dict, handoff: dict,
                    sesion_arrancada: bool) -> tuple[str, str]:
    """(veredicto, razon). El veredicto usa el vocabulario cerrado del workspace."""
    if not sesion_arrancada:
        return NOT_RUN, "la sesion no llego a arrancar"

    error = bool(session.get("is_error"))
    resultado = str(session.get("result", "")) or ""
    hay_cierre = tablero.get("task_closed") is not None
    handoff_ok = bool(handoff.get("updated"))

    if not hay_cierre and re.search(r"\b(blocked|bloquead|no puedo|blocked)\b", resultado, re.I):
        return BLOCKED, "el agente declaro que no puede avanzar"
    if error:
        return FAIL, f"la sesion termino en error: {extracto_resultado(session)}"
    if hay_cierre and not handoff_ok:
        # La guarda: una tarea cerrada sin handoff es una entrega que la siguiente sesion
        # no puede continuar. Falla aunque el codigo este perfecto.
        return FAIL, "la tarea se cerro pero el handoff no se actualizo"
    if hay_cierre and handoff_ok:
        return PASS, "cierre observado y handoff actualizado; no acredita entrega"
    if not hay_cierre:
        return FAIL, "la sesion termino sin cerrar ninguna tarea" + (": " + extracto_resultado(session) if extracto_resultado(session) else "")
    return NOT_RUN, "no se pudo determinar el veredicto"


def snapshot_digest(value: dict) -> str:
    """Content pin for an observed JSON snapshot, not an authentication proof."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def evaluar_entrega(session, tablero, observation=None, before=None, after=None,
                    expected_task=None):
    """Fail closed on missing independent observations. This is not a test runner."""
    closed = tablero.get("tasks_closed")
    task = tablero.get("task_closed")
    if not isinstance(closed, list) or len(closed) != 1 or not isinstance(task, dict) or task != closed[0]:
        return FAIL, "se requiere exactamente un cierre atribuible"
    tid = task.get("id")
    if not tid or (expected_task and tid != expected_task):
        return FAIL, "identidad de tarea no coincide"
    ac = task.get("ac_total")
    completed = task.get("ac_completados")
    dod = task.get("dod_total")
    if type(ac) is not int or type(completed) is not int:
        return NOT_RUN, "faltan contadores AC observados"
    if ac <= 0 or completed != ac or task.get("ac_total_antes") != ac:
        return FAIL, "AC incompletos, vacios o alcance modificado"
    if dod is not None and (type(dod) is not int or dod < 0
                            or type(task.get("dod_completados")) is not int
                            or task["dod_completados"] != dod
                            or task.get("dod_total_antes") != dod):
        return FAIL, "DoD incompleto o modificado"
    if not isinstance(observation, dict) or not observation:
        return NOT_RUN, "falta observacion tecnica del verificador autorizado"
    if not isinstance(before, dict) or not isinstance(after, dict) or not session.get("session_id"):
        return NOT_RUN, "faltan snapshots o identidad de sesion"
    required = {"schemaVersion", "kind", "taskId", "sessionId", "beforeDigest",
                "afterDigest", "scope", "targetRef", "reviewerRef", "criteria",
                "definitionOfDoneCount", "target", "consumer"}
    if set(observation) != required or type(observation["schemaVersion"]) is not int or observation["schemaVersion"] != 1 or observation["kind"] != "delivery-observation":
        return FAIL, "contrato de observacion invalido"
    if (observation["taskId"] != tid or observation["sessionId"] != session["session_id"]
            or observation["beforeDigest"] != snapshot_digest(before)
            or observation["afterDigest"] != snapshot_digest(after)):
        return FAIL, "observacion de otra tarea, sesion o snapshot"
    scopes = {"research", "internal", "integration", "product-capability", "release"}
    def ref_ok(v):
        return isinstance(v, str) and bool(v.strip()) and len(v) <= 2048
    if (not isinstance(observation["scope"], str) or observation["scope"] not in scopes
            or not ref_ok(observation["targetRef"]) or not ref_ok(observation["reviewerRef"])):
        return FAIL, "alcance, destino o procedencia no identificados"
    count = observation["definitionOfDoneCount"]
    if type(count) is not int or count < 0 or count > 256 or (dod is not None and count != dod) or ac > 256:
        return FAIL, "inventario DoD/AC incompatible"
    criteria = observation["criteria"]
    ids = {f"AC:{i}" for i in range(1, ac + 1)} | {f"DOD:{i}" for i in range(1, count + 1)}
    if not isinstance(criteria, dict) or set(criteria) != ids:
        return FAIL, "evidencia no cubre exactamente AC y DoD"
    checks = list(criteria.values()) + [observation["target"]]
    consumer = observation["consumer"]
    if observation["scope"] in {"product-capability", "release"}:
        checks.append(consumer)
    elif consumer is not None:
        checks.append(consumer)
    states = []
    for check in checks:
        if not isinstance(check, dict) or set(check) != {"status", "evidenceRefs"}:
            return FAIL, "observacion de garantia invalida"
        state, refs = check["status"], check["evidenceRefs"]
        if (not isinstance(state, str) or state not in {PASS, FAIL, BLOCKED, NOT_RUN}
                or not isinstance(refs, list) or len(refs) > 64
                or not all(ref_ok(r) for r in refs)):
            return FAIL, "resultado o referencias invalidos"
        if state in {PASS, FAIL, BLOCKED} and not refs:
            return NOT_RUN, "garantia sin referencia de evidencia"
        states.append(state)
    for status in (FAIL, BLOCKED, NOT_RUN):
        if status in states:
            return status, "garantia de entrega no satisfecha: " + status
    return PASS, "observaciones de entrega completas; autenticidad y alcance a cargo del verificador"


def decidir_veredicto(session: dict, tablero: dict, handoff: dict, sesion_arrancada: bool,
                       observation=None, before=None, after=None, expected_task=None):
    operational, reason = decidir_sesion(session, tablero, handoff, sesion_arrancada)
    if operational != PASS:
        return operational, reason
    return evaluar_entrega(session, tablero, observation, before, after, expected_task)


# --------------------------------------------------------------------------------------
# Informe
# --------------------------------------------------------------------------------------

def elegir_pr_de_la_tarea(prs: list[dict], id_tarea: str | None) -> dict | None:
    """El PR de la iteracion: el de la tarea que el tablero dice que se cerro.

    En la ventana puede haber otros PR fusionados —otra sesion trabajando en paralelo en el
    mismo repo—, y el que se reporta y el que se miden tienen que ser el mismo.
    """
    if not id_tarea:
        return None
    candidatos = [p for p in prs if p.get("task_id") == id_tarea]
    if not candidatos:
        return None
    return max(candidatos, key=lambda p: str(p.get("mergedAt") or ""))


def attributed_board(board, expected):
    """Separate unrelated board changes from this task. No task identity guessed."""
    if not expected:
        return board
    scoped = dict(board)
    for plural,singular in (("tasks_closed","task_closed"),("tasks_started","task_started"),("tasks_advanced",None)):
        rows = board.get(plural, [])
        scoped[plural] = [row for row in rows if row.get("id") == expected]
        if singular:
            scoped[singular] = next(iter(scoped[plural]), None)
    return scoped


def construir(args) -> dict:
    before_snapshot = leer_json(args.before)
    after_snapshot = leer_json(args.after)
    antes = estados_del_tabulario(before_snapshot)
    despues = estados_del_tabulario(after_snapshot)
    terminal = set(args.terminal_status or ["Done"])
    all_changes = diff_del_tabulario(antes, despues, terminal)
    expected = getattr(args, "expected_task", None)
    tablero = attributed_board(all_changes, expected)

    session = leer_json(args.session)
    sesion_arrancada = estado_sesion(session) == "COMPLETED"

    desde = parsear_hora(session.get("startedAt")) or parsear_hora(args.since)

    # Handoff: se compara la marca de tiempo del documento antes y despues de la sesion.
    handoff = {"id": args.handoff_id, "path": args.handoff_path,
               "updated": bool(args.handoff_after and args.handoff_after != args.handoff_before)}

    # Git y GitHub.
    repos = [args.repo] if args.repo else repos_del_workspace(args.workspace)
    cambios_por_repo: dict[str, dict] = {}
    prs: list[dict] = []
    for repo in repos:
        if not os.path.exists(os.path.join(repo, ".git")):
            continue
        cambio = cambios_de_la_sesion(repo, desde)
        if cambio["files_changed"] or cambio["commits"]:
            cambios_por_repo[os.path.basename(repo)] = cambio
        for pr in prs_merged_desde(repo, desde):
            enriched = dict(pr)
            enriched["repo"] = os.path.basename(repo)
            enriched["ruta"] = repo
            enriched["task_id"] = id_de_tarea_de_la_rama(str(pr.get("headRefName", "")), set(antes) | set(despues))
            enriched["branch_cleaned"] = rama_limpia(repo, str(pr.get("headRefName", "")))
            prs.append(enriched)

    # El PR de la iteracion lo fija la TAREA que el tablero dice que se cerro: su rama lleva
    # su id. En la ventana puede haber otros PR fusionados —de otra sesion que trabaja en
    # paralelo en el mismo repo—, y esos no son de esta iteracion.
    id_tarea = (tablero.get("task_closed") or {}).get("id")
    pr_de_la_tarea = elegir_pr_de_la_tarea(prs, id_tarea)
    pr_principal = pr_de_la_tarea

    # El PR manda sobre el clone local: el agente fusiona por la API y el `main` local no se
    # mueve, asi que el diff del arbol puede decir "0 ficheros" de una entrega que existe.
    # Y manda el PR de la tarea: el de otro, contaria ficheros que no son de esta entrega.
    if pr_principal is not None:
        cambio_pr = cambios_del_pr(str(pr_principal.get("ruta", "")),
                                   int(pr_principal.get("number") or 0))
        if cambio_pr.get("files_changed"):
            cambios_por_repo[str(pr_principal.get("repo"))] = cambio_pr

    todos_los_cambios = list(cambios_por_repo.values())
    cambios = {
        "repos": cambios_por_repo,
        "files_changed": sum(c["files_changed"] for c in todos_los_cambios),
        "commits": sum(c["commits"] for c in todos_los_cambios),
        "code_changed": any(c["code_changed"] for c in todos_los_cambios),
        "only_docs": bool(todos_los_cambios) and all(c["only_docs"] for c in todos_los_cambios),
    }

    if pr_principal is not None:
        pr = {
            "url": pr_principal.get("url"),
            "number": pr_principal.get("number"),
            "title": pr_principal.get("title"),
            "repo": pr_principal.get("repo"),
            "task_id": pr_principal.get("task_id"),
            "merged": True,
            "branch_cleaned": pr_principal.get("branch_cleaned"),
            # `count` son los PR fusionados en la ventana, que pueden incluir los de otra
            # sesion trabajando en paralelo en el mismo repo: por eso va separado del PR de
            # la tarea, que es el que manda.
            "count": len(prs),
            "prs_en_la_ventana": [
                {"number": p.get("number"), "task_id": p.get("task_id"),
                 "merged_at": p.get("mergedAt")}
                for p in prs
            ],
            "es_el_de_la_tarea": pr_de_la_tarea is not None,
        }
    else:
        pr = {"url": None, "merged": False, "branch_cleaned": None, "count": 0,
              "prs_en_la_ventana": [], "es_el_de_la_tarea": False}

    uso = session.get("usage") or {}
    subagentes = session.get("subagent_stats") or {}
    sesion = {
        "session_id": session.get("session_id"),
        "is_error": bool(session.get("is_error")),
        "result": extracto_resultado(session),
        "state": estado_sesion(session),
        "duration_s": session.get("duration_ms", 0) / 1000 if session.get("duration_ms") else None,
        "duration_api_s": session.get("duration_api_ms", 0) / 1000
        if session.get("duration_api_ms") else None,
        "num_turns": session.get("num_turns"),
        "total_cost_usd": session.get("total_cost_usd"),
        "tokens_in": uso.get("input_tokens"),
        "tokens_out": uso.get("output_tokens"),
        "tokens_cache_read": uso.get("cache_read_input_tokens"),
        "tokens_cache_create": uso.get("cache_creation_input_tokens"),
        "subagents_spawned": subagentes.get("spawned"),
        "subagents_completed": subagentes.get("completed"),
        "subagents_failed": subagentes.get("failed"),
        "modelos": sorted((session.get("modelUsage") or {}).keys()),
    }

    transcript = medir_transcript(
        transcript_de(args.project_dir, str(session.get("session_id") or "")),
        getattr(args, "usage_schema", "unknown"),
    )

    expected = getattr(args, "expected_task", None)
    observation_path = getattr(args, "delivery_observation", None)
    observation = leer_json(observation_path) if observation_path else None
    session_verdict, session_reason = decidir_sesion(session, tablero, handoff, sesion_arrancada)
    veredicto, razon = decidir_veredicto(session, tablero, handoff, sesion_arrancada,
                                        observation, before_snapshot, after_snapshot, expected)
    if getattr(args, "exit_code", None) not in (None, 0):
        session_verdict = veredicto = FAIL
        session_reason = razon = "proceso de sesion termino con codigo no cero"
    informe = {
        "kind": "agent-loop-report",
        "expectedTask": expected,
        "schema_version": 2,
        "sessionVerdict": session_verdict,
        "sessionReason": session_reason,
        "deliveryObservationDigest": snapshot_digest(observation) if observation else None,
        "deliveryAuthority": "external-observation-not-authenticated",
        "generated_at": ahora_iso(),
        "iteration": args.iteration,
        "verdict": veredicto,
        "reason": razon,
        "diagnostic": diagnostico(session, tablero, handoff, veredicto, getattr(args, "exit_code", None)),
        "board": tablero,
        "concurrentBoard": {"unattributedClosures": len(all_changes["tasks_closed"])-len(tablero["tasks_closed"]),
                            "identityPinned": bool(expected)},
        "session": sesion,
        "transcript": transcript,
        "changes": cambios,
        "pr": pr,
        "handoff": handoff,
        "regression_guard": {
            "read_ratio": transcript.get("read_ratio"),
            "read_ratio_linea_base": 0.038,
            "poll_calls": transcript.get("poll_calls"),
            "poll_calls_linea_base": 131,
            "sleep_calls": transcript.get("sleep_calls"),
            "diagnostic_only": True,
            "nota": "read_ratio es Read/(Read+Bash-que-lee): describe herramientas, no eficiencia. "
                    "Las lineas base historicas no son umbrales de aceptacion ni objetivos universales. "
                    "poll_calls detecta patrones de espera repetida; no mide por si solo coste o "
                    "contexto generado. Comparar entrega aceptada, tiempo y consumo observados.",
        },
    }
    return informe


def self_test() -> int:
    import tempfile

    fallos = 0

    def comprobar(nombre: str, condicion: bool) -> None:
        nonlocal fallos
        if not condicion:
            print(f"agent-loop-report: no-certificado — {nombre}", file=sys.stderr)
            fallos += 1

    with tempfile.TemporaryDirectory() as directorio:
        antes = os.path.join(directorio, "antes.json")
        despues = os.path.join(directorio, "despues.json")
        session = os.path.join(directorio, "session.json")

        with open(antes, "w", encoding="utf-8") as flujo:
            json.dump({"schemaVersion": 1, "kind": "task-list", "tasks": [
                {"id": "PKH-100", "title": "T", "status": "To Do",
                 "acceptanceCriteriaCompleted": 0, "acceptanceCriteriaCount": 3},
            ]}, flujo)
        with open(despues, "w", encoding="utf-8") as flujo:
            json.dump({"schemaVersion": 1, "kind": "task-list", "tasks": [
                {"id": "PKH-100", "title": "T", "status": "Done",
                 "acceptanceCriteriaCompleted": 3, "acceptanceCriteriaCount": 3},
            ]}, flujo)
        with open(session, "w", encoding="utf-8") as flujo:
            json.dump({"session_id": "abc", "is_error": False, "result": "hecho",
                       "duration_ms": 1000, "num_turns": 5,
                       "usage": {"input_tokens": 10, "output_tokens": 20}}, flujo)

        # 1. Una tarea que pasa a terminal se ve como cerrada.
        estados_antes = estados_del_tabulario(leer_json(antes))
        estados_despues = estados_del_tabulario(leer_json(despues))
        diff = diff_del_tabulario(estados_antes, estados_despues, {"Done"})
        comprobar("una tarea que llega a Done se ve cerrada",
                  diff["task_closed"] is not None and diff["task_closed"]["id"] == "PKH-100")
        comprobar("una tarea que llega a Done no se ve como abierta",
                  diff["task_started"] is None)

        # 2. Sin handoff, una tarea cerrada FALLA. Es la guarda de la prueba negativa.
        veredicto, _ = decidir_veredicto(leer_json(session), diff, {"updated": False}, True)
        comprobar("tarea cerrada sin handoff da FAIL", veredicto == FAIL)

        # 3. Un cierre administrativo no acredita entrega.
        veredicto, _ = decidir_veredicto(leer_json(session), diff, {"updated": True}, True)
        comprobar("tarea cerrada con handoff sin evidencia da NOT_RUN", veredicto == NOT_RUN)
        comprobar("la sesion se mide por separado", decidir_sesion(leer_json(session), diff, {"updated": True}, True)[0] == PASS)

        # 4. Una sesion que no arranco es NOT_RUN, no un verde.
        veredicto, _ = decidir_veredicto({}, diff, {"updated": True}, False)
        comprobar("una sesion que no arranco da NOT_RUN", veredicto == NOT_RUN)

        # 5. El id de la tarea se saca de la rama.
        comprobar("pkh-123-en-la-rama da PKH-123",
                  id_de_tarea_de_la_rama("feat/pkh-123-algo", ["PKH-123"]) == "PKH-123")
        comprobar("una rama sin id no inventa una tarea",
                  id_de_tarea_de_la_rama("feat/algo") is None)

        # 6. La metrica de lectura distingue explorar codigo de leer un log propio.
        comprobar("explorar un fuente con sed es leer codigo por la shell",
                  bash_que_lee_codigo("sed -n 1,60p Foo.kt"))
        comprobar("leer el log de la propia prueba no es falta de disciplina",
                  not bash_que_lee_codigo("cat /tmp/pkh060-scoped.log"))
        comprobar("leer el veredicto no es falta de disciplina",
                  not bash_que_lee_codigo("cat /tmp/pkh060.verdict"))
        comprobar("un comando que no lee nada no es lectura",
                  not bash_que_lee_codigo("git status --short"))

        # 7. El sondeo se distingue de la pausa: solo el bucle que vuelve a comprobar quema
        #    el contexto, y la guarda tiene que verlo sin dejar que el ruido la tape.
        comprobar("un bucle que espera y vuelve a comprobar es sondeo",
                  es_sondeo("until [ -f /tmp/v ]; do sleep 5; done"))
        comprobar("un bucle until con espera dentro es sondeo",
                  es_sondeo("until grep -q FIN log; do sleep 10; done"))
        comprobar("un bucle for que espera es sondeo",
                  es_sondeo("for i in $(seq 1 10); do sleep 2; done"))
        comprobar("watch es sondeo",
                  es_sondeo("watch -n 5 kubectl get pods"))
        comprobar("tail -f es sondeo",
                  es_sondeo("tail -f /tmp/build.log"))
        comprobar("un sleep suelto NO es sondeo",
                  not es_sondeo("sleep 1; echo lanzado"))
        comprobar("un sleep tras lanzar en background NO es sondeo",
                  not es_sondeo("setsid bash -c 'go' >/dev/null 2>&1 & disown; sleep 1; echo lanzado"))
        comprobar("un while read de un pipe NO es sondeo",
                  not es_sondeo("git status --short | while read f; do echo \"$f\"; done"))
        comprobar("un grep -c cuenta una vez y NO es sondeo",
                  not es_sondeo("grep -c FAIL /tmp/log"))
        comprobar("una pausa suelta se cuenta aparte",
                  PAUSA.search("sleep 1") is not None and not es_sondeo("sleep 1"))

        # 8. El PR que se reporta es el de la tarea cerrada, no otro de la ventana.
        ventana = [
            {"number": 524, "task_id": "PKH-125", "mergedAt": "2026-11-18T16:32:36Z"},
            {"number": 527, "task_id": "PKH-061", "mergedAt": "2026-11-18T17:41:14Z"},
            {"number": 528, "task_id": "PKH-061", "mergedAt": "2026-11-18T17:50:00Z"},
        ]
        elegido = elegir_pr_de_la_tarea(ventana, "PKH-061")
        comprobar("el PR reportado es el de la tarea cerrada",
                  elegido is not None and elegido["number"] == 528)
        comprobar("sin id de tarea no se inventa un PR de la tarea",
                  elegir_pr_de_la_tarea(ventana, None) is None)
        comprobar("una tarea sin PR propio no roba el de otra",
                  elegir_pr_de_la_tarea(ventana, "PKH-999") is None)

    if fallos:
        exit(3)
    print("agent-loop-report: certificado — mide el diff del tablero, el transcript y el PR, "
          "y falla una entrega que no deja handoff.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Informe de una iteracion del bucle Ralph.",
    )
    parser.add_argument("--before", required=False, help="task list --json antes de la sesion")
    parser.add_argument("--after", required=False, help="task list --json despues de la sesion")
    parser.add_argument("--session", required=False, help="session.json de claude -p")
    parser.add_argument("--project-dir", default="", help="~/.claude/projects/<proyecto>")
    parser.add_argument("--usage-schema", choices=USAGE_SCHEMAS, default="unknown",
                        help="contrato observado de usage; unknown conserva contexto desconocido")
    parser.add_argument("--workspace", default="", help="raiz del workspace, para buscar repos")
    parser.add_argument("--repo", default="", help="un solo repo, en vez de buscarlos")
    parser.add_argument("--handoff-id", default="")
    parser.add_argument("--handoff-path", default="")
    parser.add_argument("--handoff-before", default="")
    parser.add_argument("--handoff-after", default="")
    parser.add_argument("--terminal-status", action="append", default=[],
                        help="estado terminal del tablero (repetible)")
    parser.add_argument("--since", default="", help="ISO8601: inicio de la sesion")
    parser.add_argument("--iteration", default="", help="numero de iteracion")
    parser.add_argument("--exit-code", type=int, default=None)
    parser.add_argument("--expected-task", default=None)
    parser.add_argument("--delivery-observation", default=None, help="observacion externa autorizada, no salida del worker")
    parser.add_argument("--out", default="", help="fichero de salida JSON")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        return self_test()

    if not args.before or not args.after:
        print("ERROR: hacen falta --before y --after.", file=sys.stderr)
        return 1

    informe = construir(args)
    texto = json.dumps(informe, indent=2, ensure_ascii=False)

    if args.out:
        try:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as flujo:
                flujo.write(texto + "\n")
        except OSError as error:
            print(f"ERROR: no pude escribir el informe: {error}", file=sys.stderr)
            return 2

    print(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
