"""BelGomla brand patterns.

1. «الرَّصّة» (the stack): the open mark and a loose nuqta in a checkerboard,
   the way cartons and single units share a warehouse shelf. Primary pattern.
2. «شبكة النقاط» (nuqta grid): loose nuqtas on a half-drop grid, a quiet
   texture for large backgrounds and screens.

Each pattern is written as a seamless tile (for Illustrator / Figma pattern
swatches) and as a filled sample sheet in every colourway.
Run from this folder:  python build_patterns.py
"""
from __future__ import annotations

import os

from build_logos import NUQTA_D, d_attr, logo_mark, mark_d, rhombus, write
from palette import INK, NUQTA, PAPER, STEPS

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "patterns")

# colourway: (ground, mark, loose nuqta)
STACK_WAYS = {
    "paper": (PAPER, STEPS["paper-200"], STEPS["paper-200"]),
    "ink": (INK, STEPS["ink-800"], STEPS["ink-800"]),
    "ink-nuqta": (INK, STEPS["ink-800"], NUQTA),
    "nuqta": (NUQTA, INK, INK),
}
GRID_WAYS = {
    "paper": (PAPER, STEPS["paper-300"]),
    "ink": (INK, STEPS["ink-800"]),
    "white": ("#FFFFFF", STEPS["paper-200"]),
}

PITCH = 2700          # one cell of the stack, in mark units (1.5 mark widths)
TILE = 2 * PITCH      # a checkerboard repeat


def stack_tile_paths():
    """Paths for one seamless TILE x TILE repeat, y down, origin top-left."""
    m = logo_mark()
    x0, y0, x1, y1 = m.bbox()
    body, dots, loose = [], [], []
    for (cx, cy) in [(PITCH / 2, PITCH / 2), (PITCH * 1.5, PITCH * 1.5)]:
        g = m.moved_to(cx, -cy, "center", "middle")   # y up internally
        b, d = mark_d(g, 0, 0)
        body.append(b)
        dots.append(d)
    for (cx, cy) in [(PITCH * 1.5, PITCH / 2), (PITCH / 2, PITCH * 1.5)]:
        loose.append(d_attr(rhombus(cx, -cy, NUQTA_D), 0, 0))
    return "".join(body), "".join(dots), "".join(loose)


def grid_tile_paths(pitch=4 * NUQTA_D, d=NUQTA_D):
    """Half-drop grid of nuqtas: one at the corner, one in the middle."""
    pts = [(0, 0), (pitch, 0), (0, pitch), (pitch, pitch), (pitch / 2, pitch / 2)]
    return "".join(d_attr(rhombus(x, -y, d), 0, 0) for x, y in pts), pitch


def tile_svg_stack(way):
    ground, mark_c, loose_c = STACK_WAYS[way]
    body, dots, loose = stack_tile_paths()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {TILE} {TILE}">\n'
            f'<title>BelGomla pattern «الرصة» — tile ({way})</title>\n'
            f'<rect width="{TILE}" height="{TILE}" fill="{ground}"/>\n'
            f'<path fill="{mark_c}" d="{body}{dots}"/>\n<path fill="{loose_c}" d="{loose}"/>\n</svg>\n')


def tile_svg_grid(way):
    ground, dot_c = GRID_WAYS[way]
    d, pitch = grid_tile_paths()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {pitch:g} {pitch:g}">\n'
            f'<title>BelGomla pattern «شبكة النقاط» — tile ({way})</title>\n'
            f'<rect width="{pitch:g}" height="{pitch:g}" fill="{ground}"/>\n<path fill="{dot_c}" d="{d}"/>\n</svg>\n')


def sheet(pattern_id, tile_w, inner, ground, w=1600, h=1000, scale=0.16):
    """A sample sheet: the tile repeated with an SVG <pattern>."""
    tw = tile_w * scale
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
            f'<defs><pattern id="{pattern_id}" width="{tw:g}" height="{tw:g}" patternUnits="userSpaceOnUse">'
            f'<g transform="scale({scale})">{inner}</g></pattern></defs>\n'
            f'<rect width="{w}" height="{h}" fill="{ground}"/>\n<rect width="{w}" height="{h}" fill="url(#{pattern_id})"/>\n</svg>\n')


def main():
    for way, (ground, mark_c, loose_c) in STACK_WAYS.items():
        write(os.path.join(OUT, "tiles", f"belgomla-pattern-stack-{way}-tile.svg"), tile_svg_stack(way))
        body, dots, loose = stack_tile_paths()
        inner = (f'<rect width="{TILE}" height="{TILE}" fill="{ground}"/><path fill="{mark_c}" d="{body}{dots}"/>'
                 f'<path fill="{loose_c}" d="{loose}"/>')
        write(os.path.join(OUT, f"belgomla-pattern-stack-{way}.svg"), sheet(f"stack-{way}", TILE, inner, ground))
    for way, (ground, dot_c) in GRID_WAYS.items():
        write(os.path.join(OUT, "tiles", f"belgomla-pattern-grid-{way}-tile.svg"), tile_svg_grid(way))
        d, pitch = grid_tile_paths()
        inner = f'<rect width="{pitch:g}" height="{pitch:g}" fill="{ground}"/><path fill="{dot_c}" d="{d}"/>'
        write(os.path.join(OUT, f"belgomla-pattern-grid-{way}.svg"), sheet(f"grid-{way}", pitch, inner, ground, scale=0.06))
    print("patterns written")


if __name__ == "__main__":
    main()
