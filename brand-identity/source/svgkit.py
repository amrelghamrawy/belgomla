"""Small helpers shared by the stationery, signage and guideline builders.

Every document is drawn in millimetres (1 SVG unit = 1 mm). Logos are
embedded as outlines from build_logos, so a document never depends on the
logo files being next to it; running text stays live <text> so it can be
edited in Illustrator, Inkscape or Figma with the brand fonts installed.
"""
from __future__ import annotations

import html
import os
from functools import lru_cache

from build_logos import COLORWAYS, N, d_attr, logo_mark, lockups, mark_d, rhombus
from palette import INK, NUQTA, PAPER, STEPS

PT = 0.3528  # one point in millimetres

AR = "Alexandria, 'IBM Plex Sans Arabic', sans-serif"            # display
TX = "'IBM Plex Sans Arabic', 'IBM Plex Sans', sans-serif"         # text


@lru_cache(maxsize=1)
def _groups():
    return lockups()


def logo(name, colorway="primary", x=0.0, y=0.0, h=None, w=None, anchor="right", valign="top"):
    """Place a lockup. (x, y) is its right/left/center edge and its top (y down)."""
    g = _groups()[name]
    x0, y0, x1, y1 = g.bbox()
    s = (h / (y1 - y0)) if h else (w / (x1 - x0))
    width, height = (x1 - x0) * s, (y1 - y0) * s
    left = {"right": x - width, "left": x, "center": x - width / 2}[anchor]
    top = {"top": y, "middle": y - height / 2, "bottom": y - height}[valign]
    fg, accent, _ = COLORWAYS[colorway] if isinstance(colorway, str) else colorway
    d = {r: "".join(d_attr(sh.ops, y1, x0, 1) for sh in g.shapes if sh.role == r)
         for r in ("body", "accent", "tile", "tile-dot")}
    if fg == accent:
        d["tile"] += d["tile-dot"]
    else:
        d["accent"] += d["tile-dot"]
    parts = []
    if d["tile"]:
        parts.append(f'<path fill="{fg}" fill-rule="evenodd" d="{d["tile"]}"/>')
    if d["body"]:
        parts.append(f'<path fill="{fg}" d="{d["body"]}"/>')
    if d["accent"]:
        parts.append(f'<path fill="{accent}" d="{d["accent"]}"/>')
    return (f'<g transform="translate({left:.3f} {top:.3f}) scale({s:.6f})">' + "".join(parts) + "</g>"), width, height


def icon(x, y, size, fg=PAPER, accent=NUQTA, bg=INK, radius=0.225, mark_w=0.60):
    """The app-icon tile as a self-contained group, top-left at (x, y)."""
    m = logo_mark().scaled_w(size * mark_w).moved_to(size / 2, size / 2, "center", "middle")
    body, dot = mark_d(m, size, 0, 3)
    return (f'<g transform="translate({x:.3f} {y:.3f})"><rect width="{size:g}" height="{size:g}" rx="{size * radius:.3f}" fill="{bg}"/>'
            f'<path fill="{fg}" d="{body}"/><path fill="{accent}" d="{dot}"/></g>')


def mark(cx, top, w, fg=INK, accent=NUQTA):
    m = logo_mark()
    x0, y0, x1, y1 = m.bbox()
    s = w / (x1 - x0)
    body, dot = mark_d(m, y1, x0)
    return (f'<g transform="translate({cx - w / 2:.3f} {top:.3f}) scale({s:.6f})">'
            f'<path fill="{fg}" d="{body}"/><path fill="{accent}" d="{dot}"/></g>')


def nuqta(cx, cy, d, fill=NUQTA):
    r = d / 2
    return f'<path fill="{fill}" d="M{cx:.3f} {cy - r:.3f}L{cx + r:.3f} {cy:.3f}L{cx:.3f} {cy + r:.3f}L{cx - r:.3f} {cy:.3f}Z"/>'


def text(x, y, s, size_pt, family=TX, weight=400, fill=INK, rtl=True, anchor="start", spacing=None, extra=""):
    """One line of live text. For Arabic (rtl) anchor start = right edge at x."""
    esc = html.escape(s, quote=False)
    attrs = [f'x="{x:.2f}"', f'y="{y:.2f}"', f'font-family="{family}"', f'font-size="{size_pt * PT:.3f}"',
             f'font-weight="{weight}"', f'fill="{fill}"', f'text-anchor="{anchor}"']
    if rtl:
        attrs.append('direction="rtl"')
    if spacing:
        attrs.append(f'letter-spacing="{spacing}"')
    return f"<text {' '.join(attrs)}{extra}>{esc}</text>"


def lines(x, y, rows, size_pt, leading, **kw):
    out = []
    for i, r in enumerate(rows):
        if r:
            out.append(text(x, y + i * leading, r, size_pt, **kw))
    return "".join(out)


def hline(x0, x1, y, stroke=STEPS["paper-300"], width=0.25):
    return f'<line x1="{x0:.2f}" y1="{y:.2f}" x2="{x1:.2f}" y2="{y:.2f}" stroke="{stroke}" stroke-width="{width}"/>'


def pattern_defs(pid, way="paper", scale=0.004, ground=None):
    """The «الرصة» pattern as an SVG <pattern>, scale = mm per mark unit."""
    from build_patterns import STACK_WAYS, TILE, stack_tile_paths
    g, mark_c, loose_c = STACK_WAYS[way]
    body, dots, loose = stack_tile_paths()
    t = TILE * scale
    return (f'<pattern id="{pid}" width="{t:.4f}" height="{t:.4f}" patternUnits="userSpaceOnUse">'
            f'<g transform="scale({scale})"><rect width="{TILE}" height="{TILE}" fill="{ground or g}"/>'
            f'<path fill="{mark_c}" d="{body}{dots}"/><path fill="{loose_c}" d="{loose}"/></g></pattern>')


def qr_path(data, x, y, size, fill=INK):
    """A QR code as one path, quiet zone excluded, placed at (x, y)."""
    import segno
    q = segno.make(data, error="m")
    matrix = list(q.matrix)
    n = len(matrix)
    cell = size / n
    d = []
    for r, row in enumerate(matrix):
        c = 0
        while c < n:
            if row[c]:
                start = c
                while c < n and row[c]:
                    c += 1
                d.append(f"M{x + start * cell:.3f} {y + r * cell:.3f}h{(c - start) * cell:.3f}v{cell:.3f}h{-(c - start) * cell:.3f}z")
            else:
                c += 1
    return f'<path fill="{fill}" d="{"".join(d)}"/>'


def document(w, h, body, bleed=0.0, title="BelGomla", defs=""):
    """A mm-sized SVG. With bleed, the viewBox grows past the trim on every side."""
    vb = f"{-bleed:g} {-bleed:g} {w + 2 * bleed:g} {h + 2 * bleed:g}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w + 2 * bleed:g}mm" height="{h + 2 * bleed:g}mm" viewBox="{vb}">\n'
            f"<title>{html.escape(title)}</title>\n" + (f"<defs>{defs}</defs>\n" if defs else "") + body + "\n</svg>\n")


def write(path, text_):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text_)


__all__ = ["AR", "TX", "PT", "INK", "PAPER", "NUQTA", "STEPS", "N", "logo", "icon", "mark", "nuqta", "text", "lines",
           "hline", "pattern_defs", "qr_path", "document", "write", "rhombus"]
