"""Rebuild the whole BelGomla identity from brand.json, in order.

    python build_all.py            # everything
    python build_all.py --no-render   # SVG/CSS/JSON only, skip PNG/PDF

Needs Python with requirements.txt installed, and Node with the frontend's
Playwright (cd ../../frontend && npm install) for the PNG and PDF renders.
Exits non-zero when a colour change breaks a contrast rule.
"""
from __future__ import annotations

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def node(*jobs):
    subprocess.run(["node", "render.mjs", *jobs], cwd=HERE, check=True)


def favicon_ico():
    try:
        from PIL import Image
    except ImportError:
        print("Pillow missing: favicon.ico not written")
        return
    src = os.path.join(ROOT, "logos", "app-icon", "favicon-48.png")
    if os.path.exists(src):
        Image.open(src).save(os.path.join(ROOT, "logos", "app-icon", "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])


def main():
    os.chdir(HERE)
    sys.path.insert(0, HERE)
    import build_colors
    failures = build_colors.main()
    import build_logos, build_patterns, build_stationery, build_signage
    build_logos.main()
    build_patterns.main()
    build_stationery.main()
    build_signage.main()
    render = "--no-render" not in sys.argv
    if render:
        node("logos", "icons", "patterns", "stationery", "signage")
        favicon_ico()
    import build_guidelines
    build_guidelines.build()
    if render:
        node("guidelines")
    import build_site          # belgomla.app: tokens, logos, icons, share card
    build_site.main()
    if render:
        node("site")
    if failures:
        print("\nContrast check failed:\n  " + "\n  ".join(failures))
        sys.exit(1)
    print("\nBelGomla identity rebuilt.")


if __name__ == "__main__":
    main()
