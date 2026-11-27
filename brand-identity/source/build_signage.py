"""BelGomla signage concept: three A3 spec sheets and the production faces.

  1. Office facade: fascia with built-up letters, projecting light box, glass manifestation.
  2. Interior: reception wall, door plates, a directional sign.
  3. Partner merchant window: a co-branded decal pointing to the merchant's own store.

Drawings are elevations at a stated scale; dimensions are in millimetres.
Sizes and materials are a concept for a sign maker to quote against, not a
survey of a real building: measure the site before production.
Run from this folder:  python build_signage.py
"""
from __future__ import annotations

import os

from palette import ACCENT_FILL, HUE, ON_ACCENT
from svgkit import (AR, INK, NUQTA, PAPER, PT, STEPS, TX, document, hline, icon, lines, logo, mark, nuqta,
                    pattern_defs, qr_path, text, write)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "signage")
W, H = 420, 297          # A3 landscape sheet
MUTED = STEPS["ink-600"]
LINE = STEPS["ink-400"]


# ------------------------------------------------------------------ sheet furniture
def sheet(title, subtitle, number, body, specs, defs=""):
    parts = [f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
             text(W - 16, 22, title, 17, AR, 700),
             text(W - 16, 30, subtitle, 8.5, TX, 400, MUTED),
             text(16, 22, f"لافتات بالجملة · لوحة {number} من 3", 8, TX, 500, MUTED, anchor="end"),
             hline(16, W - 16, 36, STEPS["paper-300"], 0.4),
             body,
             f'<rect x="{W - 118}" y="44" width="102" height="{H - 60}" rx="3" fill="#FFFFFF"/>',
             text(W - 24, 56, "المواصفات", 10, AR, 700)]
    y = 66
    for i, (head, rows) in enumerate(specs, 1):
        parts.append(callout(W - 27, y - 1.3, i))
        parts.append(text(W - 33, y, head, 8.2, TX, 600))
        y += 5.2
        for r in rows:
            parts.append(text(W - 33, y, r, 7, TX, 400, MUTED))
            y += 4.4
        y += 3.5
    parts.append(hline(16, W - 16, H - 10, STEPS["paper-300"], 0.3))
    parts.append(text(W - 16, H - 4.5, "مفهوم تصميمي: تُقاس الواجهة في الموقع قبل التنفيذ، ويعتمد المنفذ المواد والأحمال.", 6.5, TX, 400, MUTED))
    parts.append(text(16, H - 4.5, "belgomla.app", 6.5, TX, 600, INK, rtl=False))
    return document(W, H, "".join(parts), defs=defs, title=f"BelGomla signage — {title}")


def callout(cx, cy, n, d=6.4):
    return nuqta(cx, cy, d, ACCENT_FILL) + text(cx, cy + 1.25, str(n), 7, TX, 700, ON_ACCENT, rtl=False, anchor="middle")


class Drawing:
    """Real millimetres -> sheet millimetres at 1:scale, y measured up from the ground."""

    def __init__(self, ox, oy, scale):
        self.ox, self.oy, self.k = ox, oy, scale

    def x(self, v):
        return self.ox + v / self.k

    def y(self, v):
        return self.oy - v / self.k

    def rect(self, x, y, w, h, fill, extra=""):
        return f'<rect x="{self.x(x):.2f}" y="{self.y(y + h):.2f}" width="{w / self.k:.2f}" height="{h / self.k:.2f}" fill="{fill}"{extra}/>'

    def dim_h(self, x0, x1, y, label, below=False):
        X0, X1, Y = self.x(x0), self.x(x1), self.y(y)
        ty = Y + (4.2 if below else -1.6)
        return (f'<line x1="{X0:.2f}" y1="{Y:.2f}" x2="{X1:.2f}" y2="{Y:.2f}" stroke="{LINE}" stroke-width="0.25"/>'
                + tick(X0, Y) + tick(X1, Y)
                + text((X0 + X1) / 2, ty, label, 6.2, TX, 500, MUTED, rtl=False, anchor="middle"))

    def dim_v(self, x, y0, y1, label, left=True):
        X, Y0, Y1 = self.x(x), self.y(y0), self.y(y1)
        tx = X - 1.6 if left else X + 1.6
        return (f'<line x1="{X:.2f}" y1="{Y0:.2f}" x2="{X:.2f}" y2="{Y1:.2f}" stroke="{LINE}" stroke-width="0.25"/>'
                + tick(X, Y0) + tick(X, Y1)
                + text(tx, (Y0 + Y1) / 2 + 1, label, 6.2, TX, 500, MUTED, rtl=False, anchor="end" if left else "start"))


