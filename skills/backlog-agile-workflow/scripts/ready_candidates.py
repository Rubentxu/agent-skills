#!/usr/bin/env python3
"""Validate one-shot Backlog.md task-list JSON, presenting eligible tasks in CLI order.

Reads ONLY an explicit JSON snapshot. Never queries Backlog.md, edits, reprioritizes,
or mistakes a page of results for the full board.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

MAX_TASKS = 20000
MAX_BYTES = 8 * 1024 * 1024


def candidates(payload: dict[str, Any], limit: int = 5) -> dict[str, Any]:
    if type(limit) is not int or not 1 <= limit <= 20:
        raise ValueError("limit must be 1..20")
    if not isinstance(payload, dict) or type(payload.get("schemaVersion")) is not int or payload["schemaVersion"] != 1 or payload.get("kind") != "task-list":
        raise ValueError("Unsupported Backlog.md task-list JSON envelope")
    items = payload.get("tasks")
    if not isinstance(items, list) or len(items) > MAX_TASKS:
        raise ValueError("Task list missing or too large")
    selected = payload.get("selectedOptionalTaskIds", [])
    if (not isinstance(selected, list) or any(not isinstance(t, str) for t in selected)
            or len(set(selected)) != len(selected)):
        raise ValueError("Invalid optional optimization selection")
    selected = set(selected)
    seen = set()
    result: list[dict[str, Any]] = []
    ready_count = 0
    excluded = []
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Malformed task")
        tid, title = item.get("id"), item.get("title")
        if not isinstance(tid, str) or not tid.strip() or not isinstance(title, str) or not title.strip() or tid in seen:
            raise ValueError("Missing, invalid, or duplicate task identity")
        seen.add(tid)
        archived, ready = item.get("archived"), item.get("isReady")
        if type(archived) is not bool or type(ready) is not bool:
            raise ValueError("Missing authoritative archived/isReady boolean")
        if ready and archived:
            raise ValueError("Contradictory archived/ready task")
        labels = item.get("labels", [])
        if not isinstance(labels, list) or any(not isinstance(v, str) for v in labels):
            raise ValueError("Invalid task labels")
        if ready:
            ready_count += 1
        if ready and "delivery:optional-optimization" in labels and tid not in selected:
            excluded.append(tid)
        if ready and ("delivery:optional-optimization" not in labels or tid in selected):
            result.append({"id": tid, "title": title,
                           "status": item.get("status") if isinstance(item.get("status"), str) else None,
                           "priority": item.get("priority") if isinstance(item.get("priority"), str) else None})
    return {"status": "NAVIGATION_ONLY", "source_kind": "task-list", "total_in_snapshot": len(items),
            "ready_in_snapshot": ready_count, "eligible_in_snapshot": len(result),
            "optional_excluded": excluded, "candidates": result[:limit],
            "truncated_candidates": len(result) > limit,
            "notice": "Mantiene el orden del CLI. isReady solo acredita dependencias: ni claim ni exclusividad. Confirmar estado operativo con la lente multi-agent-coordination; la instantánea puede estar filtrada/paginada."}


def main() -> None:
    if len(sys.argv) not in (2, 3):
        raise SystemExit("Uso: ready_candidates.py <task-list.json> [max_candidates]")
    p = Path(sys.argv[1])
    if not p.is_file() or p.is_symlink() or p.stat().st_size > MAX_BYTES:
        raise ValueError("Missing, unsafe or oversized task snapshot")
    limit = int(sys.argv[2]) if len(sys.argv) == 3 else 5
    data = json.loads(p.read_text(encoding="utf-8"))
    print(json.dumps(candidates(data, limit), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
