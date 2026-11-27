"""BelGomla brand guidelines: one self-contained HTML book (A4 landscape pages).

Everything in it comes from the same sources as the files it documents:
colours from brand.json (palette.py), logos and diagrams from build_logos,
stationery and signage previews from their rendered PNGs (embedded). Run it
after the other builders and `node render.mjs`; render.mjs then prints it to PDF.
Run from this folder:  python build_guidelines.py
"""
from __future__ import annotations

import base64
import html
import json
import os

import build_logos as BL
from build_logos import COLORWAYS, Group, Shape, d_attr, lockups, logo_mark, rhombus, shape_text, to_svg
from build_patterns import STACK_WAYS, GRID_WAYS
from palette import ACCENT_FILL, BRAND, HUE, INK, NUQTA, ON_ACCENT, ON_ACCENT_NAME, PAPER, STEPS, WHITE, contrast

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "guidelines", "belgomla-brand-guidelines.html")
G = lockups()
COLORS = json.load(open(os.path.join(ROOT, "colors", "belgomla-colors.json"), encoding="utf-8"))
HEX = {c["token"]: c["hex"] for c in COLORS["colors"]}
VERSION = "الإصدار 1.0 · نوفمبر 2026"


# ------------------------------------------------------------------ helpers
def esc(s):
    return html.escape(s, quote=False)


def logo(name, colorway="primary", h="20mm", w=None, style=""):
    svg = to_svg(G[name], colorway if isinstance(colorway, str) else "primary")
    size = f"width:{w};height:auto;" if w else f"height:{h};width:auto;"
    return svg.replace("<svg ", f'<svg style="{size}display:block;{style}" ', 1)


def data_uri(rel, mime="image/png"):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return ""
    return f"data:{mime};base64," + base64.b64encode(open(p, "rb").read()).decode()


def img(rel, alt, style=""):
    src = data_uri(rel)
    return f'<img src="{src}" alt="{esc(alt)}" style="{style}">' if src else f'<div class="missing">{esc(rel)}</div>'


def pattern_svg(rel, style=""):
    svg = open(os.path.join(ROOT, rel), encoding="utf-8").read()
    svg = svg.replace('width="1600" height="1000"', 'preserveAspectRatio="xMidYMid slice"', 1)
    return svg.replace("<svg ", f'<svg style="display:block;width:100%;height:100%;{style}" ', 1)


def group_svg(g: Group, fg=INK, accent=NUQTA, pad=0.06, extra="", style="", vb_pad=None):
    x0, y0, x1, y1 = g.bbox()
    p = vb_pad if vb_pad is not None else pad * max(x1 - x0, y1 - y0)
    body = "".join(d_attr(s.ops, y1 + p, x0 - p) for s in g.shapes if s.role == "body")
    acc = "".join(d_attr(s.ops, y1 + p, x0 - p) for s in g.shapes if s.role == "accent")
    w, h = x1 - x0 + 2 * p, y1 - y0 + 2 * p
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" style="display:block;{style}">'
            f'<path fill="{fg}" d="{body}"/><path fill="{accent}" d="{acc}"/>{extra}</svg>')


# ------------------------------------------------------------------ diagrams
def construction():
    """The mark on its grid: 60 U across, five nuqtas of 12 U."""
    m = logo_mark()
    x0, y0, x1, y1 = m.bbox()
    U, S = BL.U, x1 - x0
    body = "".join(d_attr(s.ops, y1, x0) for s in m.shapes if s.role == "body")
    dot = "".join(d_attr(s.ops, y1, x0) for s in m.shapes if s.role == "accent")
    c = S / 2
    grid = "".join(f'<line x1="{i * 12 * U}" y1="0" x2="{i * 12 * U}" y2="{S}"/><line x1="0" y1="{i * 12 * U}" x2="{S}" y2="{i * 12 * U}"/>'
                   for i in range(6))
    w = BL.WINDOW
    window = f'M{c} {c - w}L{c + w} {c}L{c} {c + w}L{c - w} {c}Z'
    lab = lambda x, y, t, a="middle": f'<text x="{x}" y="{y}" text-anchor="{a}">{esc(t)}</text>'
    q = w / 2 + 70                      # outside the middle of a window edge, in an empty corner
    xo = BL.FLAP_HALF + BL.FLAP / 2
    ann = [lab(c, -70, "60U"),
           f'<line x1="0" y1="-40" x2="{S}" y2="-40" class="dim"/>',
           lab(c, c + BL.NUQTA_D / 2 + 110, "12U"),
           f'<line x1="{c}" y1="{S - 6 * U}" x2="{c}" y2="{S}" class="dim2"/>',
           lab(c + xo + 130, S - 2.2 * U, "6U"),
           lab(c + w * 0.62 + 40, c + w * 0.62 + 40, "4U"),
           lab(c - q, c - q, "25U")]
    return (f'<svg viewBox="-260 -170 {S + 520} {S + 300}" class="construction" style="display:block;width:100%;height:100%">'
            f'<g class="grid">{grid}</g><path d="{body}" fill="{INK}" fill-opacity=".92"/><path d="{dot}" fill="{NUQTA}"/>'
            f'<path d="{window}" class="window"/>{"".join(ann)}</svg>')


def wordmark_plain():
    g = Group()
    for cluster, contours in shape_text("بالجملة", 800):
        for c in contours:
            g.shapes.append(Shape("body", c))
    return g


def clear_space():
    g = G["horizontal"]
    x0, y0, x1, y1 = g.bbox()
    H = y1 - y0
    X = H / 2
    pad = X + H * 0.35
    body = "".join(d_attr(s.ops, y1 + pad, x0 - pad) for s in g.shapes if s.role == "body")
    acc = "".join(d_attr(s.ops, y1 + pad, x0 - pad) for s in g.shapes if s.role == "accent")
    W, Hh = x1 - x0 + 2 * pad, H + 2 * pad
    o = pad - X
    rect = f'<rect x="{o}" y="{o}" width="{W - 2 * o}" height="{Hh - 2 * o}" class="zone"/>'
    inner = f'<rect x="{pad}" y="{pad}" width="{x1 - x0}" height="{H}" class="edge"/>'
    xs = "".join(f'<rect x="{x}" y="{y}" width="{X}" height="{X}" class="x"/><text x="{x + X / 2}" y="{y + X / 2 + X * 0.12}" text-anchor="middle" class="xl">X</text>'
                 for x, y in [(o, pad), (pad + x1 - x0, pad), (pad, o), (pad, pad + H)])
    return (f'<svg viewBox="0 0 {W:.0f} {Hh:.0f}" class="clear" style="display:block;width:100%">{rect}{inner}{xs}'
            f'<path fill="{INK}" d="{body}"/><path fill="{NUQTA}" d="{acc}"/></svg>')


def misuse_tiles():
    base = lambda **k: logo("horizontal", "primary", h="11mm", **k)
    rearranged = Group()
    ar, mk = G["wordmark-ar"], G["mark"]
    ax0, ay0, ax1, ay1 = ar.bbox()
    m = mk.scaled_h(ay1 - ay0).moved_to(ax0 - 0.3 * (ay1 - ay0), (ay0 + ay1) / 2, "right", "middle")
    rearranged = ar + m
    wrong_font = (f'<div style="display:flex;align-items:center;gap:3mm;direction:rtl">{logo("mark", "primary", h="11mm")}'
                  f'<span style="font:700 26pt/1 \'Times New Roman\',serif;color:{INK}">بالجملة</span></div>')
    recolor = to_svg(G["horizontal"], "primary").replace(INK, "#7A3FD0").replace(NUQTA, "#D4A017")
    orange_letters = to_svg(G["horizontal"], "primary").replace(f'fill="{INK}"', 'fill="TMP"').replace(f'fill="{NUQTA}"', f'fill="{INK}"').replace('fill="TMP"', f'fill="{NUQTA}"')
    sized = lambda s: s.replace("<svg ", '<svg style="height:11mm;width:auto;display:block" ', 1)
    tiles = [
        ("لا تمط الشعار ولا تضغطه", logo("horizontal", "primary", h="10mm", style="transform:scaleX(1.3)")),
        ("لا تدوّره", base(style="transform:rotate(-14deg)")),
        ("لا تغيّر ألوانه", sized(recolor)),
        (f"لا تجعل الحروف {HUE['f']}", sized(orange_letters)),
        ("لا تضف ظلاً أو تأثيرات", base(style="filter:drop-shadow(1.2mm 1.4mm .8mm rgba(0,0,0,.45))")),
        ("لا تبدّل مكان الرمز", group_svg(rearranged, style="height:11mm;width:auto")),
        ("لا تكتب الاسم بخط آخر", wrong_font),
        ("لا تضعه على خلفية مزدحمة", f'<div style="padding:4mm 5mm;background:repeating-linear-gradient(45deg,{NUQTA} 0 3mm,{PAPER} 3mm 6mm,{STEPS["ink-400"]} 6mm 8mm)">{base()}</div>'),
    ]
    return "".join(f'<figure class="bad"><div class="bad-art">{art}</div><figcaption><span class="no" aria-hidden="true"></span>{esc(cap)}</figcaption></figure>'
                   for cap, art in tiles)


