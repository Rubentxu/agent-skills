"""Render optional standalone design drafts. No provider calls or side effects."""
import argparse
import json
from pathlib import Path


def check(ok, field):
    if not ok:
        raise ValueError(field)


def valid(value):
    return isinstance(value, str) and bool(value.strip())


def project(d, mode="markdown"):
    groups = {"anchors": "Anclajes", "required": "Restricciones", "design": "Diseño recomendado",
              "steps": "Secuencia", "questions": "Preguntas pendientes"}
    keys = set(groups) | {"title", "scope", "outcome", "criteria", "references", "done"}
    check(isinstance(d, dict) and set(d) == keys, "campos inesperados o ausentes")
    for key in ("title", "scope", "outcome"):
        check(valid(d[key]), key)
    for key in (*groups, "references", "done"):
        rows = d[key]
        check(isinstance(rows, list) and all(map(valid, rows)), key)
        check(rows or key in ("questions", "references", "done"), key)
    check(isinstance(d["criteria"], list) and d["criteria"], "criteria")
    body = [d["outcome"], d["scope"]]
    for key, label in groups.items():
        if d[key]:
            body.append("## " + label + "\n" + "\n".join("- " + v for v in d[key]))
    ids, ac, probes = set(), [], []
    for c in d["criteria"]:
        check(isinstance(c, dict) and set(c) == {"id","expect","reject","proof"}
              and all(map(valid,c.values())), "criterio incompleto")
        ident = c["id"].strip()
        check(ident.casefold() not in ids, "id duplicado")
        ids.add(ident.casefold())
        ac.append(ident + " · " + c["expect"])
        probes.append(f"- {ident} · Descartar {c['reject']} Verificar mediante esta acción. {c['proof']}")
    body.append("## Comprobaciones previstas\n" + "\n".join(probes))
    description = "\n\n".join(body)
    if mode == "markdown":
        result = ["# " + d["title"], description]
        for label, rows in (("Aceptación", ac), ("DoD adicional", d["done"]), ("Referencias", d["references"])):
            if rows:
                result.append("## " + label + "\n" + "\n".join("- " + v for v in rows))
        return "\n\n".join(result)
    check(mode == "hodei-preview", "modo")
    check(len(d["title"]) <= 200 and len(description) <= 10000, "límite de título o cuerpo")
    for item in ac + d["done"] + d["references"]:
        check(len(item) <= 500 and len(item.splitlines()) == 1 and not item.endswith(("\n","\r"))
              and "\n" not in item and "\r" not in item, "longitud o salto de línea")
    return {"previewOnly": True, "openQuestions": d["questions"],
            "fields": {"title": d["title"], "description": description,
                       "acceptanceCriteria": ac, "definitionOfDoneAdd": d["done"],
                       "references": d["references"]}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("mode", choices=["markdown", "hodei-preview"])
    args = parser.parse_args()
    try:
        result = project(json.loads(args.source.read_text(encoding="utf-8")), args.mode)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(result if isinstance(result, str) else json.dumps(result, indent=2, ensure_ascii=False))
