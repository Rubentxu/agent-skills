"""Read-only replay of Studio R05/R07. No shell, network or task updates."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=";"))


def tasks(repo):
    for number in range(811, 832):
        path, = (repo / "backlog/tasks").glob(f"task-{number} *.md")
        yield f"TASK-{number}", path.read_text(encoding="utf-8")


def read_scope(repo, criteria_csv):
    proposed = {r["clave"] + "#" + r["criterio"]: r["efecto"] for r in rows(criteria_csv)}
    effective = {}
    for key, body in tasks(repo):
        ac = body.split("<!-- AC:BEGIN -->")[1].split("<!-- AC:END -->")[0]
        for n, text in re.findall(r"^- \[[xX ]\] #(\d+) (.+)$", ac, re.M):
            effective[f"{key}#{n}"] = text
    return proposed, effective


def closures(repo):
    # This corpus uses explicit AC... OPEN phrases. Do not infer failure from NOT_RUN.
    pattern = r"\bAC\d+(?:/(?:AC\d+|UI-\w+))* (?:stays? |remains? |queda )?(?:open|abiertos?)\b"
    summaries = {key: body.partition("<!-- SECTION:FINAL_SUMMARY:BEGIN -->")[2]
                 for key, body in tasks(repo) if re.search("^status: Done$", body, re.M)}
    conflicts = {key: m.group() for key, s in summaries.items() if (m := re.search(pattern, s, re.I))}
    recorded = re.search(r"(\d+) PASS/(\d+) FAIL/(\d+) NOT_RUN GLOBAL (\w+)", summaries["TASK-831"])
    passed, failed, skipped, verdict = recorded.groups()
    path = repo / "scripts/test-clean-room-journey-d04.sh"
    # Pin this specific shell implementation. Do not run code from the inspected repository.
    if hashlib.sha256(path.read_bytes()).hexdigest() != "2d576915d308227d07d739ba93efb943320d10c1deaffbe2c582c3b46bf86a94":
        raise ValueError("D04 changed. Recheck verdict and exit semantics.")
    return {"done": len(summaries), "open_in_done": conflicts,
            "d04": {"passed": int(passed), "failed": int(failed), "not_run": int(skipped),
                    "globalVerdict": verdict, "inferred_exit": int(int(failed) != 0)}}


def gui(matrix):
    root = matrix.parents[1]
    result = {r["id"]: r["estado_nativo"] for r in rows(matrix)}
    files = []
    for width in (1280, 1440):
        group = [f"producto/{name}-{width}.png" for name in ("escena", "arte", "animacion", "rig")]
        images = [(root / f).read_bytes() for f in group]
        if len(set(images)) != 1 or not images[0].startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("Reassess workspace switching")
        files.extend(group)
    log = (root / "edicion/acciones.txt").read_text(encoding="utf-8")
    movement = log.split("01-inicial")[1].split("03-deshacer")[0]
    if (re.findall(r"^Tecla (\S+)", movement.split("02-teclado")[0], re.M) != ["Right", "Shift_L+Right", "Up"]
            or "borrador {'x': -259.0, 'y': -115.0}" not in movement):
        raise ValueError("Reassess keyboard translation")
    if result["UI-C02"] != "FALLO" or result["UI-S09"] != "PASS":
        raise ValueError("GUI matrix changed")
    if not (root / "edicion/02-teclado.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Missing keyboard screenshot")
    return {"UI-C02": {"status": "FAIL", "evidenceRefs": files},
            "UI-S09": {"status": "PASS", "evidenceRefs": ["edicion/acciones.txt", "edicion/02-teclado.png"]}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "criteria_csv", "matrix"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    proposed, effective = read_scope(args.repo, args.criteria_csv)
    coverage = Counter()
    for row in rows(args.criteria_csv):
        cid = row["clave"] + "#" + row["criterio"]
        outcome = "matched" if effective.get(cid) == proposed[cid] else "unmatched"
        coverage[f"{row['origen']}_{outcome}"] += 1
    print(json.dumps({"coverage": coverage, **closures(args.repo), "ui": gui(args.matrix)}, indent=2))


if __name__ == "__main__":
    main()
