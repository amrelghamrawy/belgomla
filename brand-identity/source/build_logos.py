"""BelGomla logo system generator.

Builds every logo file in ../logos from two sources:
  * the logo mark, drawn here from geometry on the nuqta grid;
  * the Arabic and Latin wordmarks, set in Alexandria (OFL) with HarfBuzz and
    turned into outlines, then customised: every top terminal is cut at 45°
    (one pen angle), and every dot becomes the brand rhombus (the nuqta).

Run from this folder:  python build_logos.py
Needs: fonttools, uharfbuzz (requirements.txt). Output is deterministic.
"""
from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass, field

import uharfbuzz as hb
from fontTools.pens.recordingPen import RecordingPen

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT = os.path.join(ROOT, "typography", "fonts", "alexandria", "Alexandria[wght].ttf")
OUT = os.path.join(ROOT, "logos")

# ------------------------------------------------------------------ palette
# Colours come from brand.json through palette.py; never type a hex here.
from palette import BLACK, INK, NUQTA, PAPER, WHITE  # noqa: E402

# colourway: (letters and tile, accent nuqta, the ground it is made for)
COLORWAYS = {
    "primary": (INK, NUQTA, PAPER),
    "reversed": (PAPER, NUQTA, INK),
    "ink": (INK, INK, PAPER),
    "paper": (PAPER, PAPER, INK),
    "black": (BLACK, BLACK, WHITE),
    "white": (WHITE, WHITE, BLACK),
}

# ------------------------------------------------------------------ the mark
# «الكرتونة»: an open carton seen from above. Four flaps (U-shaped strokes)
# open around the goods; the goods are the nuqta, the square turned to 45°
# that calligraphers measure letters with. Each flap ends in a 45° pen cut,
# so the eight tips draw a larger nuqta-shaped window around the small one.
U = 35            # the module: everything in the mark is a whole number of U
NUQTA_D = 12 * U  # the nuqta (420)
FLAP = 6 * U      # a flap's stroke: half a nuqta
FLAP_GAP = 4 * U  # the slit between two flaps: a third of a nuqta
FLAP_HALF = 7.5 * U   # axis to the centre of a flap's wall: flap inside 9 U, outside 15 U
REACH = 30 * U    # centre to the outer edge of a flap: the mark is 60 U = 5 nuqtas across
FLAP_RADIUS = 9 * U   # outer corner radius of a flap
WINDOW = 2 * FLAP_HALF + FLAP + FLAP_GAP   # the tips sit on |x| + |y| = WINDOW

N = 250           # one nuqta in wordmark units (font units): spacing in lockups
WORD_DOT = 230    # nuqta height inside the wordmarks
TILE_RADIUS = 0.225
TILE_MARK = 0.66  # mark width / tile width


# ------------------------------------------------------------------ geometry
@dataclass
class Shape:
    role: str     # "body" | "accent" | "tile"
    ops: list     # [(op, [(x, y), ...])], y up


@dataclass
class Group:
    shapes: list = field(default_factory=list)

    def bbox(self):
        pts = [p for s in self.shapes for _, ps in s.ops for p in ps]
        return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)

    def size(self):
        x0, y0, x1, y1 = self.bbox()
        return x1 - x0, y1 - y0

    def t(self, s=1.0, dx=0.0, dy=0.0) -> "Group":
        return Group([Shape(sh.role, [(op, [(x * s + dx, y * s + dy) for x, y in ps]) for op, ps in sh.ops])
                      for sh in self.shapes])

    def moved_to(self, x=None, y=None, anchor_x="left", anchor_y="bottom") -> "Group":
        x0, y0, x1, y1 = self.bbox()
        ax = {"left": x0, "right": x1, "center": (x0 + x1) / 2}[anchor_x]
        ay = {"bottom": y0, "top": y1, "middle": (y0 + y1) / 2}[anchor_y]
        return self.t(1, 0 if x is None else x - ax, 0 if y is None else y - ay)

    def scaled_w(self, w) -> "Group":
        return self.t(w / self.size()[0])

    def scaled_h(self, h) -> "Group":
        return self.t(h / self.size()[1])

    def __add__(self, other: "Group") -> "Group":
        return Group(self.shapes + other.shapes)


