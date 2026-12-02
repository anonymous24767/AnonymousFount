"""Compile the Afterimage source into desktop fonts, webfonts and theme assets."""

from functools import cache
from pathlib import Path
import json
import math
import unicodedata

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.basePen import BasePen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from shapely import BufferCapStyle, BufferJoinStyle, Polygon, box, unary_union
from shapely.affinity import affine_transform, scale, translate
from shapely.geometry import LineString
from shapely.geometry.polygon import orient

from alphabet import GLYPHS, MARKS
from collection import FACES

ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = ROOT / "fonts"
UNITS_PER_EM = 1000
OUTLINE_SCALE = 6.1
FIXED_TIMESTAMP = 3879014400  # 2026-12-02, in seconds from the OpenType epoch
EXTRA_CHARS = "¡¿¢©®™§¶ "
EXTRA_PATHS = {
    "¡": (0, "M0 70 h0.1 M0 40 V-31"),
    "¿": (49, "M49 -15 C42 -38 0 -37 0 -12 C0 7 26 10 26 35 M26 70 h0.1"),
    "¢": (50, "M50 58 C39 77 14 77 4 56 C-2 43 -1 22 8 10 C19 -5 39 -3 50 11 M26 -10 V80"),
    "©": (91, "M45 0 C-15 0 -15 100 45 100 C105 100 105 0 45 0 Z M65 64 C53 86 26 73 26 50 C26 27 53 14 65 35"),
    "®": (91, "M45 0 C-15 0 -15 100 45 100 C105 100 105 0 45 0 Z M30 25 V75 H46 C68 75 68 51 46 51 H30 M46 51 64 25"),
    "™": (71, "M0 100 H26 M13 100 V68 M37 68 V100 L54 78 71 100 V68"),
    "§": (48, "M46 88 C36 108 4 105 4 84 C4 67 48 74 48 51 C48 38 36 31 28 30 M16 70 C8 68 0 63 0 51 C0 28 44 37 44 17 C44 -4 12 -7 2 10"),
    "¶": (50, "M50 100 H25 C-9 100 -9 52 25 52 M25 100 V0 M47 100 V0"),
}
ALTERNATES = {
    "circular": {
        "a": (55, "M55 0 V70 M55 51 C38 80 0 75 0 35 C0 -3 34 -11 55 17"),
        "g": (54, "M54 69 V-5 C54 -34 19 -38 5 -21 M54 53 C34 82 0 73 0 37 C0 1 33 -10 54 18"),
        "O": (87, "M43.5 0 C18 0 0 21 0 50 C0 79 18 100 43.5 100 C69 100 87 79 87 50 C87 21 69 0 43.5 0 Z"),
        "M": (85, "M0 0 V100 L42.5 48 85 100 V0"),
        "w": (85, "M0 70 V25 C0 -8 42 -9 42 25 V70 M42 25 C42 -9 85 -8 85 25 V70"),
    },
    "terminal": {
        "0": (56, "M13 0 0 13 V87 L13 100 H43 L56 87 V13 L43 0 Z M11 19 45 81"),
        "l": (35, "M3 105 H16 V0 M0 0 H35"),
        "i": (35, "M3 70 H16 V0 M0 0 H35 M16 99 h0.1"),
        "j": (32, "M5 70 H32 V-12 Q32 -33 0 -30 M32 99 h0.1"),
    },
    "diamond": {
        "O": (72, "M36 0 0 32 V68 L36 100 72 68 V32 Z"),
        "o": (54, "M27 0 0 23 V47 L27 70 54 47 V23 Z"),
        "G": (72, "M72 69 36 100 0 68 V32 L36 0 72 28 V45 H43"),
        "C": (65, "M65 79 36 100 0 68 V32 L36 0 65 20"),
    },
}
FACETED = {
    "C": (65, "M65 84 49 100 H18 L0 79 V21 L18 0 H49 L65 16"),
    "O": (70, "M16 0 0 18 V82 L16 100 H54 L70 82 V18 L54 0 Z"),
    "Q": (74, "M16 0 0 18 V82 L16 100 H54 L70 82 V18 L54 0 Z M43 28 74 -4"),
    "G": (70, "M69 84 53 100 H18 L0 79 V21 L18 0 H52 L70 18 V45 H43"),
    "S": (60, "M59 85 47 100 H16 L3 85 V65 L17 53 45 46 60 33 V14 L47 0 H13 L0 14"),
    "o": (54, "M14 0 0 14 V56 L14 70 H40 L54 56 V14 L40 0 Z"),
    "s": (48, "M47 60 36 70 H12 L2 60 V48 L13 39 38 32 48 23 V11 L37 0 H11 L0 10"),
    "c": (50, "M50 58 38 70 H14 L0 55 V15 L14 0 H38 L50 12"),
    "0": (56, "M14 0 0 16 V84 L14 100 H42 L56 84 V16 L42 0 Z"),
    "a": (54, "M3 58 16 70 H42 L54 58 V0 M54 45 H15 L0 32 V13 L14 0 H37 L54 15"),
    "e": (53, "M0 36 H53 V53 L40 70 H14 L0 55 V15 L14 0 H39 L51 10"),
}
SQUARED = {
    "O": (70, "M13 0 Q0 0 0 13 V87 Q0 100 13 100 H57 Q70 100 70 87 V13 Q70 0 57 0 Z"),
    "o": (54, "M12 0 Q0 0 0 12 V58 Q0 70 12 70 H42 Q54 70 54 58 V12 Q54 0 42 0 Z"),
    "U": (67, "M0 100 V14 Q0 0 14 0 H53 Q67 0 67 14 V100"),
    "0": (56, "M13 0 Q0 0 0 13 V87 Q0 100 13 100 H43 Q56 100 56 87 V13 Q56 0 43 0 Z"),
    "n": (53, "M0 0 V70 M0 57 13 70 H41 Q53 70 53 55 V0"),
    "h": (53, "M0 0 V105 M0 57 13 70 H41 Q53 70 53 55 V0"),
}
# The feet attach to lowercase ascenders and capitals with upright or diagonal stems.
SERIFS = {
    "A": ((0, 0), (68, 0)), "B": ((0, 0), (0, 100)),
    "D": ((0, 0), (0, 100)), "E": ((0, 0), (0, 100)),
    "F": ((0, 0), (0, 100)), "H": ((0, 0), (0, 100), (66, 0), (66, 100)),
    "K": ((0, 0), (0, 100), (61, 100)), "L": ((0, 0), (0, 100)),
    "M": ((0, 0), (0, 100), (84, 0), (84, 100)), "N": ((0, 0), (0, 100), (68, 100)),
    "P": ((0, 0), (0, 100)), "R": ((0, 0), (0, 100)), "T": ((33, 0),),
    "U": ((0, 100), (67, 100)), "V": ((0, 100), (68, 100)),
    "W": ((0, 100), (101, 100)), "X": ((0, 100), (63, 100), (0, 0), (63, 0)),
    "Y": ((0, 100), (66, 100), (33, 0)), "b": ((0, 105),), "d": ((55, 105),),
    "f": ((13, 0),), "h": ((0, 0), (0, 105), (53, 0)),
    "i": ((0, 0), (0, 69)), "k": ((0, 0), (0, 105), (50, 0)),
    "m": ((0, 0), (0, 70), (42, 0), (84, 0)),
    "n": ((0, 0), (0, 70), (53, 0)), "p": ((0, -32), (0, 70)),
    "r": ((0, 0), (0, 70)), "v": ((0, 70), (55, 70)),
    "w": ((0, 70), (83, 70)), "y": ((0, 70), (55, 70)),
}
GEOMETRIC_FORMS = {
    "octagonal": FACETED, "square": SQUARED, "terminal": SQUARED,
}
JOIN_STYLES = {
    "round": (BufferCapStyle.round, BufferJoinStyle.round),
    "bevel": (BufferCapStyle.square, BufferJoinStyle.bevel),
    "flat": (BufferCapStyle.flat, BufferJoinStyle.mitre),
}


