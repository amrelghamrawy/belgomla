"""BelGomla stationery, drawn in millimetres as editable SVG.

Items (trim sizes):
  business card 90 x 50 (two sides, 3 mm bleed on the printed side)
  letterhead A4 210 x 297
  envelope DL 220 x 110 (front and back)
  compliment slip 210 x 99
  merchant store card A6 105 x 148 (co-branded: the merchant's store link and QR)
  email signature (HTML)

Names, numbers and addresses are placeholders: replace them per person.
Items printed on natural (cream) stock carry no background, so the paper
itself is the 60 % ground; previews are rendered on Paper.
Run from this folder:  python build_stationery.py
"""
from __future__ import annotations

import os

from svgkit import (AR, INK, NUQTA, PAPER, PT, STEPS, TX, document, hline, icon, lines, logo, nuqta,
                    pattern_defs, qr_path, text, write)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "stationery")

PERSON = {"ar": "أحمد سامي", "ar_title": "نجاح التجار", "en": "Ahmed Samy", "en_title": "Merchant Success"}
PHONE = "+20 100 000 0000"
EMAIL = "name@belgomla.app"
WEB = "belgomla.app"
ADDRESS = "العنوان · المدينة · مصر"
MUTED = STEPS["ink-600"]


def business_card():
    W, H, B = 90, 50, 3
    # side A: the brand side, full Ink to the bleed
    g, w, h = logo("stacked-bilingual", "reversed", W / 2, H / 2, h=29, anchor="center", valign="middle")
    a = f'<rect x="{-B}" y="{-B}" width="{W + 2 * B}" height="{H + 2 * B}" fill="{INK}"/>' + g
    write(os.path.join(OUT, "business-card", "belgomla-business-card-front.svg"),
          document(W, H, a, bleed=B, title="BelGomla business card — brand side"))

    # side B: the person, Arabic on the right and Latin on the left
    m = 6
    b = [icon(W - m - 8, m, 8),
         text(W - m, 23, PERSON["ar"], 10.5, AR, 700),
         text(W - m, 27.8, PERSON["ar_title"], 7, TX, 400, MUTED),
         text(m, 23, PERSON["en"], 8.5, AR, 600, rtl=False),
         text(m, 27.8, PERSON["en_title"], 6.5, TX, 400, MUTED, rtl=False),
         hline(m, W - m - 2.2, 34.5, STEPS["paper-300"], 0.3),
         nuqta(W - m - 1.1, 34.5, 2.2),
         text(W - m, 43, PHONE, 7, TX, 500, rtl=False, anchor="end"),
         text(W / 2 + 1, 43, EMAIL, 7, TX, 500, rtl=False, anchor="middle"),
         text(m, 43, WEB, 7, TX, 500, rtl=False)]
    write(os.path.join(OUT, "business-card", "belgomla-business-card-back.svg"),
          document(W, H, "".join(b), title="BelGomla business card — person side"))


LETTER = [
    "تحية طيبة وبعد،",
    "",
    "يسعدنا أن نرحب بكم في بالجملة. جهّزنا لكم متجر جملة خاصاً بكم على عنوان باسمكم،",
    "يرى فيه عملاؤكم من أصحاب المكتبات منتجاتكم وحدها، ويطلبون منه مباشرة من الموبايل.",
    "",
    "ومن لوحة التحكم يتابع فريقكم الطلبات الجديدة ويؤكدها ويجهزها، ويضبط أسعار كل عميل",
    "وشرائح الكميات، ويسجل التحصيل والمديونيات، ويستلم البضاعة ويتابع المخزون.",
    "",
    "سنتواصل معكم خلال الأيام القادمة لتحديد موعد لإدخال الأصناف وتدريب الفريق،",
    "ويسعدنا تواصلكم معنا لأي استفسار على الرقم الموضح أسفل هذا الخطاب.",
    "",
    "وتفضلوا بقبول فائق الاحترام،",
]


