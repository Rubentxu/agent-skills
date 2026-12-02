#!/usr/bin/env python3
"""Analyze observed inventories; optional explicit, bounded instruction-file capture."""
from __future__ import annotations

import argparse
import hashlib
import json
import posixpath
import re
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

LIMIT = 2_000_000
CAPTURE_LIMIT = 512_000
ACTIONS = {"KEEP", "MOVE", "LINK", "MERGE", "REFINE", "SCOPE", "ENFORCE",
           "REMOVE", "CONFLICT", "PRESERVE"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def string(value):
    require(isinstance(value, str) and bool(value.strip()), "Expected nonempty string")
    return value


def path(value, root=False):
    string(value)
    if root and value == ".":
        return value
    require(not value.startswith("/") and "\\" not in value and
            all(part not in {"", ".", ".."} for part in value.split("/")) and
            not any(ord(c) < 32 for c in value), "Expected normalized relative path")
    return value


def digest(value):
    require(isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value),
            "Expected SHA-256")
    return value


def within(target, scope):
    return scope == "." or target == scope or target.startswith(scope + "/")


def envelope(data, kind):
    require(isinstance(data, dict) and data.get("schemaVersion") == 1 and
            data.get("kind") == kind, "Invalid input envelope")
    return string(data.get("project"))


def array(value):
    require(isinstance(value, list) and len(value) <= 1000, "Invalid array")
    return value


def inventory(data):
    envelope(data, "instruction-inventory")
    string(data.get("revision"))
    require(data.get("coverage") in {"partial", "declared-complete"}, "Invalid coverage")
    require(type(data.get("pathsComplete")) is bool, "Invalid pathsComplete")
    target_set = {path(item) for item in array(data.get("targets"))}
    seen = set()
    for entry in array(data.get("files")):
        name = path(entry["path"])
        require(name not in seen, "Duplicate file path")
        seen.add(name)
        path(entry["scope"], root=True)
        require(entry["discovery"] in {"applicable", "unknown", "shadowed"}, "Invalid discovery")
        specific = entry.get("targetDiscovery", {})
        require(isinstance(specific, dict) and set(specific) <= target_set and
                all(x in {"applicable", "unknown", "shadowed"} for x in specific.values()),
                "Invalid target-specific discovery")
        require(isinstance(entry["text"], str), "Invalid text")
        require(digest(entry["digest"]) == hashlib.sha256(entry["text"].encode()).hexdigest(),
                "Digest mismatch")
    for item in array(data.get("targets")) + array(data.get("knownPaths")):
        path(item)
    return data


def discovery(entry, target):
    return entry.get("targetDiscovery", {}).get(target, entry["discovery"])


def capture(data, root):
    """Read only explicitly named instruction files, not a discovery crawl."""
    envelope(data, "instruction-capture")
    string(data.get("revision"))
    require(isinstance(root, Path) and root.is_dir(), "Explicit directory required")
    root = root.resolve(strict=True)
    total = 0
    files = []
    for item in array(data.get("files")):
        name = path(item["path"])
        # Arbitrary project docs and code are not instruction files.
        is_instruction = (PurePosixPath(name).name in {"AGENTS.md", "AGENTS.override.md", "CLAUDE.md"} or
                          name == ".github/copilot-instructions.md" or
                          (name.startswith(".claude/rules/") and name.endswith(".md")) or
                          (name.startswith(".github/instructions/") and name.endswith(".instructions.md")))
        require(is_instruction, "Unsupported instruction path; use observed inventory for custom files")
        current = root
        for part in PurePosixPath(name).parts:
            current = current / part
            require(not current.is_symlink(), "Symbolic links are not supported")
        require(current.is_file() and current.resolve(strict=True).is_relative_to(root),
                "Instruction is not a regular file inside root")
        with current.open("rb") as stream:
            raw = stream.read(CAPTURE_LIMIT - total + 1)
        total += len(raw)
        require(total <= CAPTURE_LIMIT, "Capture budget exceeded; narrow scope")
        entry = {k: item[k] for k in ("path", "scope", "discovery")}
        if "targetDiscovery" in item:
            entry["targetDiscovery"] = item["targetDiscovery"]
        files.append({**entry, "text": raw.decode("utf-8"),
                      "digest": hashlib.sha256(raw).hexdigest()})
    result = {k: data[k] for k in ("schemaVersion", "project", "revision", "coverage",
                                  "pathsComplete", "targets", "knownPaths")}
    result.update(kind="instruction-inventory", files=files)
    inventory(result)
    require(len(json.dumps(result, ensure_ascii=False).encode()) <= LIMIT, "Inventory exceeds input budget")
    return result


