"""Check consistency of a review against a separately supplied approved contract."""
from collections import Counter
import hashlib
import json
import sys
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key: {key}")
        result[key] = value
    return result


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def label(value):
    return isinstance(value, str) and bool(value.strip())


def obligations(contract_bytes, *, allow_empty=False):
    plan = json.loads(contract_bytes, object_pairs_hook=unique)
    required = plan["required"]
    require(type(required) is list and (required or allow_empty) and all(map(label, required))
            and len(set(required)) == len(required), "invalid required IDs")
    expected = plan["expected"]
    require(type(expected) is dict and set(expected) == set(required)
            and all(map(label, expected.values())), "missing expected outcomes")
    return expected


def compare_scope(proposed, effective):
    """Find dropped or shifted obligations. Text matches never authorize a substitution."""
    original = {key: " ".join(text.split()) for key, text in proposed.items()}
    current = {key: " ".join(text.split()) for key, text in effective.items()}
    matched = {key for key, text in original.items() if current.get(key) == text}
    pending = Counter(text for key, text in original.items() if key not in matched)
    by_text = {}
    for key, text in current.items():
        if key not in matched:
            by_text.setdefault(text, []).append(key)
    findings = {}
    for key, text in original.items():
        candidates = by_text.get(text, [])
        if key in matched:
            status, candidates = "MATCH", [key]
        elif candidates and (len(candidates) > 1 or pending[text] > 1):
            status = "AMBIGUOUS"
        elif candidates:
            status = "RENUMBERED"
        elif key in effective:
            status, candidates = "CHANGED", [key]
        else:
            status = "MISSING"
        findings[key] = {"status": status, "candidates": candidates}
    return findings


def check(contract_bytes, report_bytes, root, candidate):
    required = obligations(contract_bytes)
    report = json.loads(report_bytes, object_pairs_hook=unique)
    require(report["contract"] == digest(contract_bytes), "contract changed")
    require(label(candidate) and report["candidate"] == candidate, "wrong candidate")
    author = report["author"]
    require(label(author) and label(report["reviewer"]) and author != report["reviewer"],
            "separate reviewer required")
    rows = report["results"]
    require(type(rows) is list and len(rows) == len(required)
            and {r["id"] for r in rows} == set(required), "coverage mismatch")
    root = root.resolve(strict=True)
    for row in rows:
        key = row["id"]
        require(row["status"] == "PASS", f"{key}: pending or failed")
        require(label(row["observed"]), f"{key}: missing observation")
        for control in ("valid_accepted", "defect_rejected", "improvement_accepted"):
            require(row[control] is True, f"{key}: {control}")
        file = Path(row["file"])
        path = (root / file).resolve(strict=True)
        require(not file.is_absolute() and path.is_relative_to(root) and path.is_file(),
                f"{key}: evidence outside bundle")
        data = path.read_bytes()
        require(data and digest(data) == row["sha256"], f"{key}: stale evidence")


def main(argv):
    if argv[:1] == ["--compare-scope"] and len(argv) == 3:
        try:
            proposed = obligations(Path(argv[1]).read_bytes())
            effective = obligations(Path(argv[2]).read_bytes(), allow_empty=True)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            print(f"Invalid scope: {exc}", file=sys.stderr)
            return 2
        print(json.dumps(compare_scope(proposed, effective), ensure_ascii=False))
        return 0
    if len(argv) != 4:
        print("usage: check_review.py contract.json report.json evidence_dir candidate_id")
        print("       check_review.py --compare-scope proposed.json effective.json")
        return 2
    contract, report, root, candidate = argv
    try:
        check(Path(contract).read_bytes(), Path(report).read_bytes(), Path(root), candidate)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        print(f"BLOCKED: {exc}")
        return 1
    print("CONSISTENT: verify content, provenance and authority before acceptance")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
