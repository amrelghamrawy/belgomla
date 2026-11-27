# هوية بالجملة البصرية · BelGomla brand identity

الدليل الكامل: [guidelines/belgomla-brand-guidelines.pdf](guidelines/belgomla-brand-guidelines.pdf) (نسخة للتصفح: [guidelines/belgomla-brand-guidelines.html](guidelines/belgomla-brand-guidelines.html)).

## الفكرة في سطرين

الرمز «الكرتونة»: كرتونة مفتوحة نراها من فوق، أربع ضلف حول نقطة برتقالية. النقطة هي الوحدة في الطلب، وهي أيضاً النقطة التي تُقاس بها الحروف في الخط العربي. أطراف الضلف وحروف «بالجملة» مقطوعة كلها بزاوية واحدة 45°، زاوية القلم.

| | |
|---|---|
| الألوان | الورق `#FFF8F0` ‏60٪ · الحبر (رمادي داكن) `#2B2B2B` ‏30٪ · النقطة (برتقالي) `#E8590C` ‏10٪. الأزرار تُملأ بالدرجة الأعمق `#C84D0A` ونصها أبيض |
| الخطوط | Alexandria للعناوين والشعار · IBM Plex Sans Arabic للنصوص (رخصة SIL OFL، الملفات في `typography/fonts`) |
| الرمز | شبكة 60U، النقطة 12U، سُمك الضلفة 6U، الفتحة 4U |

## المجلدات

| المجلد | ما فيه |
|---|---|
| `logos/svg` | كل التشكيلات بستة ألوان: `belgomla-{التشكيل}-{اللون}.svg`. التشكيلات: `horizontal` (الأساسي)، `horizontal-bilingual`، `stacked`، `stacked-bilingual`، `mark`، `tile`، `wordmark-ar`، `wordmark-en`، `wordmark-bilingual`. الألوان: `primary`، `reversed`، `ink`، `paper`، `black`، `white` |
| `logos/png` | نسخ PNG شفافة بعرض 2000 بكسل للبرامج التي لا تقرأ SVG |
| `logos/app-icon` | أيقونة التطبيق (1024 إلى 16 بكسل، ونسخة maskable)، و`favicon.svg` و`favicon.ico`، وصورة حساب واتساب |
| `colors` | `belgomla-colors.css` للكود، `.json` للأدوات، `.ase` لـ Adobe، `.gpl` لـ GIMP/Inkscape، و`contrast.md` |
| `typography/fonts` | ملفات الخطين مع رخصتيهما |
| `patterns` | نمط «الرصّة» وشبكة النقاط، وفي `patterns/tiles` بلاطة واحدة متصلة الأطراف لعمل Pattern Swatch |
| `stationery` | بطاقة العمل، الخطاب A4 (بنص وفارغ)، الظرف DL، بطاقة التحية، بطاقة متجر التاجر A6، توقيع البريد. لكل قطعة SVG قابل للتعديل وPDF للطباعة وPNG للمعاينة |
| `signage` | ثلاث لوحات A3 (الواجهة، الداخل، ملصق واجهة التاجر)، وفي `signage/production` الأوجه بالمقاس الحقيقي |
| `guidelines` | دليل الهوية HTML وPDF، وصور الصفحات في `guidelines/pages` |
| `source` | المولّدات: كل ما سبق يُبنى من هنا |

الأسماء والأرقام والعنوان على القرطاسية أمثلة (`name@belgomla.app`، `+20 100 000 0000`، «العنوان · المدينة · مصر»): غيّرها في `source/build_stationery.py` قبل الطباعة.

## تغيير الألوان لاحقاً

1. عدّل الألوان الثلاثة في [source/brand.json](source/brand.json).
2. شغّل من داخل `source`:

```bash
pip install -r requirements.txt     # مرة واحدة
python build_all.py
```

يتولد كل شيء من جديد، ومعه موقع belgomla.app (ألوانه وخطوطه في `marketing/site/assets/brand/brand.css`، والشعار والأيقونات وصورة المشاركة `share.jpg`): الشعارات والأيقونات والأنماط والقرطاسية واللافتات والدليل (PNG وPDF عبر Playwright الموجود في `frontend/node_modules`). الدرجات المساعدة تُحسب تلقائياً، ودرجات النص تُضبط لتنجح في WCAG AA. إذا جعل لونٌ جديد نصاً غير مقروء يتوقف الأمر ويذكر أي زوج ألوان فشل.

إذا تغيّر لون اللمسة إلى لون آخر (مثلاً من البرتقالي إلى الأخضر)، عدّل أيضاً كلماته في `names` داخل `brand.json`: `hue` (أخضر) و`hue_f` (خضراء) و`hue_def` (الأخضر) و`hue_adv` (أخضرَ). نصوص الدليل واللافتات تقرأ اسم اللون من هناك.

قيم الطباعة (CMYK وPantone) في `brand.json` تُكتب يدوياً بعد أي تغيير، لأنها لا تُشتق من لون شاشة، وتُراجع دائماً على نسخة تجريبية مطبوعة.

يحتاج Python 3.12 أو أحدث. لتجربة ألوان على نسخة خارج المشروع، انسخ `source` و`typography` إلى مجلد آخر وشغّل `build_all.py` مع `BELGOMLA_FRONTEND=<مسار frontend>` حتى يجد Playwright.

`python build_all.py --no-render` يبني SVG وCSS وJSON فقط، من غير PNG ولا PDF.

## ما لم يُطبّق بعد

الهوية موجودة هنا فقط. لوحة التحكم ما زالت بهوية D104 (البنفسجي)، وصفحة belgomla.app بهوية D113، والمتجر بهوية التاجر (D67، ولن يتغير). تطبيق الهوية على أي منها قرار منفصل (D115 في `src-md-files/06-open-decisions.md`).