def resolve(data):
    inventory(data)
    targets = []
    for target in data["targets"]:
        matching = [f for f in data["files"] if within(target, f["scope"])]
        targets.append({"path": target,
                        "applicable": [{"path": f["path"], "digest": f["digest"],
                                        "scope": f["scope"]} for f in matching
                                       if discovery(f, target) == "applicable"],
                        "unresolved": [f["path"] for f in matching if discovery(f, target) == "unknown"],
                        "shadowed": [f["path"] for f in matching if discovery(f, target) == "shadowed"]})
    return {"project": data["project"], "revision": data["revision"], "coverage": data["coverage"],
            "targets": targets, "status": "OBSERVED_SCOPE_ONLY",
            "limitations": ["Host must verify actual discovery, precedence and semantics."]}


def audit(data):
    inventory(data)
    findings = []
    known = set(data["knownPaths"]) | {f["path"] for f in data["files"]}
    duplicates = {}
    omitted = 0

    def finding(code, entry, line, evidence, status="CANDIDATE"):
        nonlocal omitted
        if len(findings) >= 500:
            omitted += 1
            return
        findings.append({"smell": code, "path": entry["path"], "line": line,
                         "evidence": evidence, "status": status})

    for f in data["files"]:
        if f["discovery"] == "shadowed" or "shadowed" in f.get("targetDiscovery", {}).values():
            finding("IA-21", f, 1, "Host observed shadowing")
        if len(f["text"].splitlines()) > (100 if f["scope"] == "." else 60):
            finding("IA-01", f, 1, "Exceeds advisory line budget; review cohesion, not a failure")
        fenced = None
        for n, line in enumerate(f["text"].splitlines(), 1):
            fence = re.match(r"^\s*(\x60{3,}|~{3,})", line)
            if fence:
                mark = fence.group(1)
                if fenced is None:
                    fenced = mark
                elif mark[0] == fenced[0] and len(mark) >= len(fenced):
                    fenced = None
                continue
            if fenced is not None:
                continue
            bullet = re.match(r"^\s*[-*+]\s+(.+)$", line)
            if bullet:
                normalized = " ".join(bullet.group(1).split())
                if normalized in duplicates:
                    previous = duplicates[normalized]
                    finding("IA-03", f, n, {"sameTextAt": previous})
                else:
                    duplicates[normalized] = {"path": f["path"], "line": n}
            for raw in re.findall(r"\[[^\]]+\]\(([^)\s]+)\)", line):
                try:
                    uri = urlsplit(raw)
                except ValueError:
                    continue
                if uri.scheme or uri.netloc or not uri.path or uri.path.startswith("/"):
                    continue
                dest = posixpath.normpath(posixpath.join(str(PurePosixPath(f["path"]).parent),
                                                       unquote(uri.path)))
                if dest == ".." or dest.startswith("../"):
                    finding("IA-07", f, n, "Reference outside observed root", "UNKNOWN")
                elif dest not in known and not any(k.startswith(dest + "/") for k in known):
                    finding("IA-07", f, n, {"target": dest},
                            "CANDIDATE" if data["pathsComplete"] else "UNKNOWN")
    return {"project": data["project"], "revision": data["revision"], "coverage": data["coverage"],
            "status": "CANDIDATES_ONLY", "findings": findings, "omittedFindings": omitted,
            "inventory": [{"path": f["path"], "digest": f["digest"],
                           "lines": len(f["text"].splitlines()), "bytes": len(f["text"].encode())}
                          for f in data["files"]],
            "limitations": ["Exact text and simple inline links only; agent reviews meaning and authority."]}


