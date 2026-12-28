"""Collect signals, record an explicit design decision, then check its bounded claims."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from affordances import route
from design_signals import collect, compare


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def git(*args):
    return subprocess.check_output(["git", *args]).decode().strip()


def snapshot(paths):
    if not paths or git("rev-parse", "--show-toplevel") != str(Path.cwd()):
        raise ValueError("Run from the repository root with explicit paths")
    hashes = {}
    for name in paths:
        path = Path(name)
        if (path.is_absolute() or str(path) != name or ".." in path.parts
                or path.resolve() != Path.cwd() / path or ".git" in path.parts):
            raise ValueError("Use canonical repository files without symlinks")
        hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
    return dict(head=git("rev-parse", "HEAD"), files=hashes)


def verify(plan, current):
    if plan["base"]["head"] != current["head"]:
        return {"status": "STALE"}
    changed = [p for p, h in current["files"].items() if plan["base"]["files"][p] != h]
    actual = set()
    for args in (("diff", "--no-renames", "--name-only", "-z", "HEAD"),
                 ("ls-files", "--others", "--exclude-standard", "-z")):
        actual.update(filter(None, git(*args).split("\0")))
    outside = sorted(actual - set(plan["scope"]))
    failed = []
    for i, check in enumerate(plan["checks"]):
        path = Path(check["path"])
        if not path.exists() or path.read_text(encoding="utf-8").count(check["literal"]) != check["count"]:
            failed.append(i)
    return dict(status="DRIFT" if outside or failed else "MATCH" if changed else "UNCHANGED",
                changed=changed, outside=outside, failed=failed)


def function_checks(plan, data):
    results = []
    for check in plan.get("functions", []):
        observation = data["cognicode"].get(check["path"], {})
        count = None
        if "functions" in observation:
            count = sum(f["name"] == check["name"] for f in observation["functions"])
        results.append(dict(check=check, observed=count, state=observation.get("state"),
                            status="NOT_RUN" if count is None else
                            "OBSERVED" if count == check["count"] else "REVIEW"))
    return results


def decide(before, decision):
    scope = decision["scope"]
    if (not isinstance(scope, list) or not scope or not set(scope) <= before["base"]["files"].keys()
            or not isinstance(decision["checks"], list) or not decision["checks"]
            or not all(isinstance(decision[k], str) and decision[k].strip() for k in ("why", "test"))):
        raise ValueError("Expected bounded scope, rationale, test and checks")
    for item in decision["checks"]:
        if (item["path"] not in before["base"]["files"] or not isinstance(item["literal"], str)
                or not item["literal"].strip() or type(item["count"]) is not int or item["count"] < 0):
            raise ValueError("Invalid literal count check")
    for item in decision.get("functions", []):
        if (item["path"] not in before["base"]["files"] or not isinstance(item["name"], str)
                or not item["name"].strip() or type(item["count"]) is not int or item["count"] < 0):
            raise ValueError("Invalid function check")
    if git("status", "--porcelain") or snapshot(before["base"]["files"]) != before["base"]:
        raise ValueError("Stale decision. Review a clean isolated base")
    return {**decision, "base": before["base"], "providers": before["providers"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="phase", required=True)
    before = commands.add_parser("before")
    before.add_argument("session")
    before.add_argument("paths", nargs="+")
    lock = commands.add_parser("decide")
    lock.add_argument("before")
    lock.add_argument("decision")
    after = commands.add_parser("after")
    after.add_argument("plan")
    for cmd in (before, after):
        cmd.add_argument("--cognicode")
        cmd.add_argument("--guard")
        cmd.add_argument("--pack")
        cmd.add_argument("--mapping")
    args = parser.parse_args()
    if args.phase == "decide":
        return decide(read(args.before), read(args.decision))
    mapping = read(args.mapping) if args.mapping else {}
    if bool(args.guard) != bool(args.pack) or not isinstance(mapping, dict):
        raise ValueError("Guard needs an authorized pack and a rule-to-signal object")
    if args.phase == "before":
        session = read(args.session)
        if not any(x.get("id") == "preventive-review" for x in route(session)["_links"]):
            raise ValueError("Resolve session prerequisites first")
        route({**session, "signals": list(dict.fromkeys(mapping.values()))})
        if git("status", "--porcelain"):
            raise ValueError("Use a clean worktree or review manually")
        base = snapshot(args.paths)
        data = collect(base["files"], args.cognicode, args.guard, args.pack, mapping)
        session["signals"] = sorted(set(session.get("signals", [])) | {r["signal"] for r in data["findings"]})
        return dict(base=base, providers=data, session=session, guidance=route(session))
    plan = read(args.plan)
    current = snapshot(plan["base"]["files"])
    result = verify(plan, current)
    if result["status"] != "STALE":
        data = collect(current["files"], args.cognicode, args.guard, args.pack, mapping)
        result["providers"] = data
        result.update(compare(plan["providers"], data))
        result["candidate"] = current
        result["function_checks"] = function_checks(plan, data)
    return result


if __name__ == "__main__":
    try:
        print(json.dumps(main(), indent=2, ensure_ascii=False))
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Review unavailable: {error}")
