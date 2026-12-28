"""Read-only, advisory observations. Never dispatch commands from a report."""
from collections import defaultdict
import json
from pathlib import Path
import re
import subprocess


def run_json(binary, args, codes=(0,)):
    if not Path(binary).is_absolute():
        raise ValueError("Provide a trusted absolute binary path")
    proc = subprocess.run([binary, *args], timeout=30, capture_output=True)
    if proc.returncode not in codes:
        return {"error": "exit", "exit": proc.returncode}
    return {"data": json.loads(proc.stdout), "exit": proc.returncode}


def inspect(path, binary):
    result = run_json(binary, ["inspect", "--file", path, "--format", "json"])
    if "error" in result:
        return result
    doc = result["data"]
    body = doc["result"]
    if (body["schema_version"] != "cognicode.goal.inspect/v1"
            or Path(body["file"]).resolve() != Path(path).resolve()):
        raise ValueError("Unrelated inspect result")
    functions = [{"name": s["name"], "line": s["line"]} for s in body["symbols"]
                 if s["kind"] == "function" and isinstance(s["name"], str)
                 and type(s["line"]) is int and s["line"] > 0]
    return {"state": doc["state"], "functions": functions}


def guard_scan(binary, pack, mapping, paths):
    result = run_json(binary, ["scan", ".", "--pack", pack, "--format", "json"], (0, 1, 3))
    if "error" in result:
        return result
    report = result["data"]
    observed = []
    for item in report["observations"]:
        path = Path(item["file_path"])
        if path.is_absolute():
            path = path.relative_to(Path.cwd())
        if str(path) in paths:
            observed.append(dict(path=str(path), line=item["line"], rule=item["rule_id"],
                                 provenance=item["provenance"], signal=mapping.get(item["rule_id"])))
    return {**{k: report[k] for k in ("analyzer_version", "pack_digest", "source_digest",
                                     "profile", "summary", "coverage", "unsupported")},
            "exit": result["exit"], "mapping": mapping, "observations": observed}


def advisory(fn, *args):
    try:
        return fn(*args)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.TimeoutExpired) as exc:
        return {"error": type(exc).__name__}


# Local hints are deliberately independent of provider claims.
PATTERNS = {
    "deprecated-api": r"@deprecated\b|#\[deprecated\b",
    "unsupported-methods": r"\b(?:unimplemented!|NotImplementedError)\s*\(",
    "ambiguous-state": r"\?\s*[^;]+:\s*null\b|\breturn\s+\[\s*\]|\b\w+_exceeded\s*:\s*bool",
    "source-text-test": r"\b(?:readFileSync|read_to_string|include_str!)\s*\(",
    "repeated-work": r"\bawait\b.*(?:inspect|fetch\(|readFile\()",
}


def collect(paths, binary=None, guard=None, pack=None, mapping=None):
    findings, symbols = [], {}
    owners = defaultdict(dict)
    for path in paths:
        if not Path(path).exists():
            continue
        lines = Path(path).read_text(encoding="utf-8").splitlines()
        for signal, pattern in PATTERNS.items():
            if signal == "source-text-test" and not re.search(r"test|spec", path, re.I):
                continue
            for number, line in enumerate(lines, 1):
                if re.search(pattern, line) and (signal != "repeated-work" or any(
                        re.search(r"\b(for|while)\s*\(", prior) for prior in lines[max(0, number-13):number])):
                    findings.append(dict(source="local", signal=signal, path=path, line=number))
                    break
        if binary:
            symbols[path] = advisory(inspect, path, binary)
            for fn in symbols[path].get("functions", []):
                owners[fn["name"]][path] = fn["line"]
    for name, locations in owners.items():
        if len(locations) > 1:
            findings.append(dict(source="cognicode", signal="duplicate-rule",
                                 name=name, locations=locations))
    scan = advisory(guard_scan, guard, pack, mapping, paths) if guard else {"state": "NOT_RUN"}
    findings.extend(dict(source="guard", **row) for row in scan.get("observations", []) if row["signal"])
    return dict(cognicode=symbols or {"state": "NOT_RUN"}, guard=scan, findings=findings)


def compare(previous, current):
    """Compare observations, never infer resolution from missing data or shifted lines."""
    left, right = previous["guard"], current["guard"]
    keys = ("analyzer_version", "pack_digest", "profile", "mapping")
    compatible = all(k in left and left[k] == right.get(k) for k in keys)
    def identity(row):
        return (row["source"], row["signal"], row.get("path"), row.get("rule"),
                row.get("name"), tuple(sorted(row.get("locations", {}))))
    baseline = {identity(f) for f in previous["findings"]}
    added = [f for f in current["findings"] if identity(f) not in baseline
             and (f["source"] != "guard" or compatible)]
    return dict(guard_context="same" if compatible else "not-comparable",
                new_candidates=added)
