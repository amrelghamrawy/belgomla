"""The single source of BelGomla colours.

Everything that paints a colour imports it from here, and this module reads
brand.json. Change the three core colours there and run build_all.py: the
steps below are derived from them, and the text-safe steps are searched for
so they keep passing WCAG AA whatever the new colours are.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "brand.json"), encoding="utf-8") as _f:
    BRAND = json.load(_f)

PAPER = BRAND["colors"]["paper"].upper()
INK = BRAND["colors"]["ink"].upper()
NUQTA = BRAND["colors"]["nuqta"].upper()
WHITE = "#FFFFFF"
BLACK = "#000000"
WARM = "#8C7F69"   # the brown that darkens Paper into its own shades


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb2hex(c):
    return "#" + "".join(f"{max(0, min(255, round(v))):02X}" for v in c)


def mix(a, b, t):
    """t parts of colour a over (1 - t) parts of colour b, in sRGB."""
    a, b = hex2rgb(a), hex2rgb(b)
    return rgb2hex(tuple(a[i] * t + b[i] * (1 - t) for i in range(3)))


def luminance(h):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in hex2rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def toward(color, target, ground, ratio, start=1.0):
    """The lightest mix of color toward target that reaches ratio on ground."""
    t = start
    while t >= 0:
        c = mix(color, target, t)
        if contrast(c, ground) >= ratio:
            return c
        t -= 0.01
    return target


def lighten_until(color, ground, ratio):
    """Mix color toward ground (lighter) as far as it still keeps ratio on ground."""
    best = color
    for i in range(101):
        c = mix(color, ground, 1 - i / 100)
        if contrast(c, ground) >= ratio:
            best = c
        else:
            break
    return best


# ------------------------------------------------------------------ derived steps
STEPS = {
    "ink-950": mix(INK, BLACK, 0.72),
    "ink-900": INK,
    "ink-800": mix(INK, PAPER, 0.88),
    # muted text: as light as it can be while keeping 5.5:1 on Paper (AA with room)
    "ink-600": lighten_until(INK, PAPER, 5.5),
    # field borders and idle icons: 3:1 on Paper (WCAG non-text contrast)
    "ink-400": lighten_until(INK, PAPER, 3.2),
    "ink-200": mix(INK, PAPER, 0.20),
    "ink-100": mix(INK, PAPER, 0.08),
    "white": WHITE,
    "paper-50": mix(PAPER, WHITE, 0.5),
    "paper-100": PAPER,
    "paper-200": mix(PAPER, WARM, 0.86),
    "paper-300": mix(PAPER, WARM, 0.70),
    "nuqta-100": mix(NUQTA, PAPER, 0.16),
    "nuqta-500": NUQTA,
    "nuqta-600": mix(NUQTA, INK, 0.88),
    # orange text and links on Paper: darkened until 4.5:1
    "nuqta-700": toward(NUQTA, mix(INK, BLACK, 0.5), PAPER, 4.6),
}

# Filled controls (buttons, chips) and the text on them. The accent itself when
# Ink or White reads on it at 4.5:1; otherwise a deeper accent that White reads
# on, while the accent itself stays for the nuqta, shapes and large text.
_best = INK if contrast(INK, NUQTA) >= contrast(WHITE, NUQTA) else WHITE
if contrast(_best, NUQTA) >= 4.5:
    ACCENT_FILL, ON_ACCENT = NUQTA, _best
else:
    ACCENT_FILL, ON_ACCENT = toward(NUQTA, BLACK, WHITE, 4.6), WHITE
ON_ACCENT_NAME = "ink" if ON_ACCENT == INK else "white"
STEPS["nuqta-fill"] = ACCENT_FILL


def name(token, lang="ar"):
    return BRAND["names"][token][lang]


# The accent's colour word in its Arabic forms, and the stock word for Paper:
# text that names a colour reads them, so it stays right after a colour change.
_n = BRAND["names"]["nuqta"]
HUE = {"m": _n["hue"], "f": _n["hue_f"], "def": _n["hue_def"], "adv": _n["hue_adv"],
       "paper": BRAND["names"]["paper"]["hue"], "ink": BRAND["names"]["ink"]["hue"]}