def rhombus(cx, cy, d):
    r = d / 2
    return [("moveTo", [(cx, cy + r)]), ("lineTo", [(cx + r, cy)]), ("lineTo", [(cx, cy - r)]),
            ("lineTo", [(cx - r, cy)]), ("closePath", [])]


def arc(cx, cy, r, a0, a1):
    """Cubic Bézier arc, angles in degrees (y up). Starts at the current point."""
    ops, segs = [], max(1, math.ceil(abs(a1 - a0) / 90 - 1e-9))
    da = (a1 - a0) / segs
    for i in range(segs):
        t0, t1 = math.radians(a0 + da * i), math.radians(a0 + da * (i + 1))
        k = 4 / 3 * math.tan((t1 - t0) / 4)
        p0 = (cx + r * math.cos(t0), cy + r * math.sin(t0))
        p3 = (cx + r * math.cos(t1), cy + r * math.sin(t1))
        ops.append(("curveTo", [(p0[0] - k * r * math.sin(t0), p0[1] + k * r * math.cos(t0)),
                                (p3[0] + k * r * math.sin(t1), p3[1] - k * r * math.cos(t1)), p3]))
    return ops


def rounded_square(x, y, s, r):
    return ([("moveTo", [(x + r, y)]), ("lineTo", [(x + s - r, y)])] + arc(x + s - r, y + r, r, 270, 360)
            + [("lineTo", [(x + s, y + s - r)])] + arc(x + s - r, y + s - r, r, 0, 90)
            + [("lineTo", [(x + r, y + s)])] + arc(x + r, y + s - r, r, 90, 180)
            + [("lineTo", [(x, y + r)])] + arc(x + r, y + r, r, 180, 270) + [("closePath", [])])


def _flap():
    """The bottom flap: a U open toward the centre, its two ends cut at 45°."""
    t, c, L, R = FLAP, FLAP_HALF, REACH, FLAP_RADIUS
    xo, xi, ri = c + t / 2, c - t / 2, FLAP_RADIUS - FLAP
    ops = [("moveTo", [(xo, xo - WINDOW)]), ("lineTo", [(xo, -L + R)])]
    ops += arc(xo - R, -L + R, R, 0, -90) + [("lineTo", [(-xo + R, -L)])]
    ops += arc(-xo + R, -L + R, R, 270, 180)
    ops += [("lineTo", [(-xo, xo - WINDOW)]), ("lineTo", [(-xi, xi - WINDOW)]), ("lineTo", [(-xi, -L + t + ri)])]
    ops += arc(-xi + ri, -L + t + ri, ri, 180, 270) + [("lineTo", [(xi - ri, -L + t)])]
    ops += arc(xi - ri, -L + t + ri, ri, 270, 360)
    ops += [("lineTo", [(xi, xi - WINDOW)]), ("closePath", [])]
    return ops


def _turn(ops, quarter):
    c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][quarter % 4]
    return [(op, [(x * c - y * s, x * s + y * c) for x, y in ps]) for op, ps in ops]


def logo_mark() -> Group:
    """«الكرتونة»: four flaps around the nuqta, centred on the origin."""
    flap = _flap()
    return Group([Shape("body", _turn(flap, k)) for k in range(4)] + [Shape("accent", rhombus(0, 0, NUQTA_D))])


