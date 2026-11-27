"""BelGomla colour system: tokens, swatch files and the contrast table.

Writes ../colors/{belgomla-colors.css, .json, .gpl, .ase, contrast.md}.
Colours come from brand.json via palette.py. Print values (CMYK, Pantone)
are stated by hand in brand.json for the three core colours only, as
starting points: a screen orange this saturated sits outside most CMYK
gamuts, so the printer proofs them on the real stock before a run.

Run from this folder:  python build_colors.py
"""
from __future__ import annotations

import json
import os
import struct

from palette import BRAND, HUE, INK, NUQTA, ON_ACCENT_NAME, PAPER, STEPS, contrast, hex2rgb, name

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "colors")

# group, token, Arabic name, English name, role
PALETTE = [
    ("core", "paper", f"{name('paper')}", name("paper", "en"), "الأرضية: خلفيات الصفحات والمطبوعات والشاشات"),
    ("core", "ink", f"{name('ink')}", name("ink", "en"), "لون العلامة: النصوص والشعار والأسطح الداكنة"),
    ("core", "nuqta", f"{name('nuqta')}", name("nuqta", "en"), "اللمسة: النقطة والإجراء الأهم وإشارة واحدة في كل مساحة"),
    ("ink", "ink-950", "حبر ٩٥٠", "Ink 950", "أعمق سطح داكن، ظل اللافتات"),
    ("ink", "ink-900", "حبر ٩٠٠", "Ink 900", "اللون الأساسي"),
    ("ink", "ink-800", "حبر ٨٠٠", "Ink 800", "سطح ثانٍ فوق الحبر، ولون النمط على الحبر"),
    ("ink", "ink-600", "حبر ٦٠٠", "Ink 600", "النص الثانوي على الورق"),
    ("ink", "ink-400", "حبر ٤٠٠", "Ink 400", "حدود الحقول والأيقونات غير النشطة، ليس للنص"),
    ("ink", "ink-200", "حبر ٢٠٠", "Ink 200", "الفواصل وخطوط الجداول"),
    ("ink", "ink-100", "حبر ١٠٠", "Ink 100", "تظليل خفيف للصفوف والأقسام"),
    ("paper", "white", "أبيض", "White", "البطاقات والألواح فوق الورق، وورق الطباعة العادي"),
    ("paper", "paper-50", "ورق ٥٠", "Paper 50", "سطح مرفوع فوق الورق"),
    ("paper", "paper-100", "ورق ١٠٠", "Paper 100", "الأرضية الأساسية"),
    ("paper", "paper-200", "ورق ٢٠٠", "Paper 200", "المساحات المظللة، ولون النمط على الورق"),
    ("paper", "paper-300", "ورق ٣٠٠", "Paper 300", "الخطوط على الورق"),
    ("nuqta", "nuqta-100", "نقطة ١٠٠", "Nuqta 100", "خلفية ناعمة لشارة أو تنبيه"),
    ("nuqta", "nuqta-500", "نقطة ٥٠٠", "Nuqta 500", "اللمسة الأساسية"),
    ("nuqta", "nuqta-600", "نقطة ٦٠٠", "Nuqta 600", f"زر {HUE['m']} عند المرور أو الضغط"),
    ("nuqta", "nuqta-700", "نقطة ٧٠٠", "Nuqta 700", f"نص أو رابط {HUE['m']} على الورق"),
    ("nuqta", "nuqta-fill", "نقطة: تعبئة", "Nuqta fill",
     f"تعبئة الأزرار والشارات، والنص عليها {'أبيض' if ON_ACCENT_NAME == 'white' else 'بلون الحبر'}"),
]
HEX = {"paper": PAPER, "ink": INK, "nuqta": NUQTA, **STEPS}

# (foreground, background, use, minimum ratio it must keep)
PAIRS = [
    ("ink", "paper", "النص الأساسي على الورق", 4.5),
    ("ink", "white", "النص على البطاقات البيضاء", 4.5),
    ("ink-600", "paper", "النص الثانوي على الورق", 4.5),
    ("paper", "ink", "النص على الحبر", 4.5),
    ("nuqta", "ink", f"{HUE['def']} على الحبر: أشكال ونص كبير", 3.0),
    (ON_ACCENT_NAME, "nuqta-fill", f"النص على زر {HUE['m']}", 4.5),
    ("nuqta-700", "paper", f"رابط {HUE['m']} على الورق", 4.5),
    ("ink-400", "paper", "حد حقل أو أيقونة غير نشطة", 3.0),
    ("white", "nuqta", f"الأبيض على {HUE['def']} نفسه", None),
    ("ink", "nuqta", f"الحبر على {HUE['def']} نفسه", None),
    ("nuqta", "paper", f"{HUE['def']} على الورق: للنقطة والأشكال الكبيرة فقط", None),
]


