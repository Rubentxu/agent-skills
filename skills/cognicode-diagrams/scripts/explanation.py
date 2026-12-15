#!/usr/bin/env python3
"""Guided explanation page generated from the derived workspace ledger.

    python3 scripts/explanation.py --workspace <ws> --out <file.html>
    python3 scripts/explanation.py --workspace <ws> --out <file.html> --notes <file.json> --lang en

The page is a self-contained HTML file (inline CSS, system fonts, no
scripts, no external assets) that explains, in plain language, what each
lens answers and what this workspace actually shows. Every factual row
cites the claim ids that support it. Existence of a container is
corroborated by the ledger; its role is always labelled as a reading.
C1 external actors are shown corroborated only when the ledger has
corroborated external elements in a C1 view; candidates supplied in the
notes file are readings, never corroborated facts, and the formal C1
stays UNKNOWN until corroboration exists.

The optional notes file (default: <ws>/evidence/explanation-notes.json
when present) carries the human readings the ledger cannot assert:

    {
      "roles": {"<symbol_id>": "role reading", ...},
      "chains": [{"label": "...", "steps": [
          {"from": "A", "to": "B", "claim_id": "R-1"}]}],
      "c1_candidates": ["reading", {"label": "...", "basis": "..."}],
      "unknown_boundaries": ["text", {"symbol": "X", "note": "..."}],
      "unknowns": ["text"],
      "project_sections": [{"title": "...",
          "source": {"file": "README.md", "section": "Modules"},
          "paragraphs": ["..."], "bullets": ["..."]}],
      "diagrams": [{"title": "...", "svg": "<svg ...>...</svg>"}]
    }

``project_sections`` are the analysed project's own declarations (purpose,
context, module responsibilities), harvested read-only from its docs. Each
carries a PROYECTO marker and a citation (file, and section when present);
a section without ``source.file`` is skipped, never rendered unattributed,
and a project declaration never becomes a GRAFO claim. ``diagrams`` svg
strings are researcher-authored trusted local input and render verbatim
under their titles; any <script> tag is stripped as belt-and-braces.

Reads only the derived workspace. Never reads the checkout.
"""
from __future__ import annotations

import argparse
from html import escape
import json
import os
import re
from pathlib import Path
import sys
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))

from symbol_labels import short_symbol_label

GENERATOR = "cognicode-diagrams-explanation"
LIMIT = 4 * 1024 * 1024

