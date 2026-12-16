"""Compila una presentación breve en escenas locales. No escribe ni importa NextDraw."""
import argparse
import json
import re
import sys
from pathlib import Path
from zlib import crc32

WIDTH, HEIGHT = 1600, 900
BODY = [40, 224, 1560, 760]
NAVY, INK, SLATE, TEAL = "#102C40", "#142F43", "#41596B", "#006C63"
BACKGROUND = {"paper": "#F8F9F6", "white": "#FFFFFF", "navy": NAVY}
PALETTE = (("#204DB4", "#E6EEFF"), (TEAL, "#DBF2EA"), ("#A13B22", "#FCE9DD"))
COMMON = {"id", "kind", "title", "lead", "section", "footer", "margin", "background"}
KINDS = {"cover": set(), "cards": {"cards", "columns", "connections"},
         "table": {"headers", "rows"}, "rows": {"rows"}}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, allowed, path):
    require(isinstance(obj, dict), f"{path} requiere un objeto")
    extra = obj.keys() - allowed
    require(not extra, f"{path} tiene campos desconocidos {sorted(extra)}")


def array(value, path, low, high):
    require(isinstance(value, list) and low <= len(value) <= high,
            f"{path} requiere una lista de {low} a {high} entradas")
    return value


def key(value, path):
    require(isinstance(value, str) and re.fullmatch("[a-z][a-z0-9-]{0,31}", value),
            f"{path} requiere un ID [a-z][a-z0-9-] de 1 a 32 caracteres")
    return value


def label(value, path):
    require(isinstance(value, str) and value.strip() and len(value) <= 4096
            and not re.search(r"[\x00-\x09\x0b-\x1f\x7f-\x9f\ud800-\udfff]", value),
            f"{path} requiere entre 1 y 4096 caracteres de texto visible, sin tabuladores")
    return value


def load_fonts(directory):
    try:
        from PIL import ImageFont
    except ImportError:
        raise ValueError("Se necesita Pillow para medir los textos con Python 3") from None
    roots = [Path(directory)] if directory else [
        Path("/usr/share/fonts/truetype/liberation"), Path("/usr/share/fonts/truetype/liberation2"),
        Path("/usr/share/fonts/liberation-sans"), Path("/usr/share/fonts/liberation")]
    names = ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf")
    for root in roots:
        if all((root / name).is_file() for name in names):
            fonts = [ImageFont.truetype(str(root / name), 200) for name in names]
            require(hasattr(fonts[0], "getlength"), "Se necesita Pillow 8 o posterior para medir los textos")
            require([font.getname() for font in fonts] == [("Liberation Sans", "Regular"),
                                                            ("Liberation Sans", "Bold")],
                    "Se necesitan las variantes Regular y Bold de Liberation Sans")
            return fonts
    raise ValueError("Usa --font-dir con LiberationSans-Regular.ttf y LiberationSans-Bold.ttf")


def seed(identifier):
    return crc32(identifier.encode("ascii")) & 0x7fffffff


