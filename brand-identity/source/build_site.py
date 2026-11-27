"""Carry the identity to belgomla.app (marketing/site, D113).

The page is built on the taste-skill kit, whose colours and faces are the
--p-* and --font-* tokens. This writes them from brand.json into
marketing/site/assets/brand/brand.css, copies the logo files, favicon and
touch icon next to the page, sets theme-color, and draws the share card.
The page links brand.css after the kit's CSS; nothing else on it names a colour.

Run from this folder (build_all.py runs it):  python build_site.py
"""
from __future__ import annotations

import os
import re
import shutil

from palette import ACCENT_FILL, INK, NUQTA, ON_ACCENT, PAPER, STEPS, WHITE, contrast, lighten_until
from svgkit import AR, TX, document, logo, pattern_defs, text, write

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = os.path.join(os.path.dirname(ROOT), "marketing", "site")
BRAND = os.path.join(SITE, "assets", "brand")

LOGOS = ["belgomla-horizontal-primary.svg", "belgomla-horizontal-reversed.svg",
         "belgomla-wordmark-ar-primary.svg", "belgomla-mark-primary.svg"]


def tokens():
    # the site's checker asks running text in grey for 7:1 (AAA), stricter than the brand's 4.5:1 ink-600
    muted = lighten_until(INK, PAPER, 7.1)
    inv_muted = lighten_until(PAPER, INK, 7.1)
    return f"""/* BelGomla identity for belgomla.app (D115). Generated from brand-identity/source/brand.json
   by build_site.py: edit there and run build_all.py, not here. */
:root {{
  /* the kit's palette tokens: Paper ground, Ink text, the orange as accent;
     buttons fill with the deeper orange that white reads on ({contrast(WHITE, ACCENT_FILL):.2f}:1) */
  --p-bg: {PAPER}; --p-surface: {STEPS["paper-200"]}; --p-ink: {INK}; --p-muted: {muted};
  --p-accent: {NUQTA}; --p-accent-ink: {ON_ACCENT}; --p-action: {ACCENT_FILL}; --p-action-ink: {ON_ACCENT};
  --p-accent-text: {STEPS["nuqta-700"]};  /* small orange text on light grounds */
  --p-line: {STEPS["paper-300"]};          /* rules and borders on light grounds */
  --p-inv-bg: {INK}; --p-inv-surface: {STEPS["ink-800"]}; --p-inv-ink: {PAPER}; --p-inv-muted: {inv_muted};
  --p-inv-accent: {NUQTA}; --p-inv-accent-ink: {ON_ACCENT}; --p-inv-action: {ACCENT_FILL}; --p-inv-action-ink: {ON_ACCENT};
  /* type: Alexandria for headings, IBM Plex Sans Arabic for text and figures; no negative
     tracking, it breaks Arabic joining */
  --font-display: "Alexandria", "IBM Plex Sans Arabic", system-ui, sans-serif;
  --font-text: "IBM Plex Sans Arabic", system-ui, sans-serif;
  --font-mono: "IBM Plex Sans Arabic", ui-monospace, monospace;
  --display-weight: 600;
  --display-tracking: 0; --display-tracking-xl: 0;
  /* the legal pages (legal.css) */
  --bg: var(--p-bg); --surface: var(--p-surface); --ink: var(--p-ink); --muted: var(--p-muted);
  --accent: {STEPS["nuqta-700"]}; --line: {STEPS["paper-300"]};
}}
"""


def share_card():
    """The 1200 x 630 link preview: the mark's pattern beside the logo, never under it."""
    W, H = 1200 * 0.264583, 630 * 0.264583   # in mm, so the shared helpers place things
    defs = pattern_defs("p", "ink-nuqta", scale=0.0055)
    split = W * 0.42
    g, w, h = logo("stacked-bilingual", "reversed", split + (W - split) / 2, H / 2 - 6, h=H * 0.5, anchor="center", valign="middle")
    body = (f'<rect width="{W}" height="{H}" fill="{INK}"/><rect width="{split:.2f}" height="{H}" fill="url(#p)"/>' + g
            + text(split + (W - split) / 2, H / 2 + H * 0.25 + 8, "متجر جملة أونلاين باسمك", 15, AR, 600, PAPER, anchor="middle"))
    return document(W, H, body, defs=defs, title="BelGomla share card")


def theme_color(path):
    with open(path, encoding="utf-8") as f:
        s = f.read()
    s2 = re.sub(r'<meta name="theme-color" content="[^"]*">', f'<meta name="theme-color" content="{PAPER}">', s)
    if s2 != s:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(s2)


def main():
    if not os.path.isdir(SITE):
        print("marketing/site not found: site not updated")
        return
    os.makedirs(BRAND, exist_ok=True)
    write(os.path.join(BRAND, "brand.css"), tokens())
    for name in LOGOS:
        shutil.copyfile(os.path.join(ROOT, "logos", "svg", name), os.path.join(BRAND, name))
    icons = os.path.join(ROOT, "logos", "app-icon")
    shutil.copyfile(os.path.join(icons, "favicon.svg"), os.path.join(SITE, "favicon.svg"))
    for src, dst in [("favicon.ico", "favicon.ico"), ("belgomla-icon-ink-180.png", "apple-touch-icon.png")]:
        if os.path.exists(os.path.join(icons, src)):
            shutil.copyfile(os.path.join(icons, src), os.path.join(SITE, dst))
    write(os.path.join(BRAND, "share-card.svg"), share_card())
    for page in ("index.html", "terms.html", "privacy.html", "credits.html"):
        p = os.path.join(SITE, page)
        if os.path.exists(p):
            theme_color(p)
    print("site brand files written")


if __name__ == "__main__":
    main()