# ------------------------------------------------------------------ pages
PAGES: list[tuple[str, str, str, bool]] = []   # (section, title for toc, html, dark)


def page(section, title, body, dark=False, toc=True):
    PAGES.append((section, title if toc else "", body, dark))


def head(eyebrow, title, lead=None):
    out = f'<p class="eyebrow">{esc(eyebrow)}</p><h1>{esc(title)}</h1>'
    if lead:
        out += f'<p class="lead">{esc(lead)}</p>'
    return out


def cover():
    body = f'''
<div class="cover">
  <div class="cover-mark">{group_svg(logo_mark(), PAPER, NUQTA, pad=0.02, style="width:100%;height:auto")}</div>
  <div class="cover-text">
    {logo("wordmark-bilingual", "reversed", h="30mm")}
    <p class="cover-title">دليل الهوية البصرية</p>
    <p class="cover-sub">Brand identity guidelines · {esc(VERSION)}</p>
  </div>
</div>'''
    page("", "", body, dark=True, toc=False)


def contents():
    rows = []
    n = 0
    seen = set()
    for i, (section, title, _, _) in enumerate(PAGES):
        if title and title not in seen:
            seen.add(title)
            rows.append(f'<li><span class="toc-t">{esc(title)}</span><span class="toc-dots"></span><span class="toc-n">{i + 1}</span></li>')
    return rows


def about():
    traits = [("واضحة", "كل شاشة وكل ورقة تبدأ بما يحتاج فعلاً الآن، ثم التفاصيل."),
              ("دقيقة", "الفلوس والكميات لا تحتمل لبساً: أرقام واضحة ومحاذاة سليمة."),
              ("قريبة", "تتكلم لغة التاجر المصري، وتصل إليه حيث يعمل: الموبايل وواتساب."),
              ("عملية", "تعمل في اليد وعلى المكتب، من غير زخرفة لا تخدم شيئاً.")]
    t = "".join(f'<div class="trait"><span class="tn"></span><h3>{esc(a)}</h3><p>{esc(b)}</p></div>' for a, b in traits)
    body = f'''{head("العلامة", "بالجملة: متجر الجملة الخاص بكل تاجر")}
<div class="cols">
  <div class="col">
    <p class="big">بالجملة منصة تعطي كل تاجر جملة متجراً على عنوان باسمه، ولوحة يدير منها الطلبات والمخزون والتحصيل.
    عملاؤه من أصحاب المكتبات والمحلات يطلبون من الموبايل، ويرون منتجاته وحده.</p>
    <p>ليست سوقاً يجمع التجار، بل متجر التاجر ومكتبه الخلفي. لذلك تظهر هوية بالجملة كاملة في لوحة التحكم وفي مواد المنصة،
    بينما يبقى متجر كل تاجر بهويته وألوانه، وتوقّع بالجملة في أسفله فقط.</p>
    <dl class="facts"><dt>لمن</dt><dd>تجار الجملة وفرقهم: المالك على الموبايل، والمبيعات والمخزن والحسابات على المكتب.</dd>
    <dt>وعملاؤهم</dt><dd>أصحاب المكتبات والمحلات الذين يطلبون بالكمية.</dd>
    <dt>اللغة</dt><dd>العربية أولاً، من اليمين إلى اليسار، والإنجليزية حين يلزم.</dd></dl>
  </div>
  <div class="col traits">{t}</div>
</div>'''
    page("العلامة", "العلامة وشخصيتها", body)


def idea():
    m = logo_mark()
    parts = [("الكرتونة", "الجملة تتباع بالكرتونة. الرمز كرتونة مفتوحة نراها من فوق: أربع ضلف مفتوحة حول البضاعة."),
             ("النقطة", f"في قلب الكرتونة نقطة {HUE['f']}: الوحدة. وفي الخط العربي تُقاس الحروف بالنقطة، فهي وحدة القياس في الكتابة وفي الطلب معاً."),
             ("زاوية القلم", "أطراف الضلف مقطوعة بزاوية 45°، زاوية القلم نفسها التي قُطعت بها حروف «بالجملة». والأطراف الثمانية ترسم حول النقطة الصغيرة نقطة أكبر: الوحدة داخل الجملة."),
             ("المربّعة", "الشكل رباعي الفصوص من زخارف العمارة الإسلامية في مصر، في المشربيات والبلاط، فيبدو مألوفاً لأول نظرة.")]
    items = "".join(f'<div class="idea"><h3>{esc(a)}</h3><p>{esc(b)}</p></div>' for a, b in parts)
    body = f'''{head("الفكرة", "الكرتونة والنقطة")}
<div class="cols idea-cols">
  <div class="col idea-art">{group_svg(m, INK, NUQTA, pad=0.04, style="width:100%;height:auto")}</div>
  <div class="col">{items}</div>
</div>'''
    page("الفكرة", "الفكرة: الكرتونة والنقطة", body)


def primary():
    body = f'''{head("الشعار", "الشعار الأساسي", "الرمز على اليمين حيث تبدأ القراءة، والاسم على يساره. هذا هو الشعار الافتراضي في كل مكان يتسع له.")}
<div class="stage stage-paper">{logo("horizontal", "primary", h="38mm")}</div>
<div class="row2">
  <div class="stage stage-ink small">{logo("horizontal", "reversed", h="16mm")}</div>
  <div class="stage stage-white small">{logo("horizontal-bilingual", "primary", h="19mm")}</div>
</div>'''
    page("الشعار", "الشعار الأساسي", body)


def mark_page():
    body = f'''{head("الرمز", "بناء الرمز", "الرمز مرسوم على شبكة من وحدة واحدة U. النقطة 12U، وعرض الرمز 60U: خمس نقاط في خمس، كما تُقاس الحروف بالنقاط.")}
<div class="cols">
  <div class="col construct">{construction()}</div>
  <div class="col">
    <table class="spec"><tbody>
      <tr><th>النقطة</th><td>12U، مربع مائل 45°</td></tr>
      <tr><th>سُمك الضلفة</th><td>6U: نصف نقطة</td></tr>
      <tr><th>الفتحة بين ضلفتين</th><td>4U: ثلث نقطة</td></tr>
      <tr><th>عرض الضلفة</th><td>15U من الخارج و9U من الداخل</td></tr>
      <tr><th>نصف قطر الزاوية</th><td>9U</td></tr>
      <tr><th>شباك الأطراف</th><td>معيّن نصف قطره 25U</td></tr>
      <tr><th>العرض الكلي</th><td>60U</td></tr>
    </tbody></table>
    <p class="note">لا يُعاد رسم الرمز يدوياً. الملفات الأصلية في <bdi>logos/svg</bdi>، ومولّدها <bdi>source/build_logos.py</bdi>.</p>
  </div>
</div>'''
    page("الرمز", "بناء الرمز", body)


def wordmark_page():
    plain = group_svg(wordmark_plain(), STEPS["ink-400"], STEPS["ink-400"], pad=0.04, style="width:100%;height:auto")
    custom = group_svg(G["wordmark-ar"], INK, NUQTA, pad=0.04, style="width:100%;height:auto")
    body = f'''{head("الاسم", "الشعار النصي العربي", "«بالجملة» مبني على خط Alexandria بوزن 800، ثم عُدّل في ثلاثة مواضع حتى صار حروفاً خاصة بالعلامة.")}
<div class="cols">
  <div class="col">
    <p class="cap">الخط كما هو</p>{plain}
    <p class="cap">بعد التعديل</p>{custom}
  </div>
  <div class="col">
    <div class="idea"><h3>زاوية القلم</h3><p>رؤوس الألف واللامين وسنّ الباء مقطوعة بزاوية 45°، أعلى من اليمين، كما يقطعها القلم. هي زاوية أطراف الرمز نفسها.</p></div>
    <div class="idea"><h3>النقاط معيّنات</h3><p>النقاط المستديرة صارت معيّنات: نقطة الخط العربي، ونقطة الرمز.</p></div>
    <div class="idea"><h3>نقطة الباء {HUE['f']}</h3><p>النقطة الأولى في الاسم تحمل لون العلامة. هي اللمسة {HUE['f']} الوحيدة في الشعار النصي.</p></div>
    <p class="note">الشعار النصي ملف مرسوم وليس نصاً يُكتب: لا تكتب «بالجملة» بالخط وتعتبره شعاراً.</p>
  </div>
</div>'''
    page("الاسم", "الشعار النصي العربي", body)


