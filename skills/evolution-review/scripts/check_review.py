"""Check consistency of a review against a separately supplied approved contract."""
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


def check(contract_bytes, report_bytes, root, candidate):
    plan = json.loads(contract_bytes, object_pairs_hook=unique)
    report = json.loads(report_bytes, object_pairs_hook=unique)
    require(report["contract"] == digest(contract_bytes), "contract changed")
    require(label(candidate) and report["candidate"] == candidate, "wrong candidate")
    author = report["author"]
    require(label(author) and label(report["reviewer"]) and author != report["reviewer"],
            "separate reviewer required")
    required = plan["required"]
    require(type(required) is list and required and all(map(label, required))
            and len(set(required)) == len(required), "invalid required IDs")
    expected = plan["expected"]
    require(type(expected) is dict and set(expected) == set(required)
            and all(map(label, expected.values())), "missing expected outcomes")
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
    if len(argv) != 4:
        print("usage: check_review.py contract.json report.json evidence_dir candidate_id")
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