class Slide:
    def __init__(self, spec, fonts):
        self.spec, self.fonts = spec, fonts
        self.id = spec["id"]
        self.margin = spec.get("margin", 76)
        require(type(self.margin) is int and 56 <= self.margin <= 140,
                f"{self.id}.margin debe ser un entero de 56 a 140")
        self.available = WIDTH - 2 * self.margin
        self.elements, self.bold, self.edges = [], [], []
        self.cover = spec["kind"] == "cover"
        bg = spec.get("background", "navy" if self.cover else "paper")
        require(isinstance(bg, str) and bg in BACKGROUND, f"{self.id}.background admite paper, white o navy")
        dark = bg == "navy"
        self.ink, self.muted, self.accent, self.rule = (
            ("#FFFFFF", "#DAE6EB", "#69E7C3", "#548092") if dark else (INK, SLATE, TEAL, "#CCDADD"))
        self.element("paper", "rectangle", None, 0, 0, WIDTH, HEIGHT, backgroundColor=BACKGROUND[bg])

    def uid(self, local):
        return f"{self.id}__{local}"

    def element(self, name, kind, group, x, y, w, h, **style):
        identifier = self.uid(name)
        require(0 <= x < x + w <= WIDTH and 0 <= y < y + h <= HEIGHT, f"{identifier} fuera del marco")
        item = dict(id=identifier, type=kind, x=round(x, 3), y=round(y, 3),
                    width=round(w, 3), height=round(h, 3), seed=seed(identifier),
                    angle=0, roughness=0, roundness=None, fillStyle="solid",
                    strokeColor="transparent", strokeWidth=1, backgroundColor="transparent",
                    frameId=self.uid("frame"))
        if group:
            item["groupIds"] = [self.uid("group-" + group)]
        item.update(style)
        self.elements.append(item)
        return identifier

    def lines(self, name, text, size, bold, width):
        # Reserva el máximo de la variante del editable y la vista de proyección.
        def measure(row):
            return max(font.getlength(row) for font in self.fonts[:1 + bold]) * size / 200

        result = []
        for paragraph in label(text, self.id + "." + name).split("\n"):
            row, length = "", 0
            for word in paragraph.split():
                trial = f"{row} {word}" if row else word
                measured = measure(trial)
                if row and measured > width - 10:
                    result.append((row, length))
                    trial, measured = word, measure(word)
                row, length = trial, measured
                require(0 < length <= width - 10,
                        f"{self.id}.{name} mide {length:.1f} px de ancho, disponibles {width - 10:.1f}. "
                        "Acorta la palabra o añade un salto.")
            result.append((row, length))
        return result

    def block(self, group, x, y, w, h, parts, centered=False, gap=12):
        # Cada línea es un texto editable. El ancla nativa se mantiene arriba a la izquierda.
        layout = []
        total = 0
        for name, value, size, color, bold in parts:
            rows = self.lines(name, value, size, bold, w)
            total += size * 1.25 * len(rows) + (gap if layout else 0)
            require(total <= h, f"{self.id}.{name} requiere {total:.1f} px de alto para un ancho "
                    f"de {w - 10:.1f} px, disponibles {h:.1f} de alto. Acorta el texto o divide la lámina.")
            layout.append((name, rows, size, color, bold))
        top = y + (h - total) / 2
        for name, rows, size, color, bold in layout:
            for n, (line, length) in enumerate(rows):
                if line:
                    left = x + (w - length) / 2 if centered else x
                    identifier = self.element(f"{name}-{n}", "text", group, left, top,
                                              length + 5, size * 1.25, text=line, fontFamily=9,
                                              fontSize=size, strokeColor=color, autoResize=False,
                                              lineHeight=1.25, textAlign="left", verticalAlign="top")
                    if bold:
                        self.bold.append(identifier)
                top += size * 1.25
            top += gap

    def headings(self):
        spec, x, w = self.spec, self.margin, self.available
        if "section" in spec:
            self.block("heading", x, 38, w, 34, [("section", spec["section"], 22, self.accent, True)])
        parts = [("title", spec.get("title"), 76 if self.cover else 50, self.ink, True)]
        if "lead" in spec:
            parts.append(("lead", spec["lead"], 38 if self.cover else 28, self.muted, False))
        if self.cover:
            self.block("heading", x, 120, w, 620, parts, gap=32)
        else:
            self.block("heading", x, 78 if "section" in spec else 32, w,
                       140 if "section" in spec else 186, parts)
        if "footer" in spec:
            self.element("footer-rule", "rectangle", "footer", x, 790, w, 2, backgroundColor=self.rule)
            self.block("footer", x, 802, w, 66, [("footer", spec["footer"], 25, self.accent, True)])

    def cards(self):
        cards = array(self.spec.get("cards"), self.id + ".cards", 1, 9)
        cols = self.spec.get("columns", min(len(cards), 3))
        require(type(cols) is int and 1 <= cols <= min(len(cards), 3) and len(cards) <= 3 * cols,
                f"{self.id}.columns requiere de 1 a 3 columnas y un máximo de 3 filas")
        rows = (len(cards) + cols - 1) // cols
        width = (self.available - (cols - 1) * 90) / cols
        height = {1: 282, 2: 204, 3: 132}[rows]
        ids = {}
        for i, card in enumerate(cards):
            path = f"{self.id}.cards[{i}]"
            fields(card, {"id", "title", "body"}, path)
            ref = key(card.get("id"), path + ".id")
            require(ref not in ids, f"{path} repite el ID {ref}")
            name = "card-" + ref
            x = self.margin + (i % cols) * (width + 90)
            y = 492 + (i // cols - (rows - 1) / 2) * (height + 56) - height / 2
            ink, fill = PALETTE[i % len(PALETTE)]
            ids[ref] = self.element(name, "rectangle", name, x, y, width, height,
                                    backgroundColor=fill, roundness={"type": 3, "value": 16})
            parts = [(name + ".title", card.get("title"), 33 if rows < 3 else 29, ink, True)]
            if "body" in card:
                parts.append((name + ".body", card["body"], 26 if rows < 3 else 23, INK, False))
            self.block(name, x + 20, y + 14, width - 40, height - 28, parts,
                       centered=True, gap=8 if rows == 3 else 12)
        pairs = set()
        for i, pair in enumerate(array(self.spec.get("connections", []), self.id + ".connections", 0, 32)):
            path = f"{self.id}.connections[{i}]"
            a, b = array(pair, path, 2, 2)
            require(all(isinstance(v, str) and v in ids for v in pair) and a != b,
                    f"{path} requiere dos tarjetas existentes distintas, recibidas {pair!r}")
            require((a, b) not in pairs, f"{path} repite la conexión {a} → {b}")
            pairs.add((a, b))
            edge = self.uid("edge-" + a + "_" + b)
            self.edges.append(dict(id=edge, sourceId=ids[a], targetId=ids[b], seed=seed(edge),
                                   style=dict(strokeColor=self.accent, strokeWidth=4, roughness=0)))

    def matrix(self):
        table = self.spec["kind"] == "table"
        rows = array(self.spec.get("rows"), self.id + ".rows", 1, 5)
        headers = array(self.spec.get("headers"), self.id + ".headers", 2, 5) if table else []
        count = len(headers) if table else 2
        spans = [1 / count] * count if table else [.33, .67]
        top = 240
        height = (504 - (90 if table else 0)) / len(rows)
        for i, row in enumerate(([headers] if table else []) + rows):
            header = table and i == 0
            name = "headers" if header else "rows-" + str(i - int(table))
            array(row, self.id + "." + name, count, count)
            x, h = self.margin, 90 if header else height
            for j, value in enumerate(row):
                w = self.available * spans[j]
                color = self.accent if header or (not table and j == 0) else self.ink
                size = (28 if header else 26) if table else (32 if j == 0 else 28)
                self.block(name, x, top + 5, w - 20, h - 10,
                           [(f"{name}-col-{j}", value, size, color, header or j == 0)])
                x += w
            top += h
            if i + 1 < len(rows) + int(table):
                self.element(name + "-rule", "rectangle", name, self.margin, top - 1, self.available,
                             2, backgroundColor=self.rule)

    def build(self):
        self.headings()
        if self.spec["kind"] == "cards":
            self.cards()
        elif not self.cover:
            self.matrix()
        frame = self.uid("frame")
        self.elements.append(dict(type="frame", id=frame, name=" ".join(self.spec["title"].split()),
                                  x=0, y=0, width=WIDTH, height=HEIGHT, seed=seed(frame),
                                  strokeColor="transparent"))
        omitted = [] if self.cover else [self.uid("group-heading")]
        if not self.cover and "footer" in self.spec:
            omitted.append(self.uid("group-footer"))
        return dict(id=self.id, scene=dict(type="excalidraw", version=2, elements=self.elements),
                    connections=self.edges, bold=self.bold, backgroundId=self.uid("paper"),
                    omitGroups=omitted, body=[0, 0, WIDTH, HEIGHT] if self.cover else BODY)


def compile_deck(spec, font_dir=None):
    fields(spec, {"slides"}, "documento")
    items = array(spec.get("slides"), "slides", 1, 64)
    fonts = load_fonts(font_dir)
    slides, ids = [], set()
    for i, slide in enumerate(items):
        path = f"slides[{i}]"
        require(isinstance(slide, dict), path + " requiere un objeto")
        name = key(slide.get("id"), path + ".id")
        require(name not in ids, path + " repite el ID " + name)
        ids.add(name)
        kind = slide.get("kind")
        require(isinstance(kind, str) and kind in KINDS, f"{name}.kind admite {', '.join(KINDS)}")
        fields(slide, COMMON | KINDS[kind], name)
        slides.append(Slide(slide, fonts).build())
    return dict(slides=slides, warnings=[])


def unique_pairs(items):
    result = {}
    for field, value in items:
        require(field not in result, f"Campo repetido {field!r}")
        result[field] = value
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--font-dir")
    args = parser.parse_args()
    try:
        with args.input.open("rb") as stream:
            raw = stream.read(2097153)
        require(len(raw) <= 2097152, "La entrada supera 2 MiB")
        document = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs)
        print(json.dumps(compile_deck(document, args.font_dir), separators=(",", ":")))
    except (OSError, ValueError, RecursionError) as error:
        parser.exit(2, f"{str(error)[:512]}\n")