def latin_page():
    body = f'''{head("الاسم", "الاسم اللاتيني والشعار ثنائي اللغة", "BelGomla بخط Alexandria بوزن 700، واللامان مقطوعتان بزاوية القلم مثل الحروف العربية. يأتي الاسم اللاتيني بعد العربي دائماً، بعرض 62٪ منه.")}
<div class="stage stage-paper">{logo("wordmark-en", "primary", h="22mm")}</div>
<div class="row3">
  <div class="stage stage-white small">{logo("wordmark-bilingual", "primary", h="22mm")}<span class="lbl">ثنائي اللغة: محاذاة لبداية السطر (اليمين)</span></div>
  <div class="stage stage-white small">{logo("horizontal-bilingual", "primary", h="20mm")}<span class="lbl">أفقي ثنائي اللغة</span></div>
  <div class="stage stage-white small">{logo("stacked-bilingual", "primary", h="34mm")}<span class="lbl">رأسي: في المنتصف</span></div>
</div>'''
    page("الاسم", "الاسم اللاتيني وثنائي اللغة", body)


def lockups_page():
    items = [("horizontal", "الأفقي", "الافتراضي: المواقع والمستندات واللافتات العريضة.", "13mm"),
             ("horizontal-bilingual", "الأفقي ثنائي اللغة", "حين يقرأ الشعار من لا يقرأ العربية: العقود والشركاء.", "15mm"),
             ("stacked", "الرأسي", "المساحات المربعة: المنشورات والجدران وبطاقات العرض.", "26mm"),
             ("mark", "الرمز", "حين يكون الاسم ظاهراً قريباً، والنمط واللافتات الصغيرة.", "22mm"),
             ("tile", "الأيقونة", "التطبيق والمتصفح وصورة حساب واتساب.", "22mm"),
             ("wordmark-ar", "الشعار النصي", "حين يكون الرمز ظاهراً في المكان نفسه.", "13mm")]
    cells = "".join(f'<figure class="lk"><div class="lk-art">{logo(n, "primary", h=h)}</div><figcaption><b>{esc(t)}</b>{esc(d)}</figcaption></figure>'
                    for n, t, d, h in items)
    body = f'''{head("الشعار", "تشكيلات الشعار", "ستة تشكيلات لكل مساحة. اختر أكبر تشكيل يتسع له المكان مع مساحته الآمنة.")}
<div class="grid3">{cells}</div>'''
    page("الشعار", "تشكيلات الشعار", body)


def colorways_page():
    ways = [("primary", PAPER, "الأساسي على الورق"), ("reversed", INK, "المعكوس على الحبر"),
            ("ink", "#FFFFFF", "لون واحد: الحبر"), ("paper", NUQTA, f"لون واحد: الورق على {HUE['def']}"),
            ("black", "#FFFFFF", "أسود: الفاكس والأختام والطباعة بلون واحد"), ("white", "#3A3A3A", "أبيض: على الصور الداكنة")]
    cells = "".join(f'<figure class="cw"><div class="cw-art" style="background:{bg}">{logo("horizontal", w, h="12mm")}</div><figcaption>{esc(t)}</figcaption></figure>'
                    for w, bg, t in ways)
    body = f'''{head("الشعار", "ألوان الشعار", "الألوان الكاملة أولاً. نسخة اللون الواحد حين لا تتاح الألوان أو يقل التباين. في نسخة اللون الواحد تبقى الضلف والنقطة فراغاً من خلفيتها أو بلون واحد.")}
<div class="grid3 cws">{cells}</div>'''
    page("الشعار", "ألوان الشعار", body)


def clearspace_page():
    sizes = [("horizontal", "الأفقي", "28 مم", "120 px", "28mm"), ("horizontal-bilingual", "الأفقي ثنائي اللغة", "36 مم", "150 px", "36mm"),
             ("stacked", "الرأسي", "18 مم", "80 px", "18mm"), ("mark", "الرمز", "7 مم", "24 px", "7mm"),
             ("wordmark-ar", "الشعار النصي", "20 مم", "90 px", "20mm")]
    rows = "".join(f'<tr><td class="minart">{logo(n, "primary", w=w)}</td><th>{esc(t)}</th><td>{p}</td><td><bdi>{s}</bdi></td></tr>'
                   for n, t, p, s, w in sizes)
    body = f'''{head("الشعار", "المساحة الآمنة والحد الأدنى", "حول الشعار مساحة فارغة لا يدخلها نص ولا صورة ولا حافة. X نصف ارتفاع الرمز.")}
<div class="cols">
  <div class="col">{clear_space()}<p class="note">الأيقونة أصغر من 24 بكسل تستخدم نسخة الـ favicon، ورمزها أكبر داخل المربع.</p></div>
  <div class="col"><table class="spec minsize"><thead><tr><th>بالحجم الأدنى</th><th>التشكيل</th><th>طباعة: العرض</th><th>شاشة: العرض</th></tr></thead><tbody>{rows}</tbody></table></div>
</div>'''
    page("الشعار", "المساحة الآمنة والحد الأدنى", body)


def misuse_page():
    body = f'''{head("الشعار", "الاستخدام الخاطئ", "الشعار ملف واحد يُستخدم كما هو. هذه أمثلة لما لا يُفعل به.")}
<div class="grid4">{misuse_tiles()}</div>'''
    page("الشعار", "الاستخدام الخاطئ", body)


def colors_page():
    core = [c for c in COLORS["colors"] if c["group"] == "core"]
    order = {"paper": 0, "ink": 1, "nuqta": 2}
    core.sort(key=lambda c: order[c["token"]])
    share = BRAND["proportions"]
    cards = []
    for c in core:
        fg = INK if c["token"] != "ink" else PAPER
        pr = c["print"] or {}
        cmyk = " ".join(str(v) for v in pr.get("cmyk", [])) or "—"
        cards.append(f'''<div class="swatch" style="flex:{ {"paper": 2.1, "ink": 1.6, "nuqta": 1.25}[c["token"]] };background:{c["hex"]};color:{fg}">
  <span class="pct">{share[c["token"]]}٪</span>
  <h3>{esc(c["name_ar"])} <span>{esc(c["name_en"])}</span></h3>
  <dl><dt>HEX</dt><dd>{c["hex"]}</dd><dt>RGB</dt><dd>{" ".join(map(str, c["rgb"]))}</dd>
  <dt>CMYK</dt><dd>{cmyk}</dd><dt>Pantone</dt><dd>{esc(pr.get("pantone", "—"))}</dd></dl>
  <p>{esc(c["role"])}</p></div>''')
    body = f'''{head("الألوان", "الألوان الأساسية", "ثلاثة ألوان بنسب ثابتة: الورق أرضية، والحبر للعلامة والنص، والنقطة لمسة واحدة.")}
<div class="swatches">{"".join(cards)}</div>
<p class="note">قيم CMYK وPantone بداية للطباعة وليست نهائية: تُراجع على كتالوج ألوان مطبوع، وتُجرَّب على الورق الفعلي قبل التنفيذ.</p>'''
    page("الألوان", "الألوان الأساسية", body)