def letterhead():
    W, H, m = 210, 297, 20
    g, _, _ = logo("horizontal-bilingual", "primary", W - m, 16, h=15)
    body = [g,
            text(m, 21, "التاريخ: 27 نوفمبر 2026", 8.5, TX, 400, MUTED, anchor="end"),
            text(m, 26.5, "المرجع: BG-2026-014", 8.5, TX, 400, MUTED, anchor="end"),
            text(W - m, 56, "السادة / مكتبة النور", 10, TX, 600),
            text(W - m, 62, "عناية: مدير المبيعات", 9.5, TX, 400, MUTED),
            text(W - m, 78, "الموضوع: تجهيز متجر الجملة الخاص بكم", 11.5, AR, 600),
            lines(W - m, 92, LETTER, 10, 6.4, family=TX),
            text(W - m, 178, "فريق بالجملة", 11, AR, 600),
            text(W - m, 184.5, f"{PERSON['ar']} — {PERSON['ar_title']}", 9.5, TX, 400, MUTED),
            hline(m, W - m - 2.6, 272, STEPS["paper-300"], 0.35),
            nuqta(W - m - 1.3, 272, 2.6),
            text(W - m, 280, ADDRESS, 7.5, TX, 400, MUTED),
            text(W / 2, 280, f"{PHONE}   ·   {EMAIL}", 7.5, TX, 400, MUTED, rtl=False, anchor="middle"),
            text(m, 280, WEB, 7.5, TX, 600, INK, rtl=False)]
    write(os.path.join(OUT, "letterhead", "belgomla-letterhead-a4.svg"),
          document(W, H, "".join(body), title="BelGomla letterhead A4"))
    # an empty version for real letters
    empty = [b for b in body if "LETTER" not in b]
    blank = "".join([g, hline(m, W - m - 2.6, 272, STEPS["paper-300"], 0.35), nuqta(W - m - 1.3, 272, 2.6),
                     text(W - m, 280, ADDRESS, 7.5, TX, 400, MUTED),
                     text(W / 2, 280, f"{PHONE}   ·   {EMAIL}", 7.5, TX, 400, MUTED, rtl=False, anchor="middle"),
                     text(m, 280, WEB, 7.5, TX, 600, INK, rtl=False)])
    del empty
    write(os.path.join(OUT, "letterhead", "belgomla-letterhead-a4-blank.svg"),
          document(W, H, blank, title="BelGomla letterhead A4 — blank"))


def envelope():
    W, H, m = 220, 110, 14
    g, w, h = logo("horizontal-bilingual", "primary", W - m, 12, h=11)
    front = [g,
             text(W - m, 12 + h + 6, ADDRESS, 7.5, TX, 400, MUTED),
             text(W - m, 12 + h + 10.5, WEB, 7.5, TX, 600, INK, rtl=False, anchor="end"),
             text(W - 100, 66, "إلى:", 9, TX, 600, MUTED)]
    for i in range(3):
        front.append(hline(m + 10, W - 100 - 12, 66 + i * 9, STEPS["paper-300"], 0.3))
    front.append(nuqta(m + 4, H - m, 3))
    write(os.path.join(OUT, "envelope", "belgomla-envelope-dl-front.svg"),
          document(W, H, "".join(front), title="BelGomla envelope DL — front"))
    B = 3
    defs = pattern_defs("stack", "paper", scale=0.006)
    back = (f'<rect x="{-B}" y="{-B}" width="{W + 2 * B}" height="{H + 2 * B}" fill="{PAPER}"/>'
            f'<rect x="{-B}" y="{-B}" width="{W + 2 * B}" height="{H + 2 * B}" fill="url(#stack)"/>')
    write(os.path.join(OUT, "envelope", "belgomla-envelope-dl-back.svg"),
          document(W, H, back, bleed=B, defs=defs, title="BelGomla envelope DL — back (pattern)"))


def compliment_slip():
    W, H, m = 210, 99, 16
    g, w, h = logo("horizontal-bilingual", "primary", W - m, 14, h=12)
    body = [g,
            text(W - m, 58, "مع أطيب التحيات", 20, AR, 700),
            text(W - m, 66, "With compliments", 9, AR, 400, MUTED, rtl=False, anchor="end"),
            hline(m, W - m - 2.4, 82, STEPS["paper-300"], 0.3),
            nuqta(W - m - 1.2, 82, 2.4),
            text(W - m, 89, ADDRESS, 7.5, TX, 400, MUTED),
            text(W / 2, 89, f"{PHONE}   ·   {EMAIL}", 7.5, TX, 400, MUTED, rtl=False, anchor="middle"),
            text(m, 89, WEB, 7.5, TX, 600, INK, rtl=False)]
    write(os.path.join(OUT, "compliment-slip", "belgomla-compliment-slip-dl.svg"),
          document(W, H, "".join(body), title="BelGomla compliment slip"))