def tick(x, y, s=1.4):
    """Architectural dimension tick: a short 45° stroke (the pen angle again)."""
    return f'<line x1="{x - s:.2f}" y1="{y + s:.2f}" x2="{x + s:.2f}" y2="{y - s:.2f}" stroke="{INK}" stroke-width="0.35"/>'


def person(d, x, h=1750):
    """A plain figure for scale."""
    k = d.k
    head = 230 / k
    cx = d.x(x)
    top = d.y(h)
    body_w = 420 / k
    return (f'<circle cx="{cx:.2f}" cy="{top + head / 2:.2f}" r="{head / 2:.2f}" fill="{STEPS["ink-400"]}"/>'
            f'<rect x="{cx - body_w / 2:.2f}" y="{top + head + 25 / k:.2f}" width="{body_w:.2f}" height="{(h - 230 - 25) / k:.2f}" rx="{body_w / 2.4:.2f}" fill="{STEPS["ink-400"]}"/>')


# ------------------------------------------------------------------ 1. facade
def facade():
    d = Drawing(ox=44, oy=222, scale=34)
    glass = STEPS["ink-100"]
    frame = STEPS["ink-800"]
    parts = [d.rect(0, 0, 8000, 4800, STEPS["paper-200"]),
             d.rect(0, 4600, 8000, 200, STEPS["paper-300"]),
             d.rect(1000, 0, 6000, 3100, glass)]
    for x in (1000, 2700, 3500, 4500, 5300, 6940):
        parts.append(d.rect(x, 0, 60, 3100, frame))
    parts.append(d.rect(1000, 3040, 6000, 60, frame))
    parts.append(d.rect(3500, 2400, 1000, 60, frame))
    # glass manifestation bands, printed with the pattern
    for y0 in (850, 1400):
        parts.append(d.rect(1060, y0, 5880, 150, "url(#band)"))
    # fascia: Ink panel, built-up letters
    parts.append(d.rect(1000, 3300, 6000, 900, INK))
    g, lw, lh = logo("horizontal", "reversed", d.x(4000), d.y(3300 + 450), h=560 / d.k, anchor="center", valign="middle")
    parts.append(g)
    # projecting light box, seen edge-on, on its bracket
    parts.append(d.rect(7060, 3500, 640, 50, STEPS["ink-600"]))
    parts.append(d.rect(7660, 2700, 90, 600, INK))
    parts.append(person(d, 5800))
    parts.append(f'<line x1="{d.x(-300):.2f}" y1="{d.y(0):.2f}" x2="{d.x(8300):.2f}" y2="{d.y(0):.2f}" stroke="{INK}" stroke-width="0.5"/>')
    parts += [d.dim_h(1000, 7000, 4350, "6000"),
              d.dim_v(800, 3300, 4200, "900"),
              d.dim_v(800, 0, 3300, "3300"),
              d.dim_v(7950, 0, 2700, "2700", left=False),
              d.dim_v(7950, 2700, 3300, "600", left=False),
              d.dim_h(0, 8000, -300, "8000 (يُقاس في الموقع)", below=True)]
    parts += [callout(d.x(1000) + 4, d.y(4200) - 4, 1), callout(d.x(7700), d.y(3300) - 5, 2),
              callout(d.x(1000) + 4, d.y(1000) + 3, 3)]
    parts.append(text(44, 248, "واجهة أمامية · مقياس 1:34 · الأبعاد بالمليمتر", 7, TX, 500, MUTED, anchor="end"))

    # detail: the light box face at 1:10
    detail_x, detail_y, s = 250, 243, 600 / 20
    parts.append(icon(detail_x, detail_y, s))
    parts.append(text(detail_x - 4, detail_y + s / 2 + 1, "تفصيل 2: وجه الصندوق المضيء · 1:20", 6.5, TX, 500, MUTED))

    specs = [
        ("لافتة الواجهة", ["لوح ألومنيوم مركّب ACM سمك 4 مم بلون الحبر،", "6000 × 900 مم، على إطار مخفي.",
                          "الشعار حروف بارزة أكريليك 20 مم بلون الورق،", f"إضاءة LED أمامية 4000K، والنقاط أكريليك {HUE['m']}.",
                          "ارتفاع الشعار 560 مم: يُقرأ بوضوح من نحو 65 م."]),
        ("الصندوق المضيء البارز", ["مزدوج الوجه 600 × 600 مم، عمق 90 مم،", "أيقونة بالجملة على الحبر، زوايا مستديرة 22.5٪.",
                                   "الحافة السفلية على ارتفاع 2700 مم على الأقل."]),
        ("شريطا الزجاج", ["فينيل مصنفر مطبوع بنمط «الرصة» بلون الورق،", "على ارتفاعي 850–1000 و1400–1550 مم،",
                          "حتى يُرى الزجاج ولا يصطدم به أحد."]),
        ("قاعدة القراءة", ["كل 25 مم من ارتفاع الحرف تكفي 3 أمتار", "من مسافة القراءة المريحة.",
                           "الشعار وحده على اللافتة: لا أرقام ولا قوائم."]),
    ]
    defs = pattern_defs("band", "paper", scale=0.0012, ground=STEPS["paper-50"])
    write(os.path.join(OUT, "belgomla-signage-1-facade.svg"),
          sheet("الواجهة الخارجية", "لافتة المكتب: الشعار الأساسي على الحبر، مضاء من الأمام", 1, "".join(parts), specs, defs))