def ratio_page():
    share = BRAND["proportions"]
    bar = (f'<div class="ratio"><span style="flex:{share["paper"]};background:{PAPER}">الورق {share["paper"]}٪</span>'
           f'<span style="flex:{share["ink"]};background:{INK};color:{PAPER}">الحبر {share["ink"]}٪</span>'
           f'<span style="flex:{share["nuqta"]};background:{NUQTA};color:{ON_ACCENT}">{share["nuqta"]}٪</span></div>')
    on_accent_word = "الحبر" if ON_ACCENT_NAME == "ink" else "الأبيض"
    if ACCENT_FILL == NUQTA:
        other_word, other_hex = ("الأبيض", WHITE) if ON_ACCENT_NAME == "ink" else ("الحبر", INK)
        button_rule = (f"النص على زر {HUE['m']} بلون {on_accent_word} دائماً: {other_word} على {HUE['def']} "
                       f"لا يُقرأ بما يكفي ({contrast(other_hex, NUQTA):.1f}:1).")
    else:
        button_rule = (f"الأزرار والشارات تُملأ بدرجة أعمق من {HUE['def']} (<bdi>{ACCENT_FILL}</bdi>) ونصها أبيض "
                       f"({contrast(WHITE, ACCENT_FILL):.1f}:1). {HUE['def']} نفسه للنقطة والأشكال والعناوين الكبيرة: "
                       f"النص الصغير عليه لا يُقرأ بما يكفي بأي لون.")
    ex1 = f'''<div class="ex ex-post" style="background:{PAPER}">
      <div class="ex-band" style="background:{INK}"><span style="color:{PAPER}">طلباتك كلها في مكان واحد</span></div>
      <div class="ex-body"><span class="ex-btn" style="background:{ACCENT_FILL};color:{ON_ACCENT}">اطلب متجرك</span>{logo("horizontal", "primary", h="6mm")}</div></div>'''
    ex2 = f'''<div class="ex ex-card" style="background:{INK}">
      <p style="color:{PAPER}" class="ex-h">طلبات جديدة اليوم</p><p class="ex-n" style="color:{PAPER}">12</p>
      <span class="ex-chip" style="background:{ACCENT_FILL};color:{ON_ACCENT}">يحتاج متابعة</span></div>'''
    ex3 = f'''<div class="ex ex-doc" style="background:#fff">{logo("horizontal", "primary", h="5mm")}<span class="l1"></span><span class="l2"></span><span class="l2"></span><span class="l3" style="background:{NUQTA}"></span></div>'''
    body = f'''{head("الألوان", "قاعدة 60 / 30 / 10", f"في كل مساحة: الورق يملأ معظمها، والحبر يحمل العلامة والنص، و{HUE['def']} يظهر مرة واحدة على أهم شيء.")}
{bar}
<div class="row3 exs">{ex1}{ex2}{ex3}</div>
<ul class="rules">
  <li>{HUE['def']} للنقطة، وللإجراء الأهم في المساحة، ولإشارة واحدة. ليس للنصوص الطويلة ولا للخلفيات الكبيرة.</li>
  <li>{button_rule}</li>
  <li>{HUE['def']} ليس لون الخطأ أو التحذير. حالات النظام تُقال بالكلمة والأيقونة، وألوانها في نظام لوحة التحكم.</li>
</ul>'''
    page("الألوان", "قاعدة 60 / 30 / 10", body)


def scales_page():
    groups = [("ink", "الحبر"), ("paper", "الورق"), ("nuqta", "النقطة")]
    rows = []
    for g, label in groups:
        cs = [c for c in COLORS["colors"] if c["group"] == g]
        chips = "".join(f'<div class="chip" style="background:{c["hex"]};color:{INK if contrast(c["hex"], INK) > contrast(c["hex"], PAPER) else PAPER}">'
                        f'<b>{esc(c["name_en"])}</b><span>{c["hex"]}</span></div>' for c in cs)
        rows.append(f'<div class="scale"><h3>{esc(label)}</h3><div class="chips">{chips}</div></div>')
    pairs = "".join(f'<tr><td><span class="pair" style="background:{HEX[p["bg"]]};color:{HEX[p["fg"]]}">نص</span></td><td>{esc(p["use"])}</td>'
                    f'<td class="num">{p["ratio"]:.2f}:1</td><td>{"ينجح" if p["ratio"] >= 4.5 else ("للأشكال والنص الكبير فقط" if p["ratio"] >= 3 else "لا يُستخدم للنص")}</td></tr>'
                    for p in COLORS["pairs"])
    body = f'''{head("الألوان", "الدرجات والتباين", "درجات مشتقة من الألوان الثلاثة تُحسب تلقائياً. درجات النص منها محسوبة لتنجح في WCAG AA على الورق.")}
<div class="cols">
  <div class="col">{"".join(rows)}</div>
  <div class="col"><table class="spec contrast"><thead><tr><th></th><th>الاستخدام</th><th>التباين</th><th>الحكم</th></tr></thead><tbody>{pairs}</tbody></table></div>
</div>'''
    page("الألوان", "الدرجات والتباين", body)


def type_page():
    body = f'''{head("الخطوط", "خطان لكل شيء", "Alexandria للعناوين والأرقام الكبيرة والشعار، وIBM Plex Sans Arabic للنصوص والواجهات. الاثنان مجانيان برخصة SIL OFL ويدعمان العربية واللاتينية.")}
<div class="cols">
  <div class="col specimen">
    <p class="cap">خط العناوين · Display</p>
    <p class="spec-name" style="font-family:var(--display)">Alexandria</p>
    <p class="spec-glyphs" style="font-family:var(--display);font-weight:800">أبجد هوز حطي 123</p>
    <p class="spec-line" style="font-family:var(--display);font-weight:300">خفيف 300 · <span style="font-weight:500">متوسط 500</span> · <span style="font-weight:700">عريض 700</span> · <span style="font-weight:800">أعرض 800</span></p>
    <p>صممه المصري محمد جابر. هندسي واضح، أحرفه عريضة ومفتوحة، فيبقى مقروءاً على اللافتات وفي العناوين الكبيرة. وهو أساس الشعار النصي.</p>
  </div>
  <div class="col specimen">
    <p class="cap">خط النصوص · Text</p>
    <p class="spec-name" style="font-family:var(--text);font-weight:600">IBM Plex Sans Arabic</p>
    <p class="spec-glyphs" style="font-family:var(--text);font-weight:500">أبجد هوز 1,250.50</p>
    <p class="spec-line" style="font-family:var(--text)">عادي 400 · <span style="font-weight:500">متوسط 500</span> · <span style="font-weight:600">نصف عريض 600</span> · <span style="font-weight:700">عريض 700</span></p>
    <p>مصمم للشاشات والنصوص الطويلة، وأرقامه بعرض ثابت في الجداول. هو خط المنتج اليوم (D40)، فتتطابق المطبوعات والشاشات.</p>
  </div>
</div>
<p class="note">الملفات في <bdi>typography/fonts</bdi> مع رخصتها، وعلى Google Fonts. لا يُستبدل الخطان بخطوط النظام إلا في البريد الإلكتروني (Tahoma ثم Arial).</p>'''
    page("الخطوط", "الخطوط", body)


def hierarchy_page():
    rows = [("عرض · Display", "var(--display)", 800, "48 / 56 px", "36 pt", "اطلب بالجملة", "30pt"),
            ("عنوان 1 · H1", "var(--display)", 700, "36 / 44 px", "26 pt", "طلبات اليوم", "22pt"),
            ("عنوان 2 · H2", "var(--display)", 700, "28 / 36 px", "20 pt", "المخزون والأصناف", "17pt"),
            ("عنوان 3 · H3", "var(--display)", 600, "22 / 30 px", "15 pt", "التحصيل والمديونيات", "14pt"),
            ("عنوان فرعي", "var(--text)", 600, "18 / 30 px", "12 pt", "ثلاث خطوات لتجهيز متجرك", "12pt"),
            ("نص", "var(--text)", 400, "16 / 28 px", "10 pt", "يطلب عملاؤك من الموبايل ويرون منتجاتك وحدها.", "10pt"),
            ("نص صغير وتعليق", "var(--text)", 400, "13 / 20 px", "8 pt", "آخر تحديث: 27 نوفمبر 2026", "8pt"),
            ("واجهة: زر وعنوان حقل", "var(--text)", 600, "14 / 20 px", "9 pt", "حفظ الطلب", "9pt"),
            ("أرقام الجداول", "var(--text)", 500, "14 px tabular", "9 pt", "1,250.50 ج.م", "9pt")]
    trs = "".join(f'<tr><th>{esc(a)}</th><td class="sample" style="font-family:{f};font-weight:{w};font-size:{sz}">{esc(s)}</td>'
                  f'<td class="num">{esc(px)}</td><td class="num">{esc(pt)}</td><td class="num">{w}</td></tr>'
                  for a, f, w, px, pt, s, sz in rows)
    body = f'''{head("الخطوط", "التسلسل الطباعي")}
<table class="spec typescale"><thead><tr><th>المستوى</th><th>مثال</th><th>شاشة</th><th>طباعة</th><th>الوزن</th></tr></thead><tbody>{trs}</tbody></table>
<p class="note">ارتفاع السطر للعربية 1.7 من حجم الخط على الأقل في النصوص، و1.25 في العناوين. الأرقام غربية (1، 2، 3) كما في المنتج (D39).</p>'''
    page("الخطوط", "التسلسل الطباعي", body)


