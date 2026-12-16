"""Recomienda una ruta local desde observaciones. Nunca ejecuta la acción propuesta."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
INTENTS = ("draw", "diagram", "deck", "edit", "component", "insert", "motion", "review", "export", "catalog")
STAGES = ("start", "previewed", "produced", "verified", "refused", "stale", "blocked")
PROVIDERS = {"architecture": "cognicode-diagrams", "course": "ikasforge-course-authoring",
             "ux": "ux-research"}
WASM = {"wasm.loadJsonWithReport", "wasm.toJson", "wasm.semanticSnapshot"}
FREE_LAYOUT = {"diagram": ("precision",), "deck": ("deck", "precision")}
REVIEW = {
    "edgeThroughNode": ("inspect-edge", "review"),
    "free-text": ("verify-text", "precision", "review"),
    "oversize-preview": ("preview-frame", "review"),
}


def registry():
    records = json.loads((ROOT / "references/lens-registry.json").read_text(encoding="utf-8"))
    links = {}
    for key, (href, why) in records.items():
        path = (ROOT / href).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file() or path.suffix != ".md":
            raise ValueError("Invalid local lens " + key)
        links[key] = dict(rel="read-lens", id=key, href=href, why=why)
    return links


def route(state):
    if not isinstance(state, dict) or type(state.get("schema_version")) is not int or state["schema_version"] != 1:
        raise ValueError("Expected schema_version 1")
    if set(state) - {"schema_version", "intent", "available", "build", "stage", "anchor",
                     "target", "available_skills", "need", "layout", "review"}:
        raise ValueError("Unknown observation field")
    intent = state.get("intent")
    stage = state.get("stage", "start")
    target = state.get("target", "new")
    if intent not in INTENTS or stage not in STAGES or target not in ("new", "file", "live"):
        raise ValueError("Invalid intent, stage or target")
    if type(state.get("anchor", False)) is not bool or state.get("layout", "auto") not in ("auto", "free", "components"):
        raise ValueError("Invalid anchor or layout")
    if state.get("layout") == "components" and intent != "deck":
        raise ValueError("components requiere intent deck")
    if "review" in state and (not isinstance(state["review"], str) or state["review"] not in REVIEW):
        raise ValueError("Invalid review signal")
    for key in ("available", "available_skills"):
        items = state.get(key, [])
        if not isinstance(items, list) or not all(isinstance(s, str) and s.strip() for s in items):
            raise ValueError("Invalid " + key)
    links = registry()

    def next_step(decision, *ids):
        return dict(schema_version=1, advisory=True, decision=decision,
                    _links=[links[key] for key in ids])

    if intent == "catalog":
        return next_step("catalog", *links)
    if stage in ("blocked", "refused"):
        return next_step("report-limit" if stage == "blocked" else "diagnose-refusal", "delivery")
    if stage == "stale":
        return next_step("inspect-again", "edit")
    if "review" in state:
        return next_step(*REVIEW[state["review"]])
    if stage == "produced":
        return next_step("verify-result", "delivery")
    if stage == "verified":
        return next_step("finish", "delivery")
    if stage == "previewed":
        return next_step("check-permission-and-revision", "edit")
    if "need" in state:
        provider = PROVIDERS.get(str(state["need"]))
        if not provider:
            raise ValueError("Unknown handoff")
        result = next_step("consider-handoff", "handoff")
        if provider in state.get("available_skills", []):
            result["_links"].append(dict(rel="consider-skill", id=provider))
        return result

    if "available" not in state:
        return next_step("discover", "discover")
    caps = set(state["available"])
    lens = "delivery" if intent in ("review", "export") else intent
    if intent == "insert":
        if "ui.canvas" in caps:
            return next_step("inspect-converter", "insert")
        return next_step("preserve-input", "insert", "discover")
    if intent == "motion":
        return next_step("inspect-playback", "motion")
    if intent == "component":
        if {"invoke_constructor", "nextdraw://constructors/index"} <= caps:
            return next_step("inspect-constructor", "component", "mcp")
        if "ui.library" in caps:
            return next_step("inspect-library", "component")
        return next_step("design-piece", "component")
    precision = FREE_LAYOUT.get(intent) if state.get("layout") == "free" else None
    if target == "live":
        if precision:
            if "ui.canvas" in caps:
                return next_step("inspect-editor", *precision)
            return next_step("missing-live-operation", "discover", *precision)
        if intent == "diagram" and "compose_diagram" in caps and state.get("anchor"):
            return next_step("plan-anchored", "diagram", "mcp")
        tools = {"edit": "revise_diagram", "review": "review_diagram", "export": "export_diagram"}
        if tools.get(intent) in caps:
            return next_step("inspect-host", lens, "mcp")
        if "ui.canvas" in caps:
            return next_step("inspect-editor", lens)
        return next_step("missing-live-operation", "discover", lens)
    batch = WASM | {"wasm.exportSvg", "wasm.reviewGeometry", "client.pen"}
    if intent == "deck" and target == "new" and state.get("layout") == "components":
        if batch <= caps:
            return next_step("plan-layout", "layout", "publish")
        return next_step("draft-only", "layout", "runtime")
    if intent == "export" and target == "file":
        if batch <= caps:
            return next_step("inspect-frames", "publish", "delivery")
        return next_step("inspect-output-options", "delivery", "runtime")
    if intent == "edit":
        return next_step("inspect-original", "edit")
    if target == "file" and intent in ("deck", "diagram"):
        return next_step("inspect-original", "edit", *(precision or (intent,)))
    if intent in ("review", "export"):
        return next_step("inspect-output-options", "delivery")
    if precision:
        if WASM <= caps:
            return next_step("plan-scene", *precision, "runtime")
        if "ui.canvas" in caps:
            return next_step("inspect-editor", *precision)
        return next_step("draft-only", *precision, "runtime")
    if intent == "diagram" and "cli.compose" in caps:
        return next_step("plan-cli", "diagram")
    if WASM <= caps:
        if intent == "diagram" and {"wasm.compose", "wasm.composePreview", "wasm.documentRevision"} <= caps:
            return next_step("plan-compose", "diagram", "runtime")
        if intent == "deck" and {
                "wasm.deck", "wasm.deckPreview", "wasm.documentRevision"} <= caps:
            return next_step("plan-deck", "deck", "runtime")
        if intent in ("draw", "deck"):
            return next_step("plan-scene", lens, "runtime")
    if "ui.canvas" in caps:
        return next_step("inspect-editor", lens)
    return next_step("draft-only", lens, "runtime")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="JSON file or - for stdin")
    parser.add_argument("--intent", choices=INTENTS)
    parser.add_argument("--layout", choices=("auto", "free", "components"))
    args = parser.parse_args()
    try:
        data = json.loads(sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8"))
        if args.intent and isinstance(data, dict):
            data["intent"] = args.intent
        if args.layout and isinstance(data, dict):
            data["layout"] = args.layout
        print(json.dumps(route(data), ensure_ascii=False))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
