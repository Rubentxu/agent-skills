"""Preserve observations and separate lab checks from product judgements."""
from hashlib import sha256
import json

from ux_lab import write_json


def validate_frame(folder, frame, index):
    name = f"frame-{index:03d}.png"
    if (frame["file"] != name or
            sha256((folder / name).read_bytes()).hexdigest() != frame["sha256"]):
        raise ValueError("evidence_mismatch")


def interaction(folder, result, gesture):
    events = result["events"]
    validate_frame(folder, result["initial"], 0)
    for i, event in enumerate(events, 1):
        validate_frame(folder, event, i)
    gestures = sum(e["action"] == "gesture" and e.get("samples", 0) > 0 for e in events)
    return dict(actions=len(events), gestures=gestures,
                keyboard=sum(e["action"] in ("key", "type") for e in events),
                unchanged=sum(e.get("changed") is False for e in events),
                plan_ms=sum(e.get("plan_ms", 0) for e in events),
                act_ms=sum(e.get("act_ms", 0) for e in events),
                elapsed_ms=result.get("elapsed_ms"), status=result["status"],
                exercised=bool(events) and (not gesture or bool(gestures)))


def read_result(path, mode, rc, job=None):
    """No success from exit code, planner stop, mismatched tasks or missing frames."""
    if rc == 75:
        return dict(state="BLOCKED", reason="gpu_busy")
    if rc not in (0, 1):
        return dict(state="ERROR", reason=f"exit_{rc}")
    run = path / "run"
    try:
        if int((path / "exit-code.txt").read_text()) != rc:
            raise ValueError("exit_mismatch")
        if mode in ("smoke", "compare"):
            data = next(obj for line in (path / "client.log").read_text().splitlines()
                        if line.startswith("{") and "results" in (obj := json.loads(line)))
            names = ["playwright"] + (["dexter"] if mode == "compare" else [])
            if (data["source"] != "fixture" or data["assisted"] is not True
                    or [r["provider"] for r in data["results"]] != names):
                raise ValueError("wrong_comparison")
            checks = {}
            for n, result in enumerate(data["results"], 1):
                name = result["provider"]
                checks[name] = interaction(run / f"{n}-{name}", result, name == "dexter")
            ok = rc == 0 and all(r["status"] == "MATCHED" and r["exercised"] for r in checks.values())
            return dict(state="PASS" if ok else "FAIL", checks=checks)
        data = json.loads((run / "report.json").read_text())
        if data.get("mode") != mode or data["status"] in ("ERROR", "RUNNING"):
            return dict(state="ERROR", reason=data.get("reason", "incomplete"))
        if mode == "proof":
            if data["source"] != "agent" or data["assisted"] is not True or len(data["frames"]) != 5:
                raise ValueError("wrong_control")
            for n, frame in enumerate(data["frames"]):
                validate_frame(run, frame, n)
            ok = rc == 0 and data["status"] == "MATCHED"
            return dict(state="PASS" if ok else "INCONCLUSIVE", reload_delta=data["reload_delta"],
                        changed_pixels=data["changed_pixels"], errors=data["during_interaction"])
        demo = job["expect"] is not None
        if (data["source"] != ("fixture" if demo else "agent") or data["assisted"] != demo
                or data["job_sha256"] != sha256(json.dumps(job, sort_keys=True).encode()).hexdigest()):
            raise ValueError("wrong_task")
        if mode == "dexter" and data["dexter"]["status"] != "NEGOTIATED":
            raise ValueError("unconfirmed_dexter")
        stats = interaction(run, data, mode == "dexter")
        state = "FAIL" if demo else "INCONCLUSIVE"
        if stats["exercised"]:
            if (demo and rc == 0 and data["status"] == "MATCHED"
                    and any(e["action"] == "type" for e in data["events"])):
                state = "PASS"
            if not demo and rc == 1 and data["status"] == "UNVERIFIED":
                state = "REVIEW"
        return dict(state=state, reason=data["reason"], errors=data["during_interaction"], **stats)
    except (KeyError, ValueError, OSError, StopIteration, TypeError, AttributeError) as exc:
        return dict(state="ERROR", reason="invalid_evidence_" + type(exc).__name__)