def pairing_page():
    body = f'''{head("الخطوط", "العربية واللاتينية معاً", "العربية تقود والإنجليزية تتبع. حين يجتمع الخطان في سطر أو صفحة، هذه القواعد تحفظ التوازن.")}
<div class="cols">
  <div class="col">
    <div class="pair-demo">
      <p class="pd-ar">متجر الجملة الخاص بك</p>
      <p class="pd-en">Your own wholesale store</p>
      <p class="pd-body">يطلب عملاؤك من <bdi>alnoor.belgomla.app</bdi> ويصلك الطلب على لوحة التحكم وعلى واتساب.</p>
    </div>
  </div>
  <div class="col">
    <ul class="rules">
      <li>العربي في بداية السطر (اليمين)، واللاتيني بعده أو تحته بحجم 85–90٪ منه.</li>
      <li>نفس العائلة للغتين في السطر الواحد: Alexandria مع Alexandria، وPlex مع Plex.</li>
      <li>لا تباعد سالب بين الحروف العربية: يكسر اتصالها. ولا مدّ (ـــ) لملء السطر.</li>
      <li>العناوين الإلكترونية والأرقام وأرقام الطلبات داخل سطر عربي تُعزل اتجاهياً (<bdi>bdi</bdi>) حتى لا تنقلب.</li>
      <li>الأحرف اللاتينية الكبيرة المتباعدة للتسميات الصغيرة فقط، لا للعناوين.</li>
    </ul>
  </div>
</div>'''
    page("الخطوط", "المزاوجة العربية واللاتينية", body)


def visual_hierarchy_page():
    flyer = f'''<div class="flyer">
  <div class="fl-top" style="background:{INK}">
    <span class="fl-k" data-n="1">اطلب بالجملة</span>
    <span class="fl-s" data-n="2">من متجر تاجرك أونلاين</span>
  </div>
  <div class="fl-body">
    <p class="fl-p" data-n="3">أصناف التاجر وأسعاره وشرائح الكميات في مكان واحد. تطلب من الموبايل، والتاجر يوصّل.</p>
    <span class="fl-btn" data-n="4" style="background:{ACCENT_FILL};color:{ON_ACCENT}">افتح المتجر</span>
    <div class="fl-foot" data-n="5">{logo("horizontal", "primary", h="5.5mm")}</div>
  </div>
</div>'''
    levels = [("1", "الرسالة", "سطر واحد كبير بخط Alexandria. أول ما تقع عليه العين."),
              ("2", "التوضيح", f"أصغر بدرجتين، وقد يحمل لون النقطة على الحبر."),
              ("3", "التفاصيل", "نص Plex بحجم القراءة، في جملتين على الأكثر."),
              ("4", "الإجراء", f"زر {HUE['m']} واحد بنص بلون {'الحبر' if ON_ACCENT_NAME == 'ink' else 'الأبيض'}. هو لمسة الـ 10٪."),
              ("5", "التوقيع", "الشعار في الأسفل بحجمه الأدنى أو أكبر، مع مساحته الآمنة.")]
    lv = "".join(f'<div class="lv"><span class="lvn">{n}</span><div><h3>{esc(a)}</h3><p>{esc(b)}</p></div></div>' for n, a, b in levels)
    body = f'''{head("التطبيق", "التسلسل البصري", "ترتيب القراءة ثابت في كل مادة: رسالة، ثم توضيح، ثم تفاصيل، ثم إجراء واحد، ثم التوقيع.")}
<div class="cols"><div class="col flyer-col">{flyer}</div><div class="col">{lv}</div></div>'''
    page("التطبيق", "التسلسل البصري", body)


def pattern_page():
    cells = [("patterns/belgomla-pattern-stack-paper.svg", "الرصّة على الورق"),
             ("patterns/belgomla-pattern-stack-ink.svg", "الرصّة على الحبر"),
             ("patterns/belgomla-pattern-stack-ink-nuqta.svg", f"الرصّة بنقاط {HUE['f']}"),
             ("patterns/belgomla-pattern-stack-nuqta.svg", f"الرصّة على {HUE['def']}: للتغليف فقط"),
             ("patterns/belgomla-pattern-grid-paper.svg", "شبكة النقاط على الورق"),
             ("patterns/belgomla-pattern-grid-ink.svg", "شبكة النقاط على الحبر")]
    tiles = "".join(f'<figure class="pt"><div class="pt-art">{pattern_svg(p)}</div><figcaption>{esc(t)}</figcaption></figure>' for p, t in cells)
    body = f'''{head("النمط", "نمط «الرصّة»", "الرمز ونقطة منفردة يتبادلان في رقعة، كما تتجاور الكراتين والوحدات على رف المخزن. وشبكة النقاط نسيج أهدأ للخلفيات الكبيرة.")}
<div class="grid3 pts">{tiles}</div>
<ul class="rules inline">
  <li>النمط خلفية، لا يمر تحت الشعار ولا تحت النص.</li>
  <li>على الورق والحبر بدرجة قريبة من الأرضية؛ ولون النقطة فيه نقاط صغيرة فقط.</li>
  <li>الرمز في النمط لا يقل عن 8 مم في الطباعة و24 بكسل على الشاشة.</li>
</ul>'''
    page("النمط", "النمط", body)


def stationery_pages():
    S = "stationery/"
    body = f'''{head("القرطاسية", "بطاقة العمل والخطاب", "الوجه الأول للعلامة، والثاني للشخص: العربي يميناً والإنجليزي يساراً، والتواصل في سطر واحد.")}
<div class="cols st1">
  <div class="col">
    <figure class="mock card">{img(S + "business-card/belgomla-business-card-front.png", "بطاقة العمل: وجه العلامة")}</figure>
    <figure class="mock card">{img(S + "business-card/belgomla-business-card-back.png", "بطاقة العمل: وجه الشخص")}</figure>
    <p class="note">90 × 50 مم، ورق غير مصقول 350 جم بلون {HUE['paper']}، وجه العلامة طباعة كاملة بالحبر مع 3 مم زيادة قص.</p>
  </div>
  <div class="col"><figure class="mock a4">{img(S + "letterhead/belgomla-letterhead-a4.png", "الخطاب الرسمي A4")}</figure>
  <p class="note">A4 على ورق {HUE['paper']} 100 جم، أو أبيض. يصلح للطابعة المكتبية: لا شيء يصل للحافة.</p></div>
</div>'''
    page("القرطاسية", "القرطاسية", body)
    body = f'''{head("القرطاسية", "الظرف وبطاقة التحية وبطاقة متجر التاجر")}
<div class="cols st2">
  <div class="col">
    <figure class="mock dl">{img(S + "envelope/belgomla-envelope-dl-front.png", "الظرف DL من الأمام")}</figure>
    <figure class="mock dl">{img(S + "envelope/belgomla-envelope-dl-back.png", "الظرف DL من الخلف بالنمط")}</figure>
    <figure class="mock dl">{img(S + "compliment-slip/belgomla-compliment-slip-dl.png", "بطاقة التحية")}</figure>
  </div>
  <div class="col">
    <figure class="mock a6">{img(S + "store-card/belgomla-store-card-a6.png", "بطاقة متجر التاجر A6")}</figure>
    <p class="note"><b>بطاقة متجر التاجر</b> (A6): يضعها التاجر على مكتبه أو يسلّمها لعملائه. اسم متجره أولاً، ورمز QR يفتح متجره هو، وبالجملة توقّع في الأسفل.</p>
    <p class="note"><b>توقيع البريد</b>: <bdi>stationery/email-signature</bdi>، جداول وألوان مضمّنة فقط لأن برامج البريد لا تقرأ الخطوط.</p>
  </div>
</div>'''
    page("القرطاسية", "", body, toc=False)