# ------------------------------------------------------------------ 2. interior
PLATES = [("غرفة الاجتماعات", "Meeting room", "104"), ("نجاح التجار", "Merchant success", "105"), ("الإدارة", "Management", "106")]


def plate(x, y, ar, en, num, k=4):
    w, h = 300 / k, 110 / k
    return (f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{8 / k:.2f}" fill="#FFFFFF" stroke="{STEPS["paper-300"]}" stroke-width="0.25"/>'
            + nuqta(x + w - 16 / k - 9 / k, y + 30 / k, 18 / k)
            + text(x + w - 16 / k, y + 64 / k, ar, 24 / k / PT, AR, 600)
            + text(x + w - 16 / k, y + 92 / k, en, 11 / k / PT, TX, 400, MUTED, rtl=False, anchor="end")
            + text(x + 16 / k, y + 64 / k, num, 24 / k / PT, AR, 400, MUTED, rtl=False))


def interior():
    d = Drawing(ox=30, oy=168, scale=25)
    parts = [d.rect(0, 0, 4200, 2800, INK), d.rect(4200, 0, 1600, 2800, "url(#wall)")]
    g, lw, lh = logo("stacked-bilingual", "reversed", d.x(2100), d.y(2000), h=1250 / d.k, anchor="center", valign="middle")
    parts.append(g)
    parts.append(d.rect(1150, 0, 1900, 1050, STEPS["paper-300"]))
    parts.append(d.rect(1150, 1010, 1900, 40, STEPS["paper-50"]))
    parts.append(person(d, 3500))
    parts.append(f'<line x1="{d.x(-200):.2f}" y1="{d.y(0):.2f}" x2="{d.x(6000):.2f}" y2="{d.y(0):.2f}" stroke="{INK}" stroke-width="0.5"/>')
    parts += [d.dim_v(-120, 0, 2800, "2800"), d.dim_h(1475, 2725, 2850, "1250", below=False),
              callout(d.x(2100) + 26, d.y(2300), 1), callout(d.x(5000), d.y(2500), 2)]
    parts.append(text(30, 176, "جدار الاستقبال · مقياس 1:25", 7, TX, 500, MUTED, anchor="end"))

    y0 = 190
    for i, (ar, en, num) in enumerate(PLATES):
        parts.append(plate(30 + i * 84, y0, ar, en, num))
    parts.append(callout(30 + 3 * 84 - 6, y0 + 4, 3))
    # directional sign
    k = 4
    k = 8
    dx, dy, dw, dh = 30, 234, 900 / k, 220 / k
    parts.append(f'<rect x="{dx}" y="{dy}" width="{dw}" height="{dh}" rx="{10 / k}" fill="{INK}"/>')
    rows = [("غرفة الاجتماعات · 104", "→"), ("الاستقبال", "←")]
    for j, (lab, arrow) in enumerate(rows):
        yy = dy + 9.6 + j * 13.2
        parts.append(text(dx + dw - 6, yy, lab, 13, AR, 600, PAPER))
        parts.append(text(dx + 6, yy, arrow, 14, TX, 600, NUQTA, rtl=False))
    parts.append(hline(dx + 5, dx + dw - 5, dy + dh / 2, STEPS["ink-800"], 0.4))
    parts.append(callout(dx + dw + 6, dy + 4, 4))
    parts.append(text(30, 272, "لوحات الأبواب · مقياس 1:4 · اللافتة الإرشادية · مقياس 1:8", 7, TX, 500, MUTED, anchor="end"))

    specs = [
        ("جدار الاستقبال", ["دهان مطفي بلون الحبر.", "الشعار الرأسي ثنائي اللغة، حروف أكريليك 10 مم",
                           "بلون الورق، مثبتة ببعد 15 مم عن الجدار.", "عرض الشعار 1250 مم، ومركزه على 2000 مم."]),
        ("الجدار المجاور", ["ورق جدران مطبوع بنمط «الرصة» على الحبر،", "أو دهان بالاستنسل على جدار واحد فقط."]),
        ("لوحات الأبواب", ["أكريليك أبيض 5 مم، 300 × 110 مم، زوايا 8 مم.", "الاسم Alexandria، والإنجليزية IBM Plex.",
                          f"النقطة {HUE['f']} على جهة البداية (اليمين).", "مركز اللوحة على ارتفاع 1500 مم."]),
        ("اللافتة الإرشادية", ["ألومنيوم مطلي بلون الحبر 900 × 220 مم.", f"الأسهم بلون النقطة، والنص بلون الورق،",
                              "وجهة واحدة في كل سطر."]),
    ]
    defs = pattern_defs("wall", "ink", scale=0.012)
    write(os.path.join(OUT, "belgomla-signage-2-interior.svg"),
          sheet("اللافتات الداخلية", "جدار الاستقبال ولوحات الأبواب والإرشاد", 2, "".join(parts), specs, defs))