def table(rows):
    lines = ["| Prueba | Modo | Estado | Duración (s) | Acciones | Gestos Dexter | Motivo |",
             "|---|---|---|---:|---:|---:|---|"]
    for row in rows:
        lines.append("| " + " | ".join(str(row.get(k, "—")) for k in
                     ("id", "mode", "state", "seconds", "actions", "gestures", "reason")) + " |")
    return "\n".join(lines)


def render(out, data):
    rows = data["runs"]
    setup = [r for r in rows if r["scope"] == "setup"]
    demos = [r for r in rows if r["scope"] == "demo"]
    site = [r for r in rows if r["scope"] == "nextdraw"]
    pending = [r["id"] for r in site if r["state"] in ("REVIEW", "INCONCLUSIVE")]
    missing = [r["id"] for r in rows if r["state"] not in ("PASS", "REVIEW", "SKIPPED")]
    missing.extend(key for key in "ABCDEF" if not any(r["id"].startswith(key + "-") for r in site))
    if not any(r["id"] == "control" for r in site):
        missing.append("control")
    data.update(review=pending, gaps=missing)
    write_json(out / "metrics.json", data)
    write_json(out / "findings.json", dict(schema_version=1, source="agent", findings=[],
                                         pending=pending, gaps=missing))

    def doc(name, title, *parts):
        (out / (name + ".md")).write_text("\n\n".join(("# " + title, *parts)) + "\n", encoding="utf-8")

    def block(obj):
        return "```json\n" + json.dumps(obj, ensure_ascii=False, indent=2) + "\n```"

    doc("ENVIRONMENT", "Entorno detectado", block(data["host"]))
    doc("INSTALLATION", "Preparación y procedencia", table(setup), block(data["target"]),
        "Cada fase ejecutada deja un registro con su identificador y extensión .log.")
    doc("VALIDATION", "Comprobaciones y cobertura", table(rows),
        "PASS solo cubre la comprobación indicada. REVIEW requiere examinar capturas. "
        "Los contadores de errores se toman durante la interacción.")
    doc("MODEL-COMPARISON", "Comparación de recorridos", table(demos),
        "Mismo primer objetivo en perfiles independientes", table([r for r in site if r["id"].startswith("A-")]),
        "El control Playwright y el puntero comparan el clic. Los dos planificadores prueban "
        "escritura y clic en la misma página. No equipares ambas tareas ni "
        "extrapoles los tiempos a personas.", block([r["checks"] for r in demos if "checks" in r]))
    doc("PERFORMANCE", "Consumo y duración", table(rows), block(data["resources"]),
        "Muestras del equipo completo, incluidos otros procesos. El aislamiento del navegador no "
        "demuestra que el usuario no percibiera ralentización. Los tiempos incluyen el arranque.")
    doc("NEXTDRAW-UX-REPORT", "NextDraw · evidencia del agente", table(site),
        "Revisión visual pendiente. Consulta <prueba>/run/report.json y frame-*.png. "
        "La recarga en el mismo contexto no comprueba una reapertura en frío ni la PWA.")
    stagnant = [r["id"] for r in site if r.get("reason") == "unchanged_3"]
    doc("SKILL-IMPROVEMENTS", "Mejoras del laboratorio",
        "Revisar el motivo y el registro antes de repetir " + (", ".join(missing) or "· sin fallos técnicos detectados"),
        "Tres acciones sin cambio visible · " + (", ".join(stagnant) or "ninguna registrada"),
        "Contrastar primero los límites del modelo y del controlador. Separar las propuestas para la aplicación.")
    doc("EXECUTIVE-SUMMARY", "Resumen provisional", "Estado técnico · " + data["state"],
        "Pendientes de revisión · " + (", ".join(pending) or "sin recorridos para revisar"),
        "Cobertura incompleta · " + (", ".join(missing) or "sin huecos técnicos registrados"),
        "Conclusiones de UX pendientes del agente. Ver VALIDATION.md y metrics.json.")