def signage_page():
    S = "signage/"
    sheets = [("belgomla-signage-1-facade.png", "الواجهة الخارجية: لافتة الشعار والصندوق المضيء"),
              ("belgomla-signage-2-interior.png", "الداخل: جدار الاستقبال ولوحات الأبواب"),
              ("belgomla-signage-3-merchant-window.png", "ملصق واجهة التاجر الشريك")]
    figs = "".join(f'<figure class="mock sheet">{img(S + f, t)}<figcaption>{esc(t)}</figcaption></figure>' for f, t in sheets)
    body = f'''{head("اللافتات", "اللافتات", "الشعار الأساسي على الحبر في الخارج، والرأسي على جدار الاستقبال، وملصق مشترك يدل زبائن التاجر على متجره. اللوحات الكاملة بالمقاسات والمواد في signage.")}
<div class="row3 sg3">{figs}</div>
<ul class="rules inline">
  <li>لافتة الشعار تحمل الشعار وحده.</li><li>كل 25 مم من ارتفاع الحرف تكفي 3 أمتار من مسافة القراءة.</li><li>الإضاءة من الأمام 4000K حتى يبقى الورق ورقاً و{HUE['def']} {HUE['adv']}.</li>
</ul>'''
    page("اللافتات", "اللافتات", body)


def digital_page():
    icon_svg = open(os.path.join(ROOT, "logos", "app-icon", "belgomla-icon-ink.svg"), encoding="utf-8").read()
    icon = lambda size: icon_svg.replace("<svg ", f'<svg style="width:{size};height:{size};display:block" ', 1)
    sq = open(os.path.join(ROOT, "logos", "app-icon", "belgomla-icon-ink-square.svg"), encoding="utf-8").read()
    avatar = sq.replace("<svg ", '<svg style="width:100%;height:100%;display:block" ', 1)
    body = f'''{head("الشاشات", "الأيقونة على الشاشات", f"الأيقونة مربع بلون الحبر، زواياه 22.5٪ من ضلعه، والرمز بلون الورق ونقطته {HUE['f']}.")}
<div class="row3 dg">
  <figure class="dev"><div class="dev-art icons">{icon("34mm")}{icon("18mm")}{icon("9mm")}</div>
    <figcaption>أيقونة التطبيق: 1024 و512 و192 و180 بكسل، ونسخة maskable برمز أصغر لأندرويد.</figcaption></figure>
  <figure class="dev"><div class="dev-art"><div class="browser"><div class="tabbar"><span class="tab">{icon("4.6mm")}<span>لوحة التحكم · مكتبة النور</span></span></div><div class="urlbar"><bdi>alnoor.belgomla.app/dashboard</bdi></div></div></div>
    <figcaption>أيقونة المتصفح: <bdi>favicon.svg</bdi> ونسخ 16 و32 و48 بكسل، برمز أكبر داخل المربع.</figcaption></figure>
  <figure class="dev"><div class="dev-art"><div class="wa"><div class="wa-head"><div class="wa-av">{avatar}</div><b>بالجملة</b></div><div class="bubble">رمز التحقق الخاص بك: 482913</div></div></div>
    <figcaption>صورة حساب واتساب لرقم المنصة: تُقص دائرة، فالرمز في المنتصف بمساحة كافية.</figcaption></figure>
</div>'''
    page("الشاشات", "الأيقونة على الشاشات", body)


def consistency_page():
    do = ["استخدم ملفات الشعار كما هي من logos/svg أو logos/png.",
          f"ابدأ كل مساحة بالورق، وضع الحبر للنص والعلامة، و{HUE['def']} مرة واحدة.",
          "اكتب بخطين فقط: Alexandria للعناوين وPlex للنص.",
          "اترك للشعار مساحته الآمنة، ولا تصغّره عن حده الأدنى.",
          "اجعل متجر التاجر بهويته، وبالجملة توقيعاً صغيراً فيه."]
    dont = ["لا ترسم الشعار من جديد ولا تكتبه بالخط.",
            "لا تضف ألواناً جديدة أو تدرجات أو ظلالاً.",
            (f"لا تضع نصاً {'بالأبيض' if ON_ACCENT_NAME == 'ink' else 'بالحبر'} على {HUE['def']}." if ACCENT_FILL == NUQTA
             else f"لا تكتب نصاً صغيراً على {HUE['def']} نفسه: الأزرار بدرجتها الأعمق."),
            "لا تملأ المساحة بالنمط خلف النصوص.",
            f"لا تجعل {HUE['def']} لون خطأ أو تحذير."]
    files = [("الشعار في موقع أو مستند", "logos/svg/belgomla-horizontal-primary.svg"),
             ("الشعار على خلفية داكنة", "logos/svg/belgomla-horizontal-reversed.svg"),
             ("الشعار في برنامج لا يقرأ SVG", "logos/png/"),
             ("أيقونة التطبيق والمتصفح", "logos/app-icon/"),
             ("الألوان في الكود", "colors/belgomla-colors.css"),
             ("الألوان في Illustrator / Figma", "colors/belgomla-colors.ase · .json"),
             ("الخطوط", "typography/fonts/"),
             ("ملفات الطباعة", "stationery/ · signage/ (PDF)")]
    ftr = "".join(f'<tr><th>{esc(a)}</th><td><bdi>{esc(b)}</bdi></td></tr>' for a, b in files)
    body = f'''{head("الثبات", "حتى تبقى العلامة واحدة")}
<div class="cols three">
  <div class="col"><h3 class="do">افعل</h3><ul class="rules">{"".join(f"<li>{esc(x)}</li>" for x in do)}</ul></div>
  <div class="col"><h3 class="dont">لا تفعل</h3><ul class="rules">{"".join(f"<li>{esc(x)}</li>" for x in dont)}</ul></div>
  <div class="col"><h3>أي ملف لأي استخدام</h3><table class="spec files"><tbody>{ftr}</tbody></table>
  <p class="note"><b>تغيير الألوان لاحقاً:</b> عدّل الألوان الثلاثة في <bdi>source/brand.json</bdi> ثم شغّل <bdi>python build_all.py</bdi> داخل <bdi>source</bdi>. تتولد كل الملفات وهذا الدليل من جديد، ويحذّرك الأمر إن قلّ تباين أي نص.</p></div>
</div>'''
    page("الثبات", "الثبات وملفات العلامة", body)