STRINGS = {
    "es": {
        "lang": "es",
        "title": "Página de explicación guiada",
        "subtitle": "Generada desde el ledger CogniCode del workspace. Los hechos citan sus afirmaciones; las lecturas van marcadas como tales.",
        "lens_guide": "Qué responde cada lente y qué muestra este workspace",
        "project_sections": "Lo que el proyecto declara",
        "project_marker": "PROYECTO",
        "project_source": "Fuente del proyecto",
        "diagrams": "Diagramas",
        "lens": "Lente",
        "question": "La pregunta llana que responde",
        "shows": "Qué muestra este workspace",
        "containers": "Contenedores demostrados (C2)",
        "containers_intro": "La existencia de cada contenedor está corroborada por el ledger. El papel de cada uno es una lectura: procede de los nombres y las llamadas, no de una afirmación corroborada.",
        "container": "Contenedor",
        "role_reading": "Papel (lectura, no hecho corroborado)",
        "claims": "Afirmaciones",
        "no_containers": "No hay vista de contenedores ni afirmaciones de entidad corroboradas en este workspace.",
        "chains": "Cadenas de componentes (C3)",
        "chains_intro": "El orden es el declarado en las relaciones del ledger; no es un orden de ejecución observado.",
        "step": "Paso",
        "relation": "Relación",
        "no_chains": "No hay relaciones corroboradas registradas.",
        "c1": "Contexto (C1): frontera y actores externos",
        "c1_unknown": "UNKNOWN: no hay actores ni sistemas externos demostrados por el código en este workspace. No se inventa ninguno.",
        "c1_corroborated": "Elementos externos corroborados por el ledger:",
        "c1_candidates_intro": "Candidatos surgidos de la evidencia de frontera (puntos de entrada, servidores, lectores de configuración). Son lecturas: NO están corroborados y el C1 formal sigue UNKNOWN hasta que exista una afirmación corroborada.",
        "c1_candidate": "Candidato (lectura, sin corroborar)",
        "not_known": "Lo que no se sabe",
        "holes": "Huecos de las vistas",
        "boundary_gaps": "Contenedores sin relaciones en la vista (frontera sin cosechar o desconocida)",
        "unknown_boundaries": "Fronteras declaradas desconocidas en las notas",
        "unknowns": "Desconocidos declarados en las notas",
        "nothing_unknown": "Las vistas no declaran huecos ni fronteras sin relaciones, y las notas no declaran desconocidos.",
        "pending": "Pendientes declarados (solo se muestran si las notas o la cobertura los declaran)",
        "traceability": "Trazabilidad: artefactos del workspace",
        "artifact": "Artefacto",
        "reading_label": "Lectura",
        "unknown_label": "UNKNOWN",
    },
    "en": {
        "lang": "en",
        "title": "Guided explanation page",
        "subtitle": "Generated from the workspace CogniCode ledger. Facts cite their claims; readings are labelled as such.",
        "lens_guide": "What each lens answers and what this workspace shows",
        "project_sections": "What the project declares",
        "project_marker": "PROJECT",
        "project_source": "Project source",
        "diagrams": "Diagrams",
        "lens": "Lens",
        "question": "The plain question it answers",
        "shows": "What this workspace shows",
        "containers": "Demonstrated containers (C2)",
        "containers_intro": "Each container's existence is corroborated by the ledger. Its role is a reading: it comes from names and calls, not from a corroborated claim.",
        "container": "Container",
        "role_reading": "Role (reading, not a corroborated fact)",
        "claims": "Claims",
        "no_containers": "No containers view and no corroborated entity claims in this workspace.",
        "chains": "Component chains (C3)",
        "chains_intro": "The order is the one declared by the ledger relations; it is not an observed execution order.",
        "step": "Step",
        "relation": "Relation",
        "no_chains": "No corroborated relations recorded.",
        "c1": "Context (C1): boundary and external actors",
        "c1_unknown": "UNKNOWN: no external actors or systems are demonstrated by code in this workspace. None is invented.",
        "c1_corroborated": "External elements corroborated by the ledger:",
        "c1_candidates_intro": "Candidates arising from boundary evidence (entrypoints, servers, configuration readers). They are readings: NOT corroborated, and formal C1 stays UNKNOWN until a corroborated claim exists.",
        "c1_candidate": "Candidate (reading, uncorroborated)",
        "not_known": "What is not known",
        "holes": "View holes",
        "boundary_gaps": "Containers with no relations in the view (unharvested or unknown boundary)",
        "unknown_boundaries": "Boundaries declared unknown in the notes",
        "unknowns": "Unknowns declared in the notes",
        "nothing_unknown": "The views declare no holes or relation-less containers, and the notes declare no unknowns.",
        "pending": "Declared pending items (shown only when the notes or coverage declare them)",
        "traceability": "Traceability: workspace artifacts",
        "artifact": "Artifact",
        "reading_label": "Reading",
        "unknown_label": "UNKNOWN",
    },
}

# Curated plain-language questions per lens row. The C4 rows take their
# purpose from the lens registry when it is readable; the editorial,
# atlas and moldable rows are projections, not lenses, and carry their
# curated purpose here.
LENS_QUESTIONS = {
    "es": {
        "c1": "¿Quién está fuera del sistema y qué frontera los separa de lo demostrado dentro?",
        "c2": "¿Qué unidades ejecutables separadas existen de verdad, y qué almacén guarda qué?",
        "c3": "¿Qué piezas colaboran dentro de una unidad, y quién llama a quién?",
        "editorial": "¿Cómo se ve la topología ya demostrada, en una imagen legible?",
        "atlas": "¿Dónde está cada afirmación, su evidencia y cada proyección generada?",
        "moldable": "¿Qué significa cada símbolo en el lenguaje del dominio, con su ficha?",
    },
    "en": {
        "c1": "Who is outside the system, and what boundary separates them from what is demonstrated inside?",
        "c2": "Which separate executable units really exist, and what does each store keep?",
        "c3": "Which pieces collaborate inside one unit, and who calls whom?",
        "editorial": "How does the already demonstrated topology look, in one readable picture?",
        "atlas": "Where is each claim, its evidence and each generated projection?",
        "moldable": "What does each symbol mean in domain language, with its card?",
    },
}


class ExplanationError(ValueError):
    """The workspace or the notes cannot produce an honest page."""


