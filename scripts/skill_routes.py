#!/usr/bin/env python3
"""Consulta enlaces locales de una skill sin ejecutar sus herramientas."""
import argparse
import json
from pathlib import Path
import re
import unicodedata

SKILLS = Path(__file__).resolve().parents[1] / "skills"
LINK = re.compile(r"(?<!!)\[([^\]\n]+)\]\(([^)\s]+)\)")


def words(text):
    return set(re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKD", text.casefold())
                          .encode("ascii", "ignore").decode()))


def routes(skill, query="", seen=(), limit=3):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", skill):
        raise ValueError("Nombre de skill inválido")
    root = SKILLS / skill
    entry = root / "SKILL.md"
    if root.is_symlink() or entry.is_symlink() or not entry.is_file():
        raise ValueError("Skill desconocida")
    terms = words(query)
    if query and not terms:
        raise ValueError("Consulta sin términos")
    links = {}
    def collect(doc):
        for label, href in LINK.findall(doc.read_text(encoding="utf-8")):
            if ":" in href or href.startswith(("/", "#", "~")):
                continue
            path, sep, fragment = href.partition("#")
            target = (doc.parent / path).resolve()
            if not target.is_relative_to(root) or not target.is_file() or target == entry:
                continue
            key = target.relative_to(root).as_posix()
            if doc == entry and terms and target.name.startswith("when-") and target.suffix == ".md":
                guides.append(target)
            if key in seen or key in links or not terms <= words(label + " " + key):
                continue
            links[key] = {"rel": key.rsplit(".", 1)[0], "title": label,
                          "href": key + sep + fragment}
    guides = []
    collect(entry)
    for guide in guides:
        if len(links) >= limit:
            break
        collect(guide)
    return list(links.values())[:limit]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill")
    parser.add_argument("--query", default="", help="Términos del título o ruta")
    parser.add_argument("--seen", action="append", default=[], help="Ruta ya leída, sin fragmento")
    parser.add_argument("--limit", type=int, default=3, choices=range(1, 21))
    args = parser.parse_args()
    try:
        result = routes(args.skill, args.query, args.seen, args.limit)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps({"skill": args.skill, "links": result}, ensure_ascii=False))


if __name__ == "__main__":
    main()