# ------------------------------------------------------------------ document
CSS = """
@font-face{font-family:'BG Alexandria';src:url('../typography/fonts/alexandria/Alexandria%%5Bwght%%5D.ttf') format('truetype');font-weight:100 900}
@font-face{font-family:'BG Plex';src:url('../typography/fonts/ibm-plex-sans-arabic/IBMPlexSansArabic-Regular.ttf') format('truetype');font-weight:400}
@font-face{font-family:'BG Plex';src:url('../typography/fonts/ibm-plex-sans-arabic/IBMPlexSansArabic-Medium.ttf') format('truetype');font-weight:500}
@font-face{font-family:'BG Plex';src:url('../typography/fonts/ibm-plex-sans-arabic/IBMPlexSansArabic-SemiBold.ttf') format('truetype');font-weight:600}
@font-face{font-family:'BG Plex';src:url('../typography/fonts/ibm-plex-sans-arabic/IBMPlexSansArabic-Bold.ttf') format('truetype');font-weight:700}
:root{
  /* layout: A4 landscape pages, 16 mm margins, a two-column grid that leads from the right */
  --paper:%(paper)s;--ink:%(ink)s;--nuqta:%(nuqta)s;--muted:%(muted)s;--line:%(line)s;--soft:%(soft)s;--white:#fff;
  --on-accent:%(on_accent)s;--accent-text:%(accent_text)s;--accent-fill:%(accent_fill)s;
  --display:'BG Alexandria','Alexandria','IBM Plex Sans Arabic',sans-serif;
  --text:'BG Plex','IBM Plex Sans Arabic','Segoe UI',Tahoma,sans-serif;
  color-scheme:light;
}
@page{size:297mm 210mm;margin:0}
*{box-sizing:border-box}
html{background:%(gutter)s}
body{margin:0;background:%(gutter)s;color:var(--ink);font-family:var(--text);font-size:10pt;line-height:1.75;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:24px}
.book{display:flex;flex-direction:column;align-items:center;gap:24px}
.page{width:297mm;height:210mm;position:relative;overflow:hidden;background:var(--paper);zoom:var(--z,1);
  box-shadow:0 10px 30px rgb(20 33 61 / .14);flex:none;break-after:page}
.page.dark{background:var(--ink);color:var(--paper)}
.pad{position:absolute;inset:15mm 16mm 15mm 16mm;display:flex;flex-direction:column;gap:5mm}
.folio{position:absolute;bottom:7mm;left:16mm;right:16mm;display:flex;justify-content:space-between;font-size:7pt;color:var(--muted)}
.folio .sec{font-weight:600}
.dark .folio{color:%(ink400)s}
h1{font-family:var(--display);font-weight:700;font-size:25pt;line-height:1.25;margin:0;text-wrap:balance}
h3{font-family:var(--display);font-weight:600;font-size:12pt;line-height:1.35;margin:0 0 1.2mm}
p{margin:0}
.eyebrow{font-weight:600;font-size:8pt;color:var(--accent-text);margin-bottom:-3mm;display:flex;align-items:center;gap:2mm}
.eyebrow::before{content:"";width:2.4mm;height:2.4mm;background:var(--nuqta);transform:rotate(45deg)}
.lead{font-size:11pt;color:var(--muted);max-width:175mm;line-height:1.7}
.big{font-family:var(--display);font-size:14pt;line-height:1.65;font-weight:500;margin-bottom:4mm}
.note{font-size:8pt;color:var(--muted);line-height:1.7}
.cap{font-size:8pt;font-weight:600;color:var(--muted);margin:2mm 0 1mm}
bdi{unicode-bidi:isolate}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:12mm;flex:1;min-height:0}
.cols.three{grid-template-columns:1fr 1fr 1.25fr;gap:9mm}
.col{min-width:0;display:flex;flex-direction:column;gap:3.5mm}
.row2{display:grid;grid-template-columns:1fr 1fr;gap:6mm}
.row3{display:grid;grid-template-columns:repeat(3,1fr);gap:6mm}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:5mm;flex:1}
.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:5mm;flex:1}
.stage{display:flex;align-items:center;justify-content:center;border-radius:3mm;padding:10mm;flex-direction:column;gap:3mm}
.stage-paper{background:var(--white);flex:1}
.stage-ink{background:var(--ink)}.stage-white{background:var(--white)}
.stage.small{padding:8mm 6mm;min-height:42mm}
.lbl{font-size:7.5pt;color:var(--muted)}
/* cover */
.cover-pattern{position:absolute;left:0;right:0;bottom:0;height:30mm}
.cover{position:absolute;inset:0;display:grid;grid-template-columns:1.1fr 1fr;align-items:center}
.cover-mark{padding:14mm;display:flex;align-items:center;justify-content:center}
.cover-mark svg{width:96mm!important}
.cover-text{padding:0 18mm;display:flex;flex-direction:column;gap:5mm;justify-content:center}
.cover-title{font-family:var(--display);font-weight:700;font-size:22pt;color:var(--paper);margin-top:8mm}
.cover-sub{font-size:9pt;color:%(ink400)s}
/* toc */
.toc{columns:2;column-gap:16mm;list-style:none;margin:2mm 0 0;padding:0;font-size:11pt}
.toc li{display:flex;align-items:baseline;gap:2mm;padding:1.6mm 0;break-inside:avoid}
.toc-t{font-weight:500}.toc-dots{flex:1;border-bottom:.3mm dotted var(--line)}.toc-n{font-family:var(--display);font-weight:600;font-variant-numeric:tabular-nums}
/* about */
.facts{display:grid;grid-template-columns:22mm 1fr;gap:1.5mm 4mm;margin:2mm 0 0;font-size:9pt}
.facts dt{font-weight:600}.facts dd{margin:0;color:var(--muted)}
.traits{display:grid;grid-template-columns:1fr 1fr;gap:5mm;align-content:start}
.trait{background:var(--white);border-radius:3mm;padding:6mm}
.trait .tn{display:block;width:3mm;height:3mm;background:var(--nuqta);transform:rotate(45deg);margin:1mm 0 4mm}
.trait p{font-size:9pt;color:var(--muted)}
/* idea */
.idea-cols{grid-template-columns:.9fr 1.1fr;align-items:center}
.idea-art{padding:6mm 10mm}
.idea{border-top:.3mm solid var(--line);padding-top:3mm}
.idea p{font-size:9.2pt;color:var(--muted)}
/* construction */
.construct{background:var(--white);border-radius:3mm;padding:4mm}
.construction .grid line{stroke:%(soft)s;stroke-width:8}
.construction .window{fill:none;stroke:var(--nuqta);stroke-width:9;stroke-dasharray:36 28}
.construction text{font-family:var(--text);font-size:70px;font-weight:600;fill:var(--muted)}
.construction .dim{stroke:var(--muted);stroke-width:6}
.construction .dim2{stroke:var(--nuqta);stroke-width:14}
table.spec{border-collapse:collapse;width:100%%;font-size:9pt}
table.spec th,table.spec td{text-align:start;padding:2.1mm 2mm;border-bottom:.25mm solid var(--line);vertical-align:middle}
table.spec thead th{font-size:7.5pt;color:var(--muted);font-weight:600}
table.spec tbody th{font-weight:600;width:42%%}
.num{font-variant-numeric:tabular-nums;white-space:nowrap}
/* lockups / colourways */
.lk,.cw,.pt,.bad{margin:0;display:flex;flex-direction:column;gap:2.5mm;min-width:0}
.lk-art{background:var(--white);border-radius:3mm;flex:1;display:flex;align-items:center;justify-content:center;min-height:38mm}
.lk figcaption{font-size:8pt;color:var(--muted);line-height:1.55}.lk figcaption b{display:block;color:var(--ink);font-size:9.5pt}
.cw-art{border-radius:3mm;flex:1;display:flex;align-items:center;justify-content:center;min-height:44mm}
.cw figcaption,.pt figcaption{font-size:8.5pt;font-weight:500}
/* clear space */
.clear .zone{fill:none;stroke:var(--nuqta);stroke-width:14;stroke-dasharray:40 30}
.clear .edge{fill:none;stroke:%(soft)s;stroke-width:8}
.clear .x{fill:%(nuqta100)s}
.clear .xl{font-family:var(--display);font-weight:700;font-size:240px;fill:var(--accent-text)}
.minsize td.minart{width:40mm}.minsize td.minart svg{margin-inline-start:auto}
/* misuse */
.bad-art{background:var(--white);border-radius:3mm;flex:1;display:flex;align-items:center;justify-content:center;min-height:36mm;overflow:hidden}
.bad figcaption{font-size:8.5pt;font-weight:600;display:flex;align-items:center;gap:2mm}
.no{width:3.6mm;height:3.6mm;border-radius:50%%;border:.5mm solid var(--accent-text);position:relative;flex:none}
.no::after{content:"";position:absolute;inset:50%% -.4mm auto;height:.5mm;background:var(--accent-text);transform:rotate(-45deg)}
/* colours */
.swatches{display:flex;gap:4mm;flex:1;min-height:0}
.swatch{border-radius:3mm;padding:7mm;display:flex;flex-direction:column;gap:3mm;position:relative;min-width:0;border:.25mm solid %(soft)s}
.swatch h3{font-size:16pt}.swatch h3 span{font-family:var(--text);font-size:9pt;font-weight:500;opacity:.75}
.swatch dl{display:grid;grid-template-columns:auto 1fr;gap:.6mm 3mm;font-size:8pt;margin:auto 0 0}
.swatch dt{font-weight:600;opacity:.75}.swatch dd{margin:0;font-variant-numeric:tabular-nums}
.swatch p{font-size:8pt;opacity:.85;line-height:1.6}
.pct{font-family:var(--display);font-weight:800;font-size:26pt;line-height:1}
.ratio{display:flex;height:14mm;border-radius:3mm;overflow:hidden;border:.25mm solid %(soft)s}
.ratio span{display:flex;align-items:center;justify-content:center;font-weight:600;font-size:9pt}
.exs{flex:1;min-height:0}
.ex{border-radius:3mm;overflow:hidden;display:flex;flex-direction:column;border:.25mm solid %(soft)s;min-height:0}
.ex-band{padding:6mm;font-family:var(--display);font-weight:700;font-size:13pt}
.ex-body{padding:5mm 6mm;display:flex;align-items:center;justify-content:space-between;gap:3mm;flex:1}
.ex-btn,.ex-chip{font-weight:600;font-size:8.5pt;padding:1.6mm 4mm;border-radius:2mm}
.ex-card{padding:6mm;gap:2mm}.ex-h{font-size:9pt}.ex-n{font-family:var(--display);font-weight:800;font-size:30pt;line-height:1}
.ex-chip{align-self:flex-start}
.ex-doc{padding:6mm;gap:2.5mm}.ex-doc span{display:block;height:2mm;border-radius:1mm;background:%(soft)s}
.ex-doc .l1{width:60%%;margin-top:3mm;background:var(--ink)}.ex-doc .l2{width:90%%}.ex-doc .l3{width:22%%;height:3mm}
.rules{margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:2mm;font-size:9pt}
.rules li{padding-inline-start:5mm;position:relative;line-height:1.65}
.rules li::before{content:"";position:absolute;inset-inline-start:0;top:2.2mm;width:2mm;height:2mm;background:var(--nuqta);transform:rotate(45deg)}
.rules.inline{flex-direction:row;gap:8mm}
.rules.inline li{flex:1}
/* scales */
.scale h3{font-size:10pt}
.chips{display:flex;gap:1.5mm}
.chip{flex:1;border-radius:2mm;padding:2.5mm 2mm;min-height:17mm;display:flex;flex-direction:column;justify-content:flex-end;font-size:6.5pt;border:.25mm solid %(soft)s;min-width:0}
.chip b{font-size:7pt}
.contrast td,.contrast th{padding:1.5mm 2mm!important;font-size:8pt}
.pair{display:inline-block;padding:.6mm 3mm;border-radius:1.5mm;font-weight:600;border:.25mm solid %(soft)s}
/* type */
.specimen{background:var(--white);border-radius:3mm;padding:7mm}
.spec-name{font-size:24pt;font-weight:700;line-height:1.3}
.spec-glyphs{font-size:30pt;line-height:1.5}
.spec-line{font-size:11pt;color:var(--muted)}
.specimen p:last-child{font-size:9pt;color:var(--muted);margin-top:auto}
.typescale td.sample{line-height:1.3}
.typescale tbody th{width:30%%}
.pair-demo{background:var(--white);border-radius:3mm;padding:9mm;display:flex;flex-direction:column;gap:2mm}
.pd-ar{font-family:var(--display);font-weight:700;font-size:22pt;line-height:1.3}
.pd-en{font-family:var(--display);font-weight:500;font-size:16pt;color:var(--muted);direction:ltr;text-align:right}
.pd-body{font-size:10.5pt;margin-top:4mm;line-height:1.75}
/* visual hierarchy */
.flyer-col{align-items:center;justify-content:center}
.flyer{width:92mm;background:var(--white);border-radius:3mm;overflow:hidden;box-shadow:0 6px 18px rgb(20 33 61 / .1)}
.fl-top{padding:9mm 7mm;display:flex;flex-direction:column;gap:2mm}
.fl-k{font-family:var(--display);font-weight:800;font-size:22pt;color:var(--paper);line-height:1.25}
.fl-s{font-family:var(--display);font-weight:700;font-size:14pt;color:var(--nuqta)}
.fl-body{padding:6mm 7mm;display:flex;flex-direction:column;gap:5mm}
.fl-p{font-size:9.5pt;line-height:1.7}
.fl-btn{align-self:flex-start;font-weight:700;font-size:9.5pt;padding:2mm 6mm;border-radius:2mm}
.fl-foot{border-top:.25mm solid var(--line);padding-top:4mm;display:flex;justify-content:flex-start}
[data-n]{position:relative}
[data-n]::after{content:attr(data-n);position:absolute;inset-inline-end:-6mm;top:0;width:4.4mm;height:4.4mm;border-radius:50%%;background:var(--ink);color:var(--paper);font:700 6.5pt/4.4mm var(--text);text-align:center}
.fl-top [data-n]::after{background:var(--accent-fill);color:var(--on-accent);inset-inline-end:-5mm}
.lv{display:flex;gap:4mm;align-items:flex-start;border-top:.25mm solid var(--line);padding-top:3mm}
.lvn{width:6mm;height:6mm;border-radius:50%%;background:var(--ink);color:var(--paper);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:8pt;flex:none}
.lv p{font-size:9pt;color:var(--muted)}
/* pattern */
.pt-art{border-radius:3mm;overflow:hidden;flex:1;min-height:40mm;border:.25mm solid %(soft)s}
/* stationery & signage */
.mock{margin:0;display:flex;justify-content:center;min-height:0}
.mock img{display:block;max-width:100%%;max-height:100%%;box-shadow:0 4px 14px rgb(20 33 61 / .16);border-radius:.6mm}
.st1 .card img{height:44mm}.st1 .a4 img{height:120mm}
.st2 .dl img{height:36mm}.st2 .a6 img{height:96mm}
/* digital */
.dg{flex:1;align-items:stretch}
.dev{margin:0;display:flex;flex-direction:column;gap:3mm;min-width:0}
.dev figcaption{font-size:8pt;color:var(--muted)}
.dev-art{background:var(--white);border-radius:3mm;flex:1;display:flex;align-items:center;justify-content:center;padding:6mm}
.dev-art.icons{gap:6mm;align-items:flex-end;padding-bottom:22mm}
.browser{width:100%%;border-radius:2.5mm;overflow:hidden;border:.25mm solid %(soft)s}
.tabbar{background:%(soft)s;padding:2.5mm 3mm 0;display:flex}
.tab{background:var(--white);border-radius:2mm 2mm 0 0;padding:2mm 3mm;display:flex;align-items:center;gap:2mm;font-size:8pt}
.urlbar{background:var(--white);padding:2.5mm 4mm;font-size:7.5pt;color:var(--muted);direction:ltr;text-align:left;border-top:.25mm solid %(soft)s}
.wa{width:100%%;display:flex;flex-direction:column;gap:4mm}
.wa-head{display:flex;align-items:center;gap:3mm;font-size:10pt;padding-bottom:3mm;border-bottom:.25mm solid %(soft)s}
.wa-av{width:14mm;height:14mm;border-radius:50%%;overflow:hidden;flex:none}
.bubble{align-self:flex-start;background:var(--paper);border-radius:3mm;padding:3mm 4mm;font-size:9pt}
.sg3 .mock{flex-direction:column;gap:2.5mm}
.sg3 img{width:100%%}
.sg3 figcaption{font-size:8.5pt;font-weight:500}
.do{color:var(--ink)}.dont{color:var(--accent-text)}
.files th{width:45%%;font-size:8pt}.files td{font-size:7.5pt;direction:ltr;text-align:left}
.missing{border:1px dashed var(--muted);padding:4mm;font-size:8pt;color:var(--muted)}
@media print{html,body{background:none;padding:0}.book{gap:0}.page{box-shadow:none;zoom:1!important}}
@media (prefers-reduced-motion:no-preference){.page{transition:none}}
"""


