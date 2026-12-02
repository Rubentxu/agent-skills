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


def profile(data):
    """Suggest the smallest architecture from explicit observations, not repo size alone."""
    envelope(data, "instruction-profile")
    signals = data["signals"]
    keys = {"multipleRepositories", "distinctLocalPolicies", "crossCuttingDomains",
            "regulatedObligations", "existingArchitectureAdequate"}
    require(isinstance(signals, dict) and set(signals) == keys and
            all(type(v) is bool for v in signals.values()), "Invalid profile observations")
    candidates = [("regulated", "regulatedObligations"),
                  ("ecosystem", "multipleRepositories"),
                  ("domain-driven", "crossCuttingDomains"),
                  ("modular", "distinctLocalPolicies")]
    selected = next(((p, k) for p, k in candidates if signals[k]), ("minimal", "default"))
    return {"project": data["project"], "status": "PROPOSE_ONLY",
            "profile": selected[0], "reason": selected[1],
            "preserveExisting": signals["existingArchitectureAdequate"],
            "limitations": ["Profile is advisory; no new files required without demonstrated value."]}


def verify_alignment(data):
    """Check declared policy mapping and its source pins across two observed inventories."""
    project = envelope(data, "instruction-alignment")
    before, after = inventory(data["beforeInventory"]), inventory(data["afterInventory"])
    proposal = data["plan"]
    require(before["project"] == after["project"] == proposal.get("project") == project,
            "Alignment project mismatch")
    require(before["revision"] == proposal.get("revision"), "Plan revision mismatch")
    plan_result = plan(proposal)
    original, final = policies(proposal["policies"]), policies(data["afterPolicies"])
    dispositions = {d["id"]: d for d in proposal["dispositions"]}
    mapping = data["mapping"]
    require(isinstance(mapping, dict) and set(mapping) <= set(original),
            "Unknown policy mapping")
    for ids in mapping.values():
        require(isinstance(ids, list) and len(ids) <= 100 and
                all(isinstance(i, str) and i in final for i in ids) and len(ids) == len(set(ids)),
                "Invalid destination policy identities")
    issues = []
    def issue(code, identity, detail):
        issues.append({"code": code, "id": identity, "detail": detail})
    def source_file(rule, inv):
        name = rule["source"].split("#", 1)[0]
        return next((f for f in inv["files"] if f["path"] == name), None)
    def check_pin(rule, inv, side):
        file = source_file(rule, inv)
        if file is None or rule["sourceDigest"] != file["digest"]:
            issue("SOURCE_UNRESOLVED", rule["id"], side)
            return
        if not within(rule["scope"], file["scope"]):
            issue("POLICY_OUTSIDE_FILE_SCOPE", rule["id"], side)
        if rule["rule"] not in file["text"]:
            # Rules can be normalized by the host; never certify an unmatched quote.
            issue("RULE_TEXT_UNCONFIRMED", rule["id"], side)
    for rule in original.values():
        check_pin(rule, before, "before")
    for rule in final.values():
        check_pin(rule, after, "after")
    for key in plan_result["missing"]:
        issue("MISSING_DISPOSITION", key, "No plan decision")
    for key in plan_result["pendingAuthority"]:
        issue("PENDING_AUTHORITY", key, "Plan requires decision")
    mapped = set()
    for key, rule in original.items():
        d = dispositions.get(key)
        if d is None:
            continue
        if key not in mapping:
            issue("MISSING_MAPPING", key, "No explicit destination mapping")
            continue
        ids = mapping[key]
        mapped.update(ids)
        if not ids:
            if d["action"] != "REMOVE" or not d["authorityApproved"]:
                issue("POLICY_LOST", key, "No destination and no approved removal")
            continue
        if d["action"] == "REMOVE":
            issue("DISPOSITION_MISMATCH", key, "REMOVE maps to a surviving policy")
        if not d["authorityApproved"] and not any(final[i]["scope"] == rule["scope"] for i in ids):
            issue("SCOPE_CHANGED", key, "No destination with original scope")
        if d["action"] in {"KEEP", "PRESERVE"} and not any(
                final[i]["source"] == rule["source"] and final[i]["rule"] == rule["rule"]
                and final[i]["scope"] == rule["scope"] for i in ids):
            issue("DISPOSITION_MISMATCH", key, "KEEP/PRESERVE not reflected")
        if not d["semanticChange"] and not any(final[i]["rule"] == rule["rule"] for i in ids):
            issue("SEMANTIC_REVIEW_REQUIRED", key, "Text differs; no automatic equivalence")
        for target in before["targets"]:
            if not within(target, rule["scope"]):
                continue
            original_file = source_file(rule, before)
            if original_file is None or discovery(original_file, target) != "applicable":
                issue("ORIGINAL_DISCOVERY_UNRESOLVED", key, target)
                continue
            if target not in after["targets"]:
                issue("TARGET_NOT_RECHECKED", key, target)
                continue
            if not any(within(target, final[i]["scope"]) and
                       (f := source_file(final[i], after)) is not None and
                       discovery(f, target) == "applicable" for i in ids):
                if not d["authorityApproved"]:
                    issue("DISCOVERY_LOST", key, target)
    for key in sorted(set(final) - mapped):
        issue("UNMAPPED_NEW_POLICY", key, "Review newly introduced policy")
    return {"project": project, "beforeRevision": before["revision"],
            "afterRevision": after["revision"], "status": "REVIEW_REQUIRED" if issues else "STRUCTURE_MATCHED",
            "issues": issues, "coverage": "partial" if "partial" in {before["coverage"], after["coverage"]}
            else "declared-complete", "editAuthorized": False,
            "limitations": ["Mapping and discovery are supplied observations, not semantic equivalence, "
                            "real harness verification or permission certification."]}


def main():
    commands = {"audit": audit, "resolve": resolve, "plan": plan, "compare": compare,
                "profile": profile, "verify": verify_alignment}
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
