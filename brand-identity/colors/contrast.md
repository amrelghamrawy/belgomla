# BelGomla contrast table

Generated from `source/brand.json`. WCAG 2.2: body text needs 4.5:1; large text (24px, or 18.7px bold) and UI shapes need 3:1.

| Foreground | Background | Ratio | Body text | Large text / shapes | Use |
|---|---|---|---|---|---|
| ink `#2B2B2B` | paper `#FFF8F0` | 13.44:1 | pass | pass | النص الأساسي على الورق |
| ink `#2B2B2B` | white `#FFFFFF` | 14.16:1 | pass | pass | النص على البطاقات البيضاء |
| ink-600 `#666462` | paper `#FFF8F0` | 5.59:1 | pass | pass | النص الثانوي على الورق |
| paper `#FFF8F0` | ink `#2B2B2B` | 13.44:1 | pass | pass | النص على الحبر |
| nuqta `#E8590C` | ink `#2B2B2B` | 3.95:1 | fail | pass | البرتقالي على الحبر: أشكال ونص كبير |
| white `#FFFFFF` | nuqta-fill `#C84D0A` | 4.64:1 | pass | pass | النص على زر برتقالي |
| nuqta-700 `#C04C0E` | paper `#FFF8F0` | 4.66:1 | pass | pass | رابط برتقالي على الورق |
| ink-400 `#8F8B88` | paper `#FFF8F0` | 3.21:1 | fail | pass | حد حقل أو أيقونة غير نشطة |
| white `#FFFFFF` | nuqta `#E8590C` | 3.58:1 | fail | pass | الأبيض على البرتقالي نفسه |
| ink `#2B2B2B` | nuqta `#E8590C` | 3.95:1 | fail | pass | الحبر على البرتقالي نفسه |
| nuqta `#E8590C` | paper `#FFF8F0` | 3.40:1 | fail | pass | البرتقالي على الورق: للنقطة والأشكال الكبيرة فقط |