# ------------------------------------------------------------------ 3. merchant window
def decal_face(x, y, s, store="مكتبة النور", url="alnoor.belgomla.app"):
    """The 400 x 400 mm co-branded decal, drawn s mm wide."""
    k = s / 400
    p = [f'<rect x="{x:.2f}" y="{y:.2f}" width="{s:.2f}" height="{s:.2f}" rx="{28 * k:.2f}" fill="{INK}"/>',
         mark(x + s / 2, y + 26 * k, 74 * k, fg=PAPER),
         text(x + s / 2, y + 150 * k, "اطلب بالجملة", 52 * k / 0.3528, AR, 800, PAPER, anchor="middle"),
         text(x + s / 2, y + 186 * k, "من متجرنا أونلاين", 26 * k / 0.3528, AR, 600, NUQTA, anchor="middle"),
         f'<rect x="{x + s / 2 - 70 * k:.2f}" y="{y + 208 * k:.2f}" width="{140 * k:.2f}" height="{140 * k:.2f}" rx="{10 * k:.2f}" fill="#FFFFFF"/>',
         qr_path("https://" + url, x + s / 2 - 58 * k, y + 220 * k, 116 * k),
         text(x + s / 2, y + 376 * k, f"{store} · {url}", 15 * k / 0.3528, TX, 600, PAPER, anchor="middle")]
    return "".join(p)