def tile(size=1000.0, radius=TILE_RADIUS, mark_w=TILE_MARK) -> Group:
    """The flaps knocked out of a rounded square.

    In colour the nuqta sits on the square in orange; in one colour it is
    knocked out too (role "tile-dot", resolved in to_svg).
    """
    m = logo_mark().scaled_w(size * mark_w)
    m = m.moved_to(size / 2, size / 2, "center", "middle")
    holes = [op for sh in m.shapes if sh.role == "body" for op in sh.ops]
    dots = [op for sh in m.shapes if sh.role == "accent" for op in sh.ops]
    return Group([Shape("tile", rounded_square(0, 0, size, size * radius) + holes), Shape("tile-dot", dots)])


# ------------------------------------------------------------------ wordmarks
def shape_text(text, wght):
    font = hb.Font(hb.Face(hb.Blob.from_file_path(FONT)))
    font.set_variations({"wght": wght})
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": True})
    glyphs, x = [], 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        rp = RecordingPen()
        font.draw_glyph_with_pen(info.codepoint, rp)
        contours, cur = [], []
        for op, args in rp.value:
            cur.append((op, [(a[0] + x + pos.x_offset, a[1] + pos.y_offset) for a in args]))
            if op in ("closePath", "endPath"):
                contours.append(cur)
                cur = []
        glyphs.append((info.cluster, contours))
        x += pos.x_advance
    return glyphs


def _bbox(ops):
    pts = [p for _, ps in ops for p in ps]
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)


def _area(ops):
    p = [q for _, ps in ops for q in ps]
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2


def _is_dot(ops):
    x0, y0, x1, y1 = _bbox(ops)
    w, h = x1 - x0, y1 - y0
    return 100 < w < 260 and 100 < h < 260 and abs(abs(_area(ops)) - math.pi / 4 * w * h) < 0.12 * w * h


def _pen_cut(ops):
    """Cut the top of a vertical stem at 45°, high on the right."""
    pts = [p for _, ps in ops for p in ps]
    ymax = max(y for _, y in pts)
    xs = sorted({round(x, 2) for x, y in pts if abs(y - ymax) < 0.5})
    if len(xs) != 2:
        return ops
    w = xs[1] - xs[0]
    return [(op, [(x, y - w) if abs(y - ymax) < 0.5 and round(x, 2) == xs[0] else (x, y) for x, y in ps])
            for op, ps in ops]


def arabic_wordmark() -> Group:
    """«بالجملة»: Alexandria at weight 800, pen-cut stems, nuqta dots."""
    g, dots = Group(), []
    for cluster, contours in shape_text("بالجملة", 800):
        for c in contours:
            x0, y0, x1, y1 = _bbox(c)
            if _is_dot(c):
                dots.append((cluster, (x0 + x1) / 2, (y0 + y1) / 2))
                continue
            stem = (y1 - y0) > 800                                  # ا ل ل
            tooth = cluster == 0 and y1 > 500 and (y1 - y0) > 400   # the ب's tooth
            g.shapes.append(Shape("body", _pen_cut(c) if stem or tooth else c))
    teh = [d for d in dots if d[0] == 6]
    for cluster, x, y in dots:
        if cluster != 6:  # the ب's nuqta is the accent; the ج's is ink
            g.shapes.append(Shape("accent" if cluster == 0 else "body", rhombus(x, y, WORD_DOT)))
    cx, cy, off = sum(d[1] for d in teh) / 2 - 10, teh[0][2] + 10, (WORD_DOT + 50) / 2
    g.shapes += [Shape("body", rhombus(cx - off, cy, WORD_DOT)), Shape("body", rhombus(cx + off, cy, WORD_DOT))]
    return g


def latin_wordmark() -> Group:
    """«BelGomla»: Alexandria at weight 700, the two l's pen-cut like the Arabic stems."""
    text, g = "BelGomla", Group()
    for cluster, contours in shape_text(text, 700):
        for c in contours:
            g.shapes.append(Shape("body", _pen_cut(c) if text[cluster] == "l" else c))
    return g