def store_card():
    """A6 card a merchant puts on the counter or hands to retailers.

    It promotes the merchant's own store (D67: the storefront is the
    merchant's), so the merchant's name leads and BelGomla signs the foot.
    """
    W, H, B = 105, 148, 3
    store, url = "مكتبة النور", "alnoor.belgomla.app"
    defs = pattern_defs("stack", "ink", scale=0.0045)
    band = 47
    parts = [f'<rect x="{-B}" y="{-B}" width="{W + 2 * B}" height="{H + 2 * B}" fill="{PAPER}"/>',
             f'<rect x="{-B}" y="{-B}" width="{W + 2 * B}" height="{band + B}" fill="url(#stack)"/>',
             text(W / 2, 23, "اطلب بالجملة", 25, AR, 800, PAPER, anchor="middle"),
             text(W / 2, 35, "من متجرنا أونلاين", 14, AR, 700, NUQTA, anchor="middle"),
             text(W / 2, 61, store, 19, AR, 800, INK, anchor="middle"),
             text(W / 2, 67.5, "كتب خارجية وأدوات مكتبية بالجملة", 7.5, TX, 400, MUTED, anchor="middle")]
    box, qs = 42, 33
    bx, by = (W - box) / 2, 73
    parts.append(f'<rect x="{bx}" y="{by}" width="{box}" height="{box}" rx="4" fill="#FFFFFF"/>')
    parts.append(qr_path("https://" + url, bx + (box - qs) / 2, by + (box - qs) / 2, qs))
    parts.append(text(W / 2, 123, url, 9.5, TX, 600, INK, rtl=False, anchor="middle"))
    parts.append(text(W / 2, 129.5, "امسح الكود  ·  سجّل برقم موبايلك  ·  اطلب ويوصلك المتجر", 6.8, TX, 500, MUTED, anchor="middle"))
    parts.append(hline(12, W - 12, 134.5, STEPS["paper-300"], 0.3))
    lg, lw, lh = logo("horizontal", "primary", 0, 0, h=5.2)
    label_w = 11.2
    total = label_w + 2 + lw
    right = W / 2 + total / 2
    parts.append(text(right, 141.6, "متجر على", 7, TX, 500, MUTED))
    lg, lw, lh = logo("horizontal", "primary", right - label_w - 2, 137.4, h=5.2)
    parts.append(lg)
    write(os.path.join(OUT, "store-card", "belgomla-store-card-a6.svg"),
          document(W, H, "".join(parts), bleed=B, defs=defs, title="BelGomla merchant store card A6"))


SIGNATURE = """<!-- BelGomla email signature. Host the logo PNG on belgomla.app and put its full https URL in src.
     Tables and inline styles only: email clients ignore <style> and web fonts. -->
<table cellpadding="0" cellspacing="0" border="0" dir="rtl" style="font-family:Tahoma,Arial,sans-serif;color:{ink};">
  <tr>
    <td style="padding:0 0 10px 0;">
      <img src="belgomla-horizontal-primary-480.png" width="160" alt="بالجملة BelGomla" style="display:block;border:0;">
    </td>
  </tr>
  <tr>
    <td style="font-size:15px;font-weight:bold;line-height:22px;">{name}</td>
  </tr>
  <tr>
    <td style="font-size:13px;line-height:20px;color:{muted};">{title} · {en}, {en_title}</td>
  </tr>
  <tr>
    <td style="padding:8px 0 0 0;border-top:1px solid {line};font-size:13px;line-height:20px;">
      <span dir="ltr">{phone}</span> &nbsp;<span style="color:{nuqta};">&#9670;</span>&nbsp;
      <a href="mailto:{email}" style="color:{ink};text-decoration:none;" dir="ltr">{email}</a> &nbsp;<span style="color:{nuqta};">&#9670;</span>&nbsp;
      <a href="https://{web}" style="color:{link};text-decoration:none;font-weight:bold;" dir="ltr">{web}</a>
    </td>
  </tr>
</table>
"""


def email_signature():
    write(os.path.join(OUT, "email-signature", "belgomla-email-signature.html"), SIGNATURE.format(
        ink=INK, muted=MUTED, line=STEPS["paper-300"], nuqta=NUQTA, link=STEPS["nuqta-700"],
        name=PERSON["ar"], title=PERSON["ar_title"], en=PERSON["en"], en_title=PERSON["en_title"],
        phone=PHONE, email=EMAIL, web=WEB))


def main():
    business_card()
    letterhead()
    envelope()
    compliment_slip()
    store_card()
    email_signature()
    print("stationery written")


if __name__ == "__main__":
    main()