def policies(items):
    result = {}
    for p in array(items):
        key = string(p["id"])
        require(key not in result, "Duplicate policy ID")
        string(p["source"])
        digest(p["sourceDigest"])
        path(p["scope"], root=True)
        string(p["rule"])
        result[key] = p
    return result


def plan(data):
    envelope(data, "instruction-plan")
    string(data.get("revision"))
    rules = policies(data["policies"])
    dispositions = {}
    pending = []
    for d in array(data["dispositions"]):
        key = d["id"]
        require(key in rules and key not in dispositions, "Unknown or duplicate disposition")
        require(d["action"] in ACTIONS, "Invalid disposition")
        require(type(d["semanticChange"]) is bool and type(d["authorityApproved"]) is bool,
                "Invalid decision flags")
        string(d["target"])
        string(d["evidence"])
        dispositions[key] = d
        if d["action"] == "CONFLICT" or ((d["semanticChange"] or d["action"] in
                {"REMOVE", "SCOPE"}) and not d["authorityApproved"]):
            pending.append(key)
    missing = sorted(set(rules) - set(dispositions))
    return {"project": data["project"], "revision": data["revision"],
            "status": "REVIEW_REQUIRED" if missing or pending else "STRUCTURE_COMPLETE",
            "missing": missing, "pendingAuthority": sorted(pending),
            "limitations": ["Completeness is relative to supplied rules; semantic preservation and authorization are not verified."]}


def compare(data):
    envelope(data, "instruction-comparison")
    before, after = policies(data["before"]), policies(data["after"])
    changes = []
    for key in sorted(set(before) | set(after)):
        a, b = before.get(key), after.get(key)
        kinds = []
        if a is None:
            kinds.append("POLICY_ADDED")
        elif b is None:
            kinds.append("POLICY_REMOVED")
        else:
            for field, kind in (("scope", "SCOPE_CHANGED"), ("rule", "RULE_CHANGED"),
                                ("source", "REFERENCE_CHANGED"), ("sourceDigest", "SOURCE_CHANGED")):
                if a[field] != b[field]:
                    kinds.append(kind)
        changes.append({"id": key, "changes": kinds or ["TEXTUALLY_UNCHANGED"]})
    return {"project": data["project"], "status": "REVIEW_REQUIRED", "changes": changes,
            "limitations": ["No semantic equivalence, precedence or coverage certification."]}


def main():
    commands = {"audit": audit, "resolve": resolve, "plan": plan, "compare": compare}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=[*commands, "capture"])
    parser.add_argument("input")
    parser.add_argument("--root", type=Path)
    parser.add_argument("--confirm-read", action="store_true")
    args = parser.parse_args()
    try:
        require(args.command != "capture" or (args.root is not None and args.confirm_read),
                "Capture requires explicit root and read confirmation")
        require(args.command == "capture" or (args.root is None and not args.confirm_read),
                "Root/read confirmation are only valid for capture")
        if args.input == "-":
            raw = sys.stdin.buffer.read(LIMIT + 1)
        else:
            with open(args.input, "rb") as stream:
                raw = stream.read(LIMIT + 1)
        require(len(raw) <= LIMIT, "Input too large")
        data = json.loads(raw)
        result = capture(data, args.root) if args.command == "capture" else commands[args.command](data)
        print(json.dumps(result, ensure_ascii=False))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(json.dumps({"status": "INVALID_INPUT", "error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