# ------------------------------------------------------------------ lockups
def lockups() -> dict:
    mark, ar, en = logo_mark(), arabic_wordmark(), latin_wordmark()
    ax0, ay0, ax1, ay1 = ar.bbox()
    aw, ah = ax1 - ax0, ay1 - ay0
    out = {"mark": mark, "tile": tile(), "wordmark-ar": ar, "wordmark-en": en}

    # Latin line for bilingual lockups: 62 % of the Arabic width, half a nuqta under it.
    en_small = en.scaled_w(0.62 * aw)
    line_gap = 0.5 * N

    # Horizontal (primary): the mark on the right, where Arabic reading starts,
    # as tall as the wordmark from its highest dot to its lowest, centred on it.
    def beside(block, k=1.0):
        bx0, by0, bx1, by1 = block.bbox()
        h = (by1 - by0) * k
        m = mark.scaled_h(h).moved_to(bx1 + 0.30 * h, (by0 + by1) / 2, "left", "middle")
        return block + m

    out["horizontal"] = beside(ar)
    en_right = en_small.moved_to(ax1, ay0 - line_gap, "right", "top")
    out["horizontal-bilingual"] = beside(ar + en_right)

    # Stacked: the mark centred over the wordmark.
    m = mark.scaled_w(0.36 * aw).moved_to((ax0 + ax1) / 2, ay1 + 0.9 * N, "center", "bottom")
    out["stacked"] = ar + m
    en_center = en_small.moved_to((ax0 + ax1) / 2, ay0 - line_gap, "center", "top")
    out["stacked-bilingual"] = ar + m + en_center
    out["wordmark-bilingual"] = ar + en_right
    return out


LABELS = {
    "horizontal": "الشعار الأساسي — أفقي",
    "horizontal-bilingual": "الشعار الأساسي — أفقي ثنائي اللغة",
    "stacked": "الشعار الرأسي",
    "stacked-bilingual": "الشعار الرأسي ثنائي اللغة",
    "mark": "رمز الشعار «الكرتونة»",
    "tile": "الرمز داخل المربع (أيقونة)",
    "wordmark-ar": "الشعار النصي العربي",
    "wordmark-en": "الشعار النصي اللاتيني",
    "wordmark-bilingual": "الشعار النصي ثنائي اللغة",
}


# ------------------------------------------------------------------ SVG
def d_attr(ops, top, left, prec=1):
    def P(p):
        return f"{round(p[0] - left, prec):g} {round(top - p[1], prec):g}"

    out = []
    for op, ps in ops:
        if op == "moveTo":
            out.append("M" + P(ps[0]))
        elif op == "lineTo":
            out.append("L" + P(ps[0]))
        elif op == "curveTo":
            out.append("C" + " ".join(P(p) for p in ps))
        elif op == "qCurveTo":
            for i in range(len(ps) - 1):
                c = ps[i]
                e = ps[-1] if i == len(ps) - 2 else ((c[0] + ps[i + 1][0]) / 2, (c[1] + ps[i + 1][1]) / 2)
                out.append("Q" + P(c) + " " + P(e))
        elif op == "closePath":
            out.append("Z")
    return "".join(out)


def to_svg(group: Group, colorway: str, title="بالجملة BelGomla", height=None):
    fg, accent, _ = COLORWAYS[colorway]
    x0, y0, x1, y1 = group.bbox()
    w, h = x1 - x0, y1 - y0
    d = {role: "".join(d_attr(s.ops, y1, x0) for s in group.shapes if s.role == role)
         for role in ("body", "accent", "tile", "tile-dot")}
    if fg == accent:      # one colour: the tile's nuqta is a hole like the ب
        d["tile"] += d["tile-dot"]
    else:                 # colour: the nuqta is painted on the square
        d["accent"] += d["tile-dot"]
    paths = []
    if d["tile"]:
        paths.append(f'<path fill="{fg}" fill-rule="evenodd" d="{d["tile"]}"/>')
    if fg == accent:
        if d["body"] + d["accent"]:
            paths.append(f'<path fill="{fg}" d="{d["body"]}{d["accent"]}"/>')
    else:
        if d["body"]:
            paths.append(f'<path fill="{fg}" d="{d["body"]}"/>')
        if d["accent"]:
            paths.append(f'<path fill="{accent}" d="{d["accent"]}"/>')
    size = f' width="{w / h * height:.0f}" height="{height}"' if height else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}"{size} role="img" aria-label="{title}">\n'
            f"<title>{title}</title>\n" + "\n".join(paths) + "\n</svg>\n")