def _load_json(path: Path, what: str) -> dict | list:
    if any(part.is_symlink() for part in (path, *path.parents)):
        raise ExplanationError(f"enlace simbólico en la ruta de {what}")
    if not path.is_file() or path.stat().st_size > LIMIT:
        raise ExplanationError(f"{what} ausente o demasiado grande: {path.name}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ExplanationError(f"{what} ilegible: {exc}") from exc


def _records(data, key: str) -> list:
    """Ledger files: list, or object wrapping the list under ``key``."""
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and isinstance(data.get(key), list):
        return data[key]
    raise ExplanationError(f"el ledger no declara la lista {key}")


def _text(value) -> str | None:
    return value if isinstance(value, str) and value.strip() else None


def _note_text(entry) -> str | None:
    """One notes entry as plain text: string, or object with a label field."""
    if isinstance(entry, str):
        return entry.strip() or None
    if isinstance(entry, dict):
        for field in ("text", "label", "note", "symbol"):
            text = _text(entry.get(field))
            if text:
                extra = _text(entry.get("note")) if field != "note" else None
                return f"{text}: {extra}" if extra and extra != text else text
        reading = _text(entry.get("reading")) or _text(entry.get("role"))
        if reading:
            return reading
        name = _text(entry.get("name"))
        reason = _text(entry.get("reason"))
        if name and reason:
            return f"{name}: {reason}"
        if name or reason:
            return name or reason
    return None


def _note_list(notes: dict, key: str) -> list[str]:
    raw = notes.get(key)
    if not isinstance(raw, list):
        return []
    return [text for text in (_note_text(e) for e in raw) if text]


def load_notes(workspace: Path, notes_path: Path | None) -> dict:
    """The notes object, or {} when no notes file exists at the default path."""
    path = notes_path
    if path is None:
        path = workspace / "evidence" / "explanation-notes.json"
        if not path.is_file():
            return {}
    data = _load_json(path, "notas de explicación")
    if not isinstance(data, dict):
        raise ExplanationError("las notas de explicación deben ser un objeto JSON")
    return data


def load_views(workspace: Path) -> dict[str, dict]:
    """Derived C4 views by name, when present. A bad view is skipped, not fatal:
    the page still explains the ledger, and the traceability list shows
    only what was read."""
    folder = workspace / "lenses" / "c4" / "views"
    views: dict[str, dict] = {}
    if not folder.is_dir():
        return views
    for path in sorted(folder.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            continue
        if isinstance(data, dict):
            views[path.stem] = data
    return views


def registry_purposes() -> dict[str, str]:
    """Lens purposes from the skill registry, when readable."""
    path = Path(__file__).resolve().parent.parent / "references" / "lens-registry.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return {}
    purposes: dict[str, str] = {}
    for lens in data.get("lenses", []) if isinstance(data, dict) else []:
        if isinstance(lens, dict):
            purpose = _text(lens.get("purpose"))
            if purpose and isinstance(lens.get("id"), str):
                purposes[lens["id"]] = purpose
    return purposes


def project_name(workspace: Path) -> str:
    manifest = workspace / "workspace.json"
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        data = None
    if isinstance(data, dict):
        repo = data.get("repository")
        if isinstance(repo, dict):
            name = _text(repo.get("name"))
            if name:
                return name
    return workspace.name


def _element_label(element: dict) -> str:
    """Short visible label: the view's short_label wins, else a derivation
    from the recorded location, else the technical id itself."""
    short = _text(element.get("short_label"))
    if short:
        return short
    symbol = str(element.get("id", ""))
    location = element.get("location")
    path = location.get("path") if isinstance(location, dict) else None
    derived = short_symbol_label(symbol, str(path) if path else None)
    if derived and derived != symbol:
        return derived
    return _text(element.get("label")) or symbol


def _short_ref(ref) -> str:
    """Ledger reference shortened for reading; the full id stays in the ledger."""
    text = ref if isinstance(ref, str) else ""
    if "/" in text:
        short = short_symbol_label(text)
        if short and short != text:
            return short
    return text


def container_rows(workspace: Path, views: dict[str, dict], claims: list,
                   notes: dict) -> list[dict]:
    """Container rows: from the containers view when derived, else from
    container-kind elements of any view, else from entity claims."""
    roles = notes.get("roles") if isinstance(notes.get("roles"), dict) else {}

    def role_for(symbol: str, label: str, claim_ids: list) -> str | None:
        for key in (symbol, label, *claim_ids):
            role = _note_text(roles.get(key))
            if role:
                return role
        return None

    def rows_from(elements: list) -> list[dict]:
        rows = []
        for element in elements:
            if not isinstance(element, dict):
                continue
            symbol = str(element.get("id", ""))
            label = _element_label(element)
            claim_ids = [c for c in element.get("claim_ids", []) if isinstance(c, str)] \
                if isinstance(element.get("claim_ids"), list) else []
            rows.append({"label": label, "symbol": symbol,
                         "role": role_for(symbol, label, claim_ids),
                         "claim_ids": claim_ids})
        return rows

    containers_view = views.get("containers")
    if containers_view is not None:
        elements = containers_view.get("elements")
        chosen = [e for e in elements if isinstance(e, dict) and e.get("kind") == "container"] \
            if isinstance(elements, list) else []
        return rows_from(chosen)

    seen: dict[str, dict] = {}
    for view in views.values():
        elements = view.get("elements")
        if not isinstance(elements, list):
            continue
        for element in elements:
            if isinstance(element, dict) and element.get("kind") == "container":
                seen.setdefault(str(element.get("id", "")), element)
    if seen:
        return rows_from(list(seen.values()))

    rows = []
    for claim in claims:
        if not isinstance(claim, dict) or claim.get("kind") != "entity":
            continue
        symbol = _text(claim.get("symbol_id"))
        cid = _text(claim.get("claim_id")) or _text(claim.get("id"))
        if not symbol or not cid:
            continue
        derived = short_symbol_label(symbol)
        label = derived if derived and derived != symbol else symbol
        rows.append({"label": label, "symbol": symbol,
                     "role": role_for(symbol, label, [cid]),
                     "claim_ids": [cid]})
    return rows


def _step_parts(step: dict) -> dict:
    def pick(*fields):
        for field in fields:
            text = _text(step.get(field))
            if text:
                return text
        return ""
    cid = pick("claim_id", "claim")
    return {"from": pick("from", "from_symbol", "source"),
            "to": pick("to", "to_symbol", "target"),
            "kind": pick("kind", "relation") or "→",
            "claim_id": cid or None}


def chain_rows(claims: list, notes: dict) -> list[dict]:
    """Ordered steps: the notes chains when present, else every relation
    claim in recorded (ledger) order."""
    raw = notes.get("chains")
    if isinstance(raw, list) and raw:
        chains = []
        for chain in raw:
            if not isinstance(chain, dict):
                continue
            steps = chain.get("steps")
            if not isinstance(steps, list):
                continue
            parsed = [_step_parts(s) for s in steps if isinstance(s, dict)]
            if parsed:
                chains.append({"label": _text(chain.get("label")), "steps": parsed})
        if chains:
            return chains
    # Flat notes steps, when the file declares them without chains.
    raw_steps = notes.get("steps")
    if isinstance(raw_steps, list) and raw_steps:
        parsed = [_step_parts(s) for s in raw_steps if isinstance(s, dict)]
        if parsed:
            return [{"label": None, "steps": parsed}]
    steps = []
    for claim in claims:
        if not isinstance(claim, dict) or claim.get("kind") != "relation":
            continue
        cid = _text(claim.get("claim_id")) or _text(claim.get("id"))
        attrs = claim.get("attributes")
        kind = _text(attrs.get("kind")) if isinstance(attrs, dict) else None
        steps.append({"from": _text(claim.get("from_symbol")) or "",
                      "to": _text(claim.get("to_symbol")) or "",
                      "kind": kind or "→", "claim_id": cid})
    return [{"label": None, "steps": steps}] if steps else []


def c1_section(views: dict[str, dict], notes: dict) -> dict:
    """Corroborated externals come only from a C1 view's external elements;
    candidates are readings; with neither, the honest UNKNOWN."""
    corroborated = []
    for view in views.values():
        if view.get("question") != "C1":
            continue
        elements = view.get("elements")
        if not isinstance(elements, list):
            continue
        for element in elements:
            if isinstance(element, dict) and element.get("kind") in ("external_system", "system"):
                claim_ids = [c for c in element.get("claim_ids", []) if isinstance(c, str)] \
                    if isinstance(element.get("claim_ids"), list) else []
                corroborated.append({"label": _element_label(element),
                                     "claim_ids": claim_ids})
    raw = notes.get("c1_candidates")
    candidates: list[str] = []
    if isinstance(raw, list):
        candidates = [t for t in (_note_text(e) for e in raw) if t]
    return {"corroborated": corroborated, "candidates": candidates}


def _text_list(value) -> list[str]:
    if isinstance(value, str):
        return [value.strip()] if value.strip() else []
    if not isinstance(value, list):
        return []
    return [t for t in (_text(v) for v in value) if t]


def project_section_rows(notes: dict) -> list[dict]:
    """Project-declared sections (PROYECTO, never GRAFO): kept only with a
    source file citation; anything else is skipped, never unattributed."""
    raw = notes.get("project_sections")
    if not isinstance(raw, list):
        return []
    rows = []
    for entry in raw:
        if not isinstance(entry, dict):
            continue
        source = entry.get("source")
        if not isinstance(source, dict):
            continue
        file = _text(source.get("file"))
        if not file:
            continue
        rows.append({"title": _text(entry.get("title")),
                     "file": file,
                     "section": _text(source.get("section")),
                     "paragraphs": _text_list(entry.get("paragraphs")),
                     "bullets": _text_list(entry.get("bullets"))})
    return rows


_SCRIPT_BLOCK = re.compile(r"<script\b[^>]*>.*?</script\s*>",
                           re.IGNORECASE | re.DOTALL)
_SCRIPT_TAG = re.compile(r"</?script\b[^>]*>", re.IGNORECASE)


def _strip_scripts(svg: str) -> str:
    """Belt-and-braces: drop <script> blocks and stray script tags."""
    return _SCRIPT_TAG.sub("", _SCRIPT_BLOCK.sub("", svg))


def diagram_rows(notes: dict) -> list[dict]:
    """Researcher-authored diagrams: entries lacking title or svg are
    ignored; the svg renders verbatim (trusted local input) minus scripts."""
    raw = notes.get("diagrams")
    if not isinstance(raw, list):
        return []
    rows = []
    for entry in raw:
        if not isinstance(entry, dict):
            continue
        title = _text(entry.get("title"))
        svg = entry.get("svg")
        if not title or not isinstance(svg, str) or not svg.strip():
            continue
        rows.append({"title": title, "svg": _strip_scripts(svg)})
    return rows


def unknown_rows(views: dict[str, dict], notes: dict) -> dict:
    """View holes, boundary gaps and declared unknowns. Numbers shown are
    list lengths of material actually read, never invented counts."""
    holes: list[dict] = []
    gaps: list[dict] = []
    for name in sorted(views):
        view = views[name]
        raw_holes = view.get("holes")
        if isinstance(raw_holes, list):
            for hole in raw_holes:
                if isinstance(hole, dict):
                    holes.append({"view": name,
                                  "claim_id": _text(hole.get("claim_id")),
                                  "reason": _text(hole.get("reason")) or ""})
        raw_gaps = view.get("boundary_gaps")
        if isinstance(raw_gaps, list):
            for gap in raw_gaps:
                if isinstance(gap, dict):
                    claim_ids = [c for c in gap.get("claim_ids", []) if isinstance(c, str)] \
                        if isinstance(gap.get("claim_ids"), list) else []
                    gaps.append({"view": name,
                                 "label": _text(gap.get("short_label"))
                                 or _text(gap.get("label")) or _text(gap.get("id")) or "",
                                 "claim_ids": claim_ids})
                elif isinstance(gap, str) and gap.strip():
                    gaps.append({"view": name, "label": gap.strip(), "claim_ids": []})
    pending = notes.get("pending_counts") if isinstance(notes.get("pending_counts"), dict) else None
    unknowns_list = _note_list(notes, "unknowns")
    pending_note_text = _note_text(notes.get("pending_note"))
    if pending_note_text and pending_note_text not in unknowns_list:
        unknowns_list.append(pending_note_text)
    return {"holes": holes, "gaps": gaps,
            "unknown_boundaries": _note_list(notes, "unknown_boundaries"),
            "unknowns": unknowns_list,
            "pending": pending}


def sibling_artifacts(workspace: Path, out: Path) -> list[Path]:
    """Existing workspace files the page may link to, excluding itself."""
    found: list[Path] = []
    for relative in ("workspace.json", "evidence/claims.json",
                     "evidence/queries.json", "evidence/corroboration.json",
                     "evidence/explanation-notes.json"):
        path = workspace / relative
        if path.is_file():
            found.append(path)
    for folder in (workspace / "lenses" / "c4" / "views",
                   workspace / "lenses" / "c4" / "reports",
                   workspace / "lenses" / "c4" / "renders",
                   workspace / "lenses" / "c4" / "sources",
                   workspace / "navigation"):
        if folder.is_dir():
            found.extend(sorted(p for p in folder.rglob("*") if p.is_file()))
    out_resolved = out.resolve()
    return [p for p in found if p.resolve() != out_resolved]


def _view_elements(views: dict[str, dict], question: str | None = None,
                   kind: str | None = None) -> list[dict]:
    out = []
    for view in views.values():
        if question is not None and view.get("question") != question:
            continue
        elements = view.get("elements")
        if not isinstance(elements, list):
            continue
        for element in elements:
            if isinstance(element, dict) and (kind is None or element.get("kind") == kind):
                out.append(element)
    return out


def lens_guide_rows(workspace: Path, views: dict[str, dict], containers: list,
                    c1: dict, lang: str) -> list[dict]:
    """Six rows: curated question, registry purpose for the C4 lens, and
    what this workspace shows, derived only from views and files present."""
    purposes = registry_purposes()
    questions = LENS_QUESTIONS[lang]
    c4_purpose = purposes.get("c4", "")

    def claim_refs(elements: list) -> str:
        ids: list[str] = []
        for element in elements:
            raw = element.get("claim_ids")
            if isinstance(raw, list):
                ids.extend(c for c in raw if isinstance(c, str))
        seen: set[str] = set()
        unique = []
        for cid in ids:
            if cid not in seen:
                seen.add(cid)
                unique.append(cid)
        return ", ".join(unique)

    editorial_files = sorted(
        p.name for p in (workspace / "lenses" / "c4" / "renders").glob("*.editorial.html")) \
        if (workspace / "lenses" / "c4" / "renders").is_dir() else []
    moldable_files = sorted((workspace / "navigation" / "moldable").rglob("*.html")) \
        if (workspace / "navigation" / "moldable").is_dir() else []
    atlas_files = sorted(p.name for p in (workspace / "navigation").glob("*")) \
        if (workspace / "navigation").is_dir() else []

    if c1["corroborated"]:
        refs = ", ".join(cid for row in c1["corroborated"] for cid in row["claim_ids"])
        c1_shows = f"{len(c1['corroborated'])}: {refs}" if refs else str(len(c1["corroborated"]))
    elif c1["candidates"]:
        c1_shows = f"{len(c1['candidates'])} ({STRINGS[lang]['reading_label']})"
    else:
        c1_shows = STRINGS[lang]["unknown_label"]

    container_elements = _view_elements(views, kind="container")
    component_elements = _view_elements(views, kind="component")
    rows = [
        {"lens": "C1", "purpose": c4_purpose, "question": questions["c1"],
         "shows": c1_shows},
        {"lens": "C2",
         "purpose": c4_purpose, "question": questions["c2"],
         "shows": f"{len(containers)}: {claim_refs(container_elements)}"
         if container_elements else str(len(containers))},
        {"lens": "C3", "purpose": c4_purpose, "question": questions["c3"],
         "shows": f"{len(component_elements)}: {claim_refs(component_elements)}"
         if component_elements else "—"},
        {"lens": "editorial", "purpose": "", "question": questions["editorial"],
         "shows": ", ".join(editorial_files) if editorial_files else "—"},
        {"lens": "atlas", "purpose": "", "question": questions["atlas"],
         "shows": ", ".join(atlas_files) if atlas_files else "—"},
        {"lens": "moldable", "purpose": "", "question": questions["moldable"],
         "shows": f"{len(moldable_files)}" if moldable_files else "—"},
    ]
    return rows


def render(project: str, guide: list[dict], containers: list[dict],
           chains: list[dict], c1: dict, unknowns: dict,
           artifacts: list[str], lang: str, project_sections=None,
           diagrams=None) -> str:
    s = STRINGS[lang]
    esc = lambda v: escape(str(v), quote=True)  # noqa: E731

    def cite(ids) -> str:
        clean = [c for c in ids if isinstance(c, str) and c]
        return ", ".join(clean) if clean else "—"

    guide_rows = "".join(
        f"<tr><td><strong>{esc(r['lens'])}</strong>"
        + (f"<br><small>{esc(r['purpose'])}</small>" if r["purpose"] else "")
        + f"</td><td>{esc(r['question'])}</td><td>{esc(r['shows'])}</td></tr>"
        for r in guide)

    if containers:
        container_rows = "".join(
            "<tr>"
            f"<td>{esc(row['label'])}</td>"
            f"<td>{esc(s['reading_label'] + ': ' + row['role']) if row['role'] else '—'}</td>"
            f"<td>{esc(cite(row['claim_ids']))}</td>"
            "</tr>" for row in containers)
        containers_html = (
            f"<p>{esc(s['containers_intro'])}</p>"
            f"<table><thead><tr><th>{esc(s['container'])}</th>"
            f"<th>{esc(s['role_reading'])}</th><th>{esc(s['claims'])}</th></tr></thead>"
            f"<tbody>{container_rows}</tbody></table>")
    else:
        containers_html = f"<p>{esc(s['no_containers'])}</p>"

    if chains:
        parts = [f"<p>{esc(s['chains_intro'])}</p>"]
        for chain in chains:
            if chain.get("label"):
                parts.append(f"<h3>{esc(chain['label'])}</h3>")
            steps = "".join(
                f"<tr><td>{i + 1}</td>"
                f"<td>{esc(_short_ref(st['from']))} {esc(st['kind'])} {esc(_short_ref(st['to']))}</td>"
                f"<td>{esc(st['claim_id'] or '—')}</td></tr>"
                for i, st in enumerate(chain["steps"]))
            parts.append(
                f"<table class=\"steps\"><thead><tr><th>{esc(s['step'])}</th>"
                f"<th>{esc(s['relation'])}</th><th>{esc(s['claims'])}</th></tr></thead>"
                f"<tbody>{steps}</tbody></table>")
        chains_html = "".join(parts)
    else:
        chains_html = f"<p>{esc(s['no_chains'])}</p>"

    c1_parts = []
    if c1["corroborated"]:
        items = "".join(
            f"<li>{esc(row['label'])}: {esc(cite(row['claim_ids']))}</li>"
            for row in c1["corroborated"])
        c1_parts.append(f"<p>{esc(s['c1_corroborated'])}</p><ul>{items}</ul>")
    if c1["candidates"]:
        items = "".join(f"<li>{esc(s['reading_label'])}: {esc(c)}</li>"
                        for c in c1["candidates"])
        c1_parts.append(f"<p>{esc(s['c1_candidates_intro'])}</p><ul>{items}</ul>")
    if not c1["corroborated"] and not c1["candidates"]:
        c1_parts.append(f"<p>{esc(s['c1_unknown'])}</p>")
    elif not c1["corroborated"]:
        c1_parts.append(f"<p>{esc(s['c1_unknown'])}</p>")
    c1_html = "".join(c1_parts)

    unknown_parts = []
    if unknowns["holes"]:
        items = "".join(
            f"<li>{esc(h['claim_id'] or '—')} ({esc(h['view'])}): {esc(h['reason'])}</li>"
            for h in unknowns["holes"])
        unknown_parts.append(f"<h3>{esc(s['holes'])}</h3><ul>{items}</ul>")
    if unknowns["gaps"]:
        items = "".join(
            f"<li>{esc(g['label'])} ({esc(g['view'])}): {esc(cite(g['claim_ids']))}</li>"
            for g in unknowns["gaps"])
        unknown_parts.append(f"<h3>{esc(s['boundary_gaps'])}</h3><ul>{items}</ul>")
    if unknowns["unknown_boundaries"]:
        items = "".join(f"<li>{esc(t)}</li>" for t in unknowns["unknown_boundaries"])
        unknown_parts.append(f"<h3>{esc(s['unknown_boundaries'])}</h3><ul>{items}</ul>")
    if unknowns["unknowns"]:
        items = "".join(f"<li>{esc(t)}</li>" for t in unknowns["unknowns"])
        unknown_parts.append(f"<h3>{esc(s['unknowns'])}</h3><ul>{items}</ul>")
    if unknowns.get("pending"):
        items = "".join(f"<li>{esc(k)}: {esc(v)}</li>"
                        for k, v in sorted(unknowns["pending"].items()))
        unknown_parts.append(f"<h3>{esc(s['pending'])}</h3><ul>{items}</ul>")
    if not unknown_parts:
        unknown_parts.append(f"<p>{esc(s['nothing_unknown'])}</p>")
    unknowns_html = "".join(unknown_parts)

    marker = esc(s["project_marker"])
    project_blocks = []
    for row in project_sections or []:
        block = []
        if row["title"]:
            block.append(f"<h3>{esc(row['title'])} "
                         f'<span class="tag project">{marker}</span></h3>')
        block.extend(f"<p>{esc(p)}</p>" for p in row["paragraphs"])
        if row["bullets"]:
            items = "".join(f"<li>{esc(b)}</li>" for b in row["bullets"])
            block.append(f"<ul>{items}</ul>")
        citation = f"{esc(s['project_source'])}: {esc(row['file'])}"
        if row["section"]:
            citation += f" §{esc(row['section'])}"
        block.append(f"<p><small>"
                     f'<span class="tag project">{marker}</span> '
                     f"{citation}</small></p>")
        project_blocks.append("".join(block))
    project_html = (f"<h2>{esc(s['project_sections'])}</h2>"
                    + "".join(project_blocks)) if project_blocks else ""

    diagram_blocks = [
        f"<h3>{esc(row['title'])}</h3>{row['svg']}" for row in diagrams or []]
    diagrams_html = (f"<h2>{esc(s['diagrams'])}</h2>"
                     + "".join(diagram_blocks)) if diagram_blocks else ""

    artifact_items = "".join(
        f'<li><a href="{esc(href)}">{esc(label)}</a></li>'
        for label, href in artifacts)
    trace_html = f"<ul>{artifact_items}</ul>" if artifact_items else "<p>—</p>"

    return f"""<!doctype html>
<html lang="{esc(s['lang'])}"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(project)} — {esc(s['title'])}</title>
<style>
body{{margin:0;background:#f8f7f3;color:#202b39;font:15px system-ui,sans-serif;line-height:1.5}}
main{{max-width:960px;margin:32px auto;padding:0 22px}}
h1{{font-size:26px;margin-bottom:4px}}h2{{font-size:19px;margin-top:36px}}h3{{font-size:16px}}
table{{border-collapse:collapse;width:100%}}
td,th{{border-bottom:1px solid #d5d5d0;padding:9px;text-align:left;vertical-align:top;overflow-wrap:anywhere}}
th{{border-bottom:2px solid #293241}}
small{{color:#516173}}a{{color:#1d4e89}}
.steps td:first-child,.steps th:first-child{{width:2.8em;white-space:nowrap}}
.tag{{font-size:11px;font-weight:700;padding:1px 6px;border-radius:8px;background:#293241;color:#fff;vertical-align:middle}}
.tag.project{{background:#7a4a12}}
svg{{max-width:100%;height:auto}}
</style></head><body><main>
<h1>{esc(project)}</h1>
<p>{esc(s['subtitle'])}</p>
<h2>{esc(s['lens_guide'])}</h2>
<table><thead><tr><th>{esc(s['lens'])}</th><th>{esc(s['question'])}</th><th>{esc(s['shows'])}</th></tr></thead>
<tbody>{guide_rows}</tbody></table>
{project_html}
{diagrams_html}
<h2>{esc(s['containers'])}</h2>
{containers_html}
<h2>{esc(s['chains'])}</h2>
{chains_html}
<h2>{esc(s['c1'])}</h2>
{c1_html}
<h2>{esc(s['not_known'])}</h2>
{unknowns_html}
<h2>{esc(s['traceability'])}</h2>
{trace_html}
</main></body></html>
"""


def generate(workspace: Path, out: Path, notes_path: Path | None = None,
             lang: str = "es") -> dict:
    if lang not in STRINGS:
        raise ExplanationError(f"idioma no admitido: {lang}")
    workspace = workspace.expanduser().resolve()
    if not workspace.is_dir():
        raise ExplanationError(f"workspace ausente: {workspace}")
    claims_data = _load_json(workspace / "evidence" / "claims.json", "ledger de afirmaciones")
    _load_json(workspace / "evidence" / "queries.json", "ledger de consultas")
    claims = _records(claims_data, "claims")
    notes = load_notes(workspace, notes_path)
    views = load_views(workspace)
    containers = container_rows(workspace, views, claims, notes)
    chains = chain_rows(claims, notes)
    project_sections = project_section_rows(notes)
    diagrams = diagram_rows(notes)
    c1 = c1_section(views, notes)
    unknowns = unknown_rows(views, notes)
    guide = lens_guide_rows(workspace, views, containers, c1, lang)
    found = sibling_artifacts(workspace, out)
    base = out.resolve().parent
    artifacts = []
    for path in found:
        relative = os.path.relpath(path, base).replace(os.sep, "/")
        artifacts.append((str(path.relative_to(workspace))
                          if path.is_relative_to(workspace) else path.name,
                          quote(relative, safe="/.-_~")))
    page = render(project_name(workspace), guide, containers, chains, c1,
                  unknowns, artifacts, lang,
                  project_sections=project_sections, diagrams=diagrams)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    return {"status": "EXPLANATION_GENERATED", "generator": GENERATOR,
            "out": str(out), "lang": lang,
            "containers": len(containers),
            "chains": sum(len(c["steps"]) for c in chains),
            "c1_candidates": len(c1["candidates"]),
            "project_sections": len(project_sections),
            "diagrams": len(diagrams),
            "holes": len(unknowns["holes"]),
            "boundary_gaps": len(unknowns["gaps"])}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True, type=Path,
                        help="workspace derivado (raiz del HOME de cognicode-diagrams)")
    parser.add_argument("--out", required=True, type=Path,
                        help="fichero HTML de salida (autocontenido)")
    parser.add_argument("--notes", type=Path, default=None,
                        help="notas de explicación; por defecto evidence/explanation-notes.json si existe")
    parser.add_argument("--lang", default="es", choices=("es", "en"),
                        help="idioma de la interfaz (por defecto es)")
    args = parser.parse_args(argv)
    try:
        result = generate(args.workspace, args.out, args.notes, args.lang)
    except (ExplanationError, OSError) as exc:
        print(json.dumps({"status": "BLOCKED", "error": str(exc)}, ensure_ascii=False),
              file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