def build():
    cover()
    about()
    idea()
    primary()
    mark_page()
    wordmark_page()
    latin_page()
    lockups_page()
    colorways_page()
    clearspace_page()
    misuse_page()
    colors_page()
    ratio_page()
    scales_page()
    type_page()
    hierarchy_page()
    pairing_page()
    visual_hierarchy_page()
    pattern_page()
    stationery_pages()
    signage_page()
    digital_page()
    consistency_page()
    # contents goes second; page numbers count it
    PAGES.insert(1, ("المحتويات", "", "", False))
    toc_rows = contents()
    toc = f'{head("المحتويات", "المحتويات")}<ol class="toc">{"".join(toc_rows)}</ol>'
    PAGES[1] = ("المحتويات", "", toc, False)

    sections = []
    for i, (section, _title, body, dark) in enumerate(PAGES):
        folio = "" if i == 0 else f'<div class="folio"><span class="sec">{esc(section)}</span><span>بالجملة · دليل الهوية البصرية · {i + 1}</span></div>'
        inner = body if i == 0 else f'<div class="pad">{body}</div>'
        sections.append(f'<section class="page{" dark" if dark else ""}" aria-label="{esc(section or "الغلاف")}">{inner}{folio}</section>')

    css = CSS % {"paper": PAPER, "ink": INK, "nuqta": NUQTA, "muted": STEPS["ink-600"], "line": STEPS["ink-200"],
                 "soft": STEPS["paper-200"], "on_accent": ON_ACCENT, "accent_text": STEPS["nuqta-700"],
                 "gutter": STEPS["paper-300"], "ink400": STEPS["ink-400"], "ink800": STEPS["ink-800"],
                 "nuqta100": STEPS["nuqta-100"], "accent_fill": ACCENT_FILL}
    doc = f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>دليل هوية بالجملة</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Alexandria:wght@300..900&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>{css}</style>
</head>
<body>
<main class="book">
{"".join(sections)}
</main>
<script>
// Fit the fixed A4 pages to narrow screens; print always uses real size.
(function(){{
  function fit(){{ var w = document.body.clientWidth - 32; var z = Math.min(1, w / 1123); document.documentElement.style.setProperty('--z', z.toFixed(4)); }}
  fit(); addEventListener('resize', fit);
}})();
</script>
</body>
</html>
'''
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)
    print(f"guidelines: {len(PAGES)} pages, {len(doc) // 1024} KB")


if __name__ == "__main__":
    build()