def merchant_window():
    d = Drawing(ox=34, oy=228, scale=25)
    parts = [d.rect(0, 0, 4400, 3400, STEPS["paper-200"]),
             d.rect(400, 500, 3600, 2500, STEPS["ink-100"])]
    for x in (400, 2170, 3940):
        parts.append(d.rect(x, 500, 60, 2500, STEPS["ink-800"]))
    parts += [d.rect(400, 500, 3600, 60, STEPS["ink-800"]), d.rect(400, 2940, 3600, 60, STEPS["ink-800"])]
    # merchant's own sign (their identity, not ours)
    parts.append(d.rect(400, 3050, 3600, 300, STEPS["ink-600"]))
    parts.append(text(d.x(2200), d.y(3200) + 2.2, "لافتة المحل نفسه بهويته", 8, TX, 500, PAPER, anchor="middle"))
    # the decal at eye level: centre 1450 mm, on the door-side pane
    s = 400 / d.k
    parts.append(decal_face(d.x(2500), d.y(1650), s))
    parts.append(person(d, 1300))
    parts.append(f'<line x1="{d.x(-200):.2f}" y1="{d.y(0):.2f}" x2="{d.x(4600):.2f}" y2="{d.y(0):.2f}" stroke="{INK}" stroke-width="0.5"/>')
    parts += [d.dim_v(4200, 0, 1250, "1250", left=False), d.dim_v(4200, 1250, 1650, "400", left=False),
              callout(d.x(2500) - 5, d.y(1650) - 1, 1)]
    parts.append(text(34, 240, "واجهة محل تاجر شريك · مقياس 1:25", 7, TX, 500, MUTED, anchor="end"))

    parts.append(decal_face(219, 58, 76))
    parts.append(text(257, 142, "تفصيل: الملصق · مقياس 1:5.3", 6.5, TX, 500, MUTED, anchor="middle"))
    parts.append(callout(213, 62, 2))

    specs = [
        ("مكانه", ["على زجاج الواجهة بجوار الباب،", "مركزه على ارتفاع 1450 مم: مستوى العين.",
                  "لافتة المحل الأصلية تبقى كما هي."]),
        ("الملصق", ["فينيل لاصق من الخارج 400 × 400 مم، طباعة UV.", "اسم المتجر وعنوانه على بالجملة ورمز QR",
                   "يفتح متجره هو: يرى المشتري منتجات هذا التاجر وحده.", "QR بحجم 140 مم على أرضية بيضاء مع هامش."]),
        ("لماذا مشترك", ["المتجر متجر التاجر بهويته وألوانه (D67)،", "وبالجملة توقّع في الأسفل فقط.",
                        "هنا يحمل الملصق ألوان بالجملة لأنه", "من مواد المنصة التي تصل للتاجر جاهزة."]),
    ]
    write(os.path.join(OUT, "belgomla-signage-3-merchant-window.svg"),
          sheet("ملصق واجهة التاجر", "يدل زبائن التاجر على متجره أونلاين", 3, "".join(parts), specs))


# ------------------------------------------------------------------ production faces
def production():
    prod = os.path.join(OUT, "production")
    g, lw, lh = logo("horizontal", "reversed", 3000, 450, h=560, anchor="center", valign="middle")
    write(os.path.join(prod, "fascia-6000x900.svg"),
          document(6000, 900, f'<rect width="6000" height="900" fill="{INK}"/>' + g, title="BelGomla fascia 6000 x 900 mm"))
    write(os.path.join(prod, "lightbox-600x600.svg"), document(600, 600, icon(0, 0, 600), title="BelGomla light box face 600 x 600 mm"))
    for ar, en, num in PLATES:
        write(os.path.join(prod, f"door-plate-{num}.svg"), document(300, 110, plate(0, 0, ar, en, num, k=1).replace(
            'stroke-width="0.25"', 'stroke-width="1"'), title=f"BelGomla door plate {num}"))
    write(os.path.join(prod, "merchant-decal-400x400.svg"), document(400, 400, decal_face(0, 0, 400), title="Merchant window decal 400 x 400 mm"))


def main():
    facade()
    interior()
    merchant_window()
    production()
    print("signage written")


if __name__ == "__main__":
    main()