def mark_d(group: Group, top, left, prec=1):
    """(flaps, nuqta) path data of a placed mark."""
    return ("".join(d_attr(s.ops, top, left, prec) for s in group.shapes if s.role == "body"),
            "".join(d_attr(s.ops, top, left, prec) for s in group.shapes if s.role == "accent"))


def icon_svg(size, fg, accent, bg, radius=TILE_RADIUS, mark_w=TILE_MARK, title="BelGomla"):
    """A self-contained square icon (filled background, no knockout)."""
    m = logo_mark().scaled_w(size * mark_w).moved_to(size / 2, size / 2, "center", "middle")
    body, dot = mark_d(m, size, 0, 2)
    r = size * radius
    rect = f'<rect width="{size}" height="{size}" rx="{r:g}" fill="{bg}"/>' if r else f'<rect width="{size}" height="{size}" fill="{bg}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" role="img" aria-label="{title}">\n'
            f"<title>{title}</title>\n{rect}\n<path fill=\"{fg}\" d=\"{body}\"/>\n<path fill=\"{accent}\" d=\"{dot}\"/>\n</svg>\n")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    groups = lockups()
    manifest = {"colorways": {k: list(v) for k, v in COLORWAYS.items()}, "lockups": {}}
    for name, g in groups.items():
        w, h = g.size()
        manifest["lockups"][name] = {"label": LABELS[name], "aspect": round(w / h, 4), "files": {}}
        for cw in COLORWAYS:
            rel = f"svg/belgomla-{name}-{cw}.svg"
            write(os.path.join(OUT, rel), to_svg(g, cw))
            manifest["lockups"][name]["files"][cw] = rel

    icons = os.path.join(OUT, "app-icon")
    write(os.path.join(icons, "belgomla-icon-ink.svg"), icon_svg(1024, PAPER, NUQTA, INK))
    write(os.path.join(icons, "belgomla-icon-paper.svg"), icon_svg(1024, INK, NUQTA, PAPER))
    write(os.path.join(icons, "belgomla-icon-ink-square.svg"), icon_svg(1024, PAPER, NUQTA, INK, radius=0))
    write(os.path.join(icons, "belgomla-icon-maskable.svg"), icon_svg(1024, PAPER, NUQTA, INK, radius=0, mark_w=0.46))
    # favicon: a larger mark so the flaps survive 16 px
    write(os.path.join(icons, "favicon.svg"), icon_svg(64, PAPER, NUQTA, INK, radius=0.22, mark_w=0.80))

    mark = groups["mark"]
    x0, y0, x1, y1 = mark.bbox()
    body, dot = mark_d(mark, y1, x0)
    geo = {"flap": FLAP, "flap_half": FLAP_HALF, "flap_gap": FLAP_GAP, "reach": REACH, "flap_radius": FLAP_RADIUS,
           "nuqta": NUQTA_D, "window": WINDOW, "mark_bbox": [x0, y0, x1, y1], "mark_body_d": body, "mark_dot_d": dot}
    write(os.path.join(HERE, "geometry.json"), json.dumps(geo, ensure_ascii=False, indent=1))
    write(os.path.join(OUT, "manifest.json"), json.dumps(manifest, ensure_ascii=False, indent=1))
    print(f"{sum(len(v['files']) for v in manifest['lockups'].values())} logo files + 5 icons")


if __name__ == "__main__":
    main()