class PolylinePen(BasePen):
    def __init__(self):
        super().__init__(None)
        self.paths = []
        self.points = []

    def _moveTo(self, point):
        self.points = [point]

    def _lineTo(self, point):
        self.points.append(point)

    def _curveToOne(self, p1, p2, p3):
        p0 = self.points[-1]
        for step in range(1, 15):
            t = step / 14
            s = 1 - t
            self.points.append(tuple(s**3*a + 3*s*s*t*b + 3*s*t*t*c + t**3*d
                                     for a, b, c, d in zip(p0, p1, p2, p3)))

    def _qCurveToOne(self, p1, p2):
        p0 = self.points[-1]
        for step in range(1, 12):
            t = step / 11
            self.points.append(tuple((1 - t)**2*a + 2*(1 - t)*t*b + t*t*c
                                     for a, b, c in zip(p0, p1, p2)))

    def _closePath(self):
        self.points.append(self.points[0])
        self._endPath()

    def _endPath(self):
        if len(self.points) > 1:
            self.paths.append(LineString(self.points))
        self.points = []


@cache
def polylines(path):
    pen = PolylinePen()
    parse_path(path, pen)
    return tuple(pen.paths)


def stroke(face, paths, factor=1):
    cap, join = JOIN_STYLES[face.join]
    outlines = []
    for line in paths:
        x_radius = face.vertical * factor / 2
        y_radius = face.horizontal * factor / 2
        normalized = scale(line, 1 / x_radius, 1 / y_radius, origin=(0, 0))
        # A short line represents a dot. Flat caps would otherwise erase it.
        style = BufferCapStyle.square if line.length < 1 and face.join != "round" else cap
        outline = normalized.buffer(1, cap_style=style, join_style=join, quad_segs=4, mitre_limit=2)
        outlines.append(scale(outline, x_radius, y_radius, origin=(0, 0)))
    return unary_union(outlines)


