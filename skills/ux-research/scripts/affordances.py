#!/usr/bin/env python3
"""Advise on one next lens from observed state. No browser, providers or effects."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {
    "intent": ("explore", "sessions", "handoff", "adapters", "background", "campaign", "catalog"),
    "surface": ("unknown", "interactive", "recording", "static", "unavailable"),
    "stage": ("first", "attempted", "checked"),
    "medium": ("general", "canvas"),
    "budget": ("available", "exhausted"),
}


def catalog():
    data = json.loads((ROOT / "references/lens-registry.json").read_text(encoding="utf-8"))
    links = {}
    for item in data["lenses"]:
        path = (ROOT / item["href"]).resolve()
        if (item["id"] in links or not path.is_relative_to(ROOT)
                or not path.is_file() or path.suffix != ".md"):
            raise ValueError("Invalid local lens")
        links[item["id"]] = dict(rel="read-lens", id=item["id"],
                                 href=item["href"], why=item["purpose"])
    return links, data["specialists"]


def route(state):
    if (not isinstance(state, dict) or type(state.get("schema_version")) is not int
            or state["schema_version"] != 1 or "intent" not in state):
        raise ValueError("Expected schema_version 1 and intent")
    if set(state) - {*FIELDS, "schema_version", "need", "available_skills"}:
        raise ValueError("Unknown observation field")
    for field, options in FIELDS.items():
        if field in state and state[field] not in options:
            raise ValueError("Invalid " + field)
    links, specialists = catalog()
    known = state.get("available_skills", [])
    if (not isinstance(known, list) or not all(isinstance(s, str) and s.strip() for s in known)
            or len(known) != len(set(known))):
        raise ValueError("Invalid available_skills")
    intent = state["intent"]
    if intent == "handoff":
        if not isinstance(state.get("need"), str) or state["need"] not in specialists:
            raise ValueError("Expected a specific handoff need")
    elif "need" in state:
        raise ValueError("Only handoff accepts need")

    def result(decision, *ids):
        return dict(schema_version=1, advisory=True, decision=decision,
                    _links=[links[key] for key in ids])

    if intent == "catalog":
        return result("catalog", *links)
    if state.get("budget") == "exhausted":
        return result("checkpoint", "report")
    if intent == "adapters":
        return result("inspect-adapters", "adapters")
    if intent == "handoff":
        out = result("consider-handoff", "handoff")
        out["_links"].extend(dict(rel="consider-skill", id=name)
                             for name in specialists[state["need"]] if name in known)
        return out
    surface = state.get("surface", "unknown")
    stage = state.get("stage", "first")
    if stage == "checked":
        return result("summarize", "report")
    if intent == "campaign" and surface in ("unknown", "interactive"):
        if stage == "first":
            return result("inspect-campaign", "campaign")
        return result("review-campaign", "campaign-review")
    if intent == "background" and stage == "first" and surface in ("unknown", "interactive"):
        return result("inspect-background", "background")
    if surface == "unknown":
        return result("discover", "surface")
    if surface == "unavailable":
        return result("interaction-not-run", "surface")
    if intent == "sessions" or surface == "recording":
        return result("review-evidence", "sessions")
    if surface == "static":
        return result("static-only", "verify")
    if stage == "first":
        return result("try-visible-ui", "journey")
    if state.get("medium") == "canvas":
        return result("verify-observation", "canvas")
    return result("verify-observation", "verify")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="JSON file or - for stdin")
    arg = parser.parse_args()
    try:
        raw = sys.stdin.read() if arg.input == "-" else Path(arg.input).read_text(encoding="utf-8")
        print(json.dumps(route(json.loads(raw)), ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