def write(fname, data):
    os.makedirs(OUT, exist_ok=True)
    mode = "wb" if isinstance(data, bytes) else "w"
    with open(os.path.join(OUT, fname), mode, **({} if mode == "wb" else {"encoding": "utf-8", "newline": "\n"})) as f:
        f.write(data)


def ase(colors):
    """Adobe Swatch Exchange 1.0: one group of RGB swatches."""
    def block(btype, body):
        return struct.pack(">HI", btype, len(body)) + body

    def utf16(s):
        s += "\0"
        return struct.pack(">H", len(s)) + s.encode("utf-16-be")

    blocks = [block(0xC001, utf16("BelGomla"))]
    for label, hx in colors:
        r, g, b = (v / 255 for v in hex2rgb(hx))
        blocks.append(block(0x0001, utf16(f"{label} {hx}") + b"RGB " + struct.pack(">fffH", r, g, b, 2)))
    blocks.append(block(0xC002, b""))
    return b"ASEF" + struct.pack(">HHI", 1, 0, len(blocks)) + b"".join(blocks)


def main():
    colors = []
    for group, token, ar, en, role in PALETTE:
        hx = HEX[token]
        colors.append({"token": token, "group": group, "hex": hx, "rgb": list(hex2rgb(hx)),
                       "print": BRAND["print"].get(token), "name_ar": ar, "name_en": en, "role": role,
                       "on_paper": round(contrast(hx, PAPER), 2), "on_ink": round(contrast(hx, INK), 2)})
    pairs, failures = [], []
    for fg, bg, use, need in PAIRS:
        r = round(contrast(HEX[fg], HEX[bg]), 2)
        pairs.append({"fg": fg, "bg": bg, "use": use, "ratio": r, "required": need})
        if need and r < need:
            failures.append(f"{fg} on {bg} is {r}:1, needs {need}:1 ({use})")

    write("belgomla-colors.json", json.dumps({
        "name": "BelGomla colour system",
        "generated_from": "source/brand.json",
        "proportions": BRAND["proportions"],
        "on_accent": ON_ACCENT_NAME,
        "print_note": "CMYK and Pantone are starting values for the core colours: check them against a printed swatch book and proof on the real stock.",
        "colors": colors,
        "pairs": pairs,
    }, ensure_ascii=False, indent=1))

    css = ["/* BelGomla colour tokens. Generated from source/brand.json by build_colors.py: edit there, not here. */",
           ":root {"]
    css += [f"  --bg-{c['token']}: {c['hex']};  /* {c['name_en']}: {c['role']} */" for c in colors if c["group"] != "core"]
    css += ["", "  /* roles */",
            "  --bg-ground: var(--bg-paper-100);",
            "  --bg-surface: var(--bg-white);",
            "  --bg-text: var(--bg-ink-900);",
            "  --bg-text-muted: var(--bg-ink-600);",
            "  --bg-line: var(--bg-ink-200);",
            "  --bg-accent: var(--bg-nuqta-500);",
            "  --bg-accent-text: var(--bg-nuqta-700);",
            f"  --bg-on-accent: var(--bg-{'ink-900' if ON_ACCENT_NAME == 'ink' else 'white'});",
            "}", ""]
    write("belgomla-colors.css", "\n".join(css))

    gpl = ["GIMP Palette", "Name: BelGomla", "Columns: 6", "#"]
    gpl += [f"{c['rgb'][0]:3d} {c['rgb'][1]:3d} {c['rgb'][2]:3d}\t{c['name_en']} {c['hex']}" for c in colors if c["group"] != "core"]
    write("belgomla-colors.gpl", "\n".join(gpl) + "\n")
    write("belgomla-colors.ase", ase([(c["name_en"], c["hex"]) for c in colors if c["group"] != "core"]))

    md = ["# BelGomla contrast table", "",
          "Generated from `source/brand.json`. WCAG 2.2: body text needs 4.5:1; large text (24px, or 18.7px bold) and UI shapes need 3:1.", "",
          "| Foreground | Background | Ratio | Body text | Large text / shapes | Use |", "|---|---|---|---|---|---|"]
    for p in pairs:
        r = p["ratio"]
        md.append(f"| {p['fg']} `{HEX[p['fg']]}` | {p['bg']} `{HEX[p['bg']]}` | {r:.2f}:1 | "
                  f"{'pass' if r >= 4.5 else 'fail'} | {'pass' if r >= 3 else 'fail'} | {p['use']} |")
    write("contrast.md", "\n".join(md) + "\n")

    for p in pairs:
        print(f"  {p['fg']:>10} on {p['bg']:<6} {p['ratio']:5.2f}:1")
    if failures:
        print("\nWARNING: these pairings no longer reach their contrast:\n  " + "\n  ".join(failures))
    return failures


if __name__ == "__main__":
    main()