def serif_feet(face, char):
    points = SERIFS.get(char, ())
    feet = []
    for x, y in points:
        x *= face.width
        half_width = face.vertical / 2 + (8 if face.finish == "serif" else 6)
        if face.finish == "slab":
            feet.append(box(x - half_width, y - 4, x + half_width, y + 4))
            continue
        direction = 1 if y < 30 else -1
        feet.append(Polygon([
            (x - half_width, y - 2 * direction),
            (x + half_width, y - 2 * direction),
            (x + half_width, y + direction),
            (x + face.vertical / 3, y + 6 * direction),
            (x - face.vertical / 3, y + 6 * direction),
            (x - half_width, y + direction),
        ]))
    return feet


def pixel_outline(outline):
    step = 9
    parts = [outline] if outline.geom_type == "Polygon" else outline.geoms
    pixels = set()
    for part in parts:
        left, bottom, right, top = part.bounds
        cells = {}
        for x in range(math.floor(left / step) * step, math.ceil(right / step) * step, step):
            for y in range(math.floor(bottom / step) * step, math.ceil(top / step) * step, step):
                cells[x, y] = part.intersection(box(x, y, x + step, y + step)).area
        lit = {position for position, area in cells.items() if area >= step**2 * .36}
        # Preserve detached pieces such as the dot of i when they straddle grid lines.
        pixels.update(lit or {max(cells, key=cells.get)})
    return unary_union([box(x + .34, y + .34, x + step - .34, y + step - .34) for x, y in pixels])


def outline_for(face, char):
    decomposition = unicodedata.normalize("NFD", char)
    base = decomposition[0]
    if base == "i" and len(decomposition) > 1:
        base = "ı"
    width, design = GLYPHS.get(base) or EXTRA_PATHS[base]
    width, design = GEOMETRIC_FORMS.get(face.form, {}).get(base, (width, design))
    width, design = ALTERNATES.get(face.form, {}).get(base, (width, design))
    paths = [scale(line, face.width, 1, origin=(0, 0)) for line in polylines(design)]
    for mark in decomposition[1:]:
        if mark in ("\u0327", "\u0328"):
            y = 2
        else:
            y = (100 if base.isupper() else 71) + face.horizontal + 7
        paths.extend(translate(line, width * face.width / 2, y) for line in polylines(MARKS[mark]))
    outline = stroke(face, paths)
    if face.finish == "outline":
        inner = outline.buffer(-2.8, quad_segs=3)
        if not inner.is_empty:
            outline = outline.difference(inner)
    elif face.finish == "inline":
        outline = outline.difference(stroke(face, paths, .19))
    elif face.finish == "stencil" and base.isalnum():
        cut = Polygon([(-50, 20), (150, 76), (150, 83.5), (-50, 27.5)])
        outline = outline.difference(cut)
    elif face.finish == "pixel":
        outline = pixel_outline(outline)
    elif face.finish in ("serif", "slab"):
        outline = unary_union([outline, *serif_feet(face, base)])
    if face.slant:
        outline = affine_transform(outline, [1, face.slant, 0, 1, 0, 0])
    return outline.simplify(.13, preserve_topology=True)


def font_glyph(outline, advance, left_bearing):
    pen = TTGlyphPen(None)
    if outline is None:
        return pen.glyph(), (advance, left_bearing)
    origin = outline.bounds[0]
    polygons = [outline] if outline.geom_type == "Polygon" else outline.geoms
    for polygon in polygons:
        if polygon.geom_type != "Polygon":
            continue
        polygon = orient(polygon, sign=-1)
        for ring in [polygon.exterior, *polygon.interiors]:
            points = list(dict.fromkeys(
                (round((x-origin) * OUTLINE_SCALE + left_bearing), round(y * OUTLINE_SCALE))
                for x, y in ring.coords[:-1]
            ))
            if len(points) < 3:
                continue
            pen.moveTo(points[0])
            for point in points[1:]:
                pen.lineTo(point)
            pen.closePath()
    return pen.glyph(), (advance, left_bearing)


def character_set():
    chars = set(GLYPHS) | set(EXTRA_CHARS) | {" "}
    for codepoint in range(0xC0, 0x180):
        base, *marks = unicodedata.normalize("NFD", chr(codepoint))
        if base in GLYPHS and marks and all(mark in MARKS for mark in marks):
            chars.add(chr(codepoint))
    return sorted(chars)


def build_font(face):
    chars = character_set()
    cmap = {ord(char): f"uni{ord(char):04X}" for char in chars}
    outlines = {char: outline_for(face, char) for char in chars if char not in {" ", "\u00a0"}}
    # The widest character sets the cell width for the monospace design.
    cell = max(round((shape.bounds[2] - shape.bounds[0]) * OUTLINE_SCALE) for shape in outlines.values()) + 72
    missing = box(0, 0, 58, 86).difference(box(9, 9, 49, 77))
    glyphs = {}
    metrics = {}
    glyphs[".notdef"], metrics[".notdef"] = font_glyph(missing, cell if face.monospace else 430, 36)
    for char in chars:
        glyph_name = cmap[ord(char)]
        shape = outlines.get(char)
        if shape is None:
            glyphs[glyph_name], metrics[glyph_name] = font_glyph(None, cell if face.monospace else 235, 0)
            continue
        width = round((shape.bounds[2] - shape.bounds[0]) * OUTLINE_SCALE)
        bearing = round(face.tracking * OUTLINE_SCALE)
        # Optical correction for narrow upright punctuation.
        if char in ".,:;'!\"":
            bearing = max(24, bearing - 10)
        advance = cell if face.monospace else width + bearing * 2
        left = (advance - width) // 2
        glyphs[glyph_name], metrics[glyph_name] = font_glyph(shape, advance, left)

    style = "Oblique" if face.slant else "Regular"
    builder = FontBuilder(UNITS_PER_EM, isTTF=True)
    builder.setupGlyphOrder(list(glyphs))
    builder.setupCharacterMap(cmap)
    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics(metrics)
    builder.setupHorizontalHeader(ascent=930, descent=-260)
    builder.setupNameTable({
        "familyName": face.name,
        "styleName": style,
        "uniqueFontIdentifier": f"AnonymousFount:{face.slug}:1.0",
        "fullName": f"{face.name} {style}",
        "psName": f"{face.name.replace(' ', '')}-{style}",
        "version": "Version 1.000",
        "manufacturer": "AnonymousFount",
        "description": face.description,
    })
    builder.setupOS2(
        version=4, sTypoAscender=930, sTypoDescender=-260, usWinAscent=930, usWinDescent=260,
        sTypoLineGap=0, usWeightClass=face.weight, sxHeight=428, sCapHeight=610,
        fsSelection=(1 << 7) | (((1 << 9) | 1) if face.slant else (1 << 6)),
        achVendID="ANOA",
    )
    builder.setupPost(
        italicAngle=-math.degrees(math.atan(face.slant)),
        isFixedPitch=int(face.monospace),
    )
    builder.font["head"].created = FIXED_TIMESTAMP
    builder.font["head"].modified = FIXED_TIMESTAMP
    builder.font["head"].macStyle = 2 if face.slant else 0
    builder.font.recalcTimestamp = False
    builder.save(FONT_DIR / f"{face.slug}.ttf")
    builder.font.flavor = "woff2"
    builder.save(FONT_DIR / f"{face.slug}.woff2")


def write_specimen_assets():
    entries = []
    styles = []
    for face in FACES:
        color_tokens = dict(zip(("base", "surface", "ink", "accent"), face.colors))
        entries.append({
            "name": face.name,
            "slug": face.slug,
            "category": face.category,
            "description": face.description,
            "theme": face.theme,
            "colors": color_tokens,
        })
        styles.append(
            f'@font-face {{ font-family: "{face.name}"; src: url("../fonts/{face.slug}.woff2") format("woff2"); font-display: swap; }}'
        )
        properties = " ".join(f"--{name}: {value};" for name, value in color_tokens.items())
        styles.append(f'[data-face="{face.slug}"] {{ --face: "{face.name}"; {properties} }} [data-palette="{face.slug}"] {{ {properties} }}')
    (ROOT / "specimen" / "collection.js").write_text(
        "/* Generated by source/build.py. */\nconst collection = " + json.dumps(entries, indent=2) + ";\n",
        encoding="utf-8",
    )
    (ROOT / "specimen" / "collection.css").write_text(
        "/* Generated by source/build.py. */\n" + "\n".join(styles) + "\n",
        encoding="utf-8",
    )
    (ROOT / "themes.json").write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    FONT_DIR.mkdir(exist_ok=True)
    for face in FACES:
        build_font(face)
        print(face.name, flush=True)
    write_specimen_assets()
    print(f"{len(FACES)} faces · {len(character_set())} characters per face")
