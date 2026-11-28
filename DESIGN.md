---
name: BelGomla Dashboard
description: The merchant dashboard in the BelGomla brand identity (D115), the same for every merchant (D116). Layout and component behaviour carry over from D104; colours, faces, surfaces, charts and motion follow belgomla.app.
colors:
  surface: "#EFE7DD"
  paper: "#FFF8F0"
  panel: "#FFFFFF"
  ink: "#2B2B2B"
  ink-muted: "#555452"
  hairline: "#EFE9E1"
  field-line: "#DCD4C8"
  row-hover: "#FBF7F2"
  action: "#C84D0A"
  action-deep: "#A9420A"
  nuqta: "#E8590C"
  nuqta-soft: "#FCE9DD"
  nuqta-ink: "#AD440C"
  ring-track: "#F7E4D7"
  previous: "#8C847A"
  context: "#D3CABE"
  ok: "#1F7A45"
  ok-soft: "#EAF4EE"
  warn: "#9A5800"
  warn-soft: "#FFF6DA"
  danger: "#B42318"
  danger-soft: "#FBEAE8"
  done-soft: "#F3EEE8"
typography:
  display:
    fontFamily: "Alexandria, IBM Plex Sans Arabic, system-ui, sans-serif"
    fontSize: "2.125rem"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "0em"
  display-phone:
    fontFamily: "Alexandria, IBM Plex Sans Arabic, system-ui, sans-serif"
    fontSize: "1.75rem"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "0em"
  title:
    fontFamily: "Alexandria, IBM Plex Sans Arabic, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 500
    lineHeight: 1.4
  figure:
    fontFamily: "IBM Plex Sans Arabic, system-ui, sans-serif"
    fontSize: "1.75rem"
    fontWeight: 600
    lineHeight: 1.1
  nav:
    fontFamily: "IBM Plex Sans Arabic, system-ui, sans-serif"
    fontSize: "0.95rem"
    fontWeight: 500
    lineHeight: 1.4
  body:
    fontFamily: "IBM Plex Sans Arabic, system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.5
    fontFeature: "tnum"
  label:
    fontFamily: "IBM Plex Sans Arabic, system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 500
    lineHeight: 1.4
rounded:
  control-sm: "8px"
  control: "10px"
  inner: "14px"
  panel: "20px"
  pill: "9999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "20px"
  2xl: "24px"
  gutter-phone: "16px"
  gutter-desk: "28px"
components:
  button-primary:
    backgroundColor: "{colors.action}"
    textColor: "{colors.panel}"
    rounded: "{rounded.control}"
    padding: "0 18px"
    height: "40px"
  button-primary-hover:
    backgroundColor: "{colors.action-deep}"
  button-outline:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    height: "40px"
  button-soft:
    backgroundColor: "{colors.nuqta-soft}"
    textColor: "{colors.nuqta-ink}"
    rounded: "{rounded.control}"
    height: "40px"
  input:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "0 14px"
    height: "40px"
  search-pill:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    height: "40px"
    width: "256px"
  segment-on:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    rounded: "{rounded.pill}"
    height: "34px"
  segment-off:
    textColor: "{colors.ink-muted}"
    rounded: "{rounded.pill}"
    height: "34px"
  panel:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    rounded: "{rounded.panel}"
    padding: "20px 24px"
  stat-icon-tile:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    size: "48px"
  badge-new:
    backgroundColor: "{colors.nuqta-soft}"
    textColor: "{colors.nuqta-ink}"
    rounded: "{rounded.pill}"
    height: "24px"
  badge-neutral:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    height: "24px"
  badge-moving:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    rounded: "{rounded.pill}"
    height: "24px"
  badge-ok:
    backgroundColor: "{colors.ok-soft}"
    textColor: "{colors.ok}"
    rounded: "{rounded.pill}"
    height: "24px"
  badge-warn:
    backgroundColor: "{colors.warn-soft}"
    textColor: "{colors.warn}"
    rounded: "{rounded.pill}"
    height: "24px"
  badge-danger:
    backgroundColor: "{colors.danger-soft}"
    textColor: "{colors.danger}"
    rounded: "{rounded.pill}"
    height: "24px"
  nav-item-active:
    textColor: "{colors.ink}"
    height: "44px"
  nav-item:
    textColor: "{colors.ink-muted}"
    height: "44px"
---

# Design System: BelGomla Dashboard

## Overview

**Creative North Star: "The Ledger on Warm Paper"**

The dashboard is the working side of belgomla.app. A merchant who saw the marketing page and opens their dashboard should feel they walked through a door into the same building: the warm beige ground, white cards with soft corners, dark ink for everything worth reading, and one orange used sparingly. It is BelGomla's platform identity (D115), worn the same way by every merchant (D116); the tenant contributes only its name and logo, never its colours.

Three roles split the colour, and every screen keeps them apart:

- **Ink selects.** The open tab, the chosen period, the pressed segment, the active nav item: ink (#2B2B2B), never orange.
- **Orange acts.** The one primary button per area fills with the action orange (#C84D0A, white text at 4.64:1).
- **The nuqta measures.** The brand orange (#E8590C) is the data mark: the series a chart is about, a progress fill, the active nav bar, a ring. It is never text (3.58:1 on white); small orange text uses the nuqta ink (#AD440C).

A page reads about 90% achromatic: ground, panels, ink. Status colours speak only for states that need a word (see State), each with an icon and the word inside.

**What carries over from D104 unchanged:** the shell's structure, the 1600px content cap and gutters, `<Table stack>` on phones, the sticky first column, row actions as one pill style, reports that lead with KPIs and charts and fold long tables under a DetailsBlock, the filter panel, the Money component, Arabic-first RTL, no negative letter-spacing, and the Platform Not Tenant rule. Only the look changes.

**Reference.** The look follows the data cards of belgomla.app (`marketing/site/assets/viz/viz.css` is the working example: boards, line chart with read-out, ranked bars, rings, waterfall, status chips), which were themselves adapted from the Ventriloc style summary (https://styles.refero.design/style/f99aca3e-5289-4595-a7cc-77a72052f4b8) in the BelGomla colours instead of the reference's. The dashboard is a tool used all day, so it takes the marketing page's surfaces and charts but much less of its motion.

**Key Characteristics:**
- Warm beige ground (Surface), white panels with 20px corners and no shadow at rest.
- Ink for text, selection and the moving state; the action orange for the primary button; the nuqta for data marks.
- Status as pills: a soft wash, a same-hue ink, an icon and a word.
- Alexandria for page and panel titles, IBM Plex Sans Arabic for everything else, Latin and figures included.
- Charts on one hue: the current series in nuqta, the comparison in dashed warm grey, the rest in context beige.

## Colors

### Ground and surfaces
- **Surface** (#EFE7DD): the page ground behind every panel, the plate of belgomla.app's boards. Ink on it is 11.56:1, muted ink 6.18:1.
- **Panel** (#FFFFFF): panels, tables, the sidebar, tab bars, the top bar's tool pill, dialogs, popovers, fields, outline buttons.
- **Paper** (#FFF8F0): the brand's cream as the quiet fill inside a white panel: the search pill, idle segment hover, the stat-card icon disc, bar and meter tracks, neutral badges, the tenant card in the sidebar, chips inside cards.

### Ink
- **Ink** (#2B2B2B): all text, headings, figures, table cells, the active nav item, the selected segment's fill, the avatar disc.
- **Muted Ink** (#555452): labels, table heads, descriptions, breadcrumb, idle segments and nav items, chart ticks, the small currency suffix, dimmed zero amounts. 7.56:1 on white, 7.18:1 on paper.
- **Hairline** (#EFE9E1): rules inside a panel (header rule, row rules), chart grid lines.
- **Field Line** (#DCD4C8): the 1px border of fields and outline buttons, a chart's base line, the scrollbar thumb.
- **Row Hover** (#FBF7F2): a table row under the pointer, its sticky first cell included.

### Orange
- **Action** (#C84D0A): the primary button and the primary row action once pressed; the focus ring and a focused field's border. White text on it: 4.64:1.
- **Action Deep** (#A9420A): the primary button on hover (6.05:1); nothing else.
- **Nuqta** (#E8590C): data marks only: the current series in a chart (line, area wash, columns), the leading bar of a ranked list, meter and ring fills, the sidebar's active bar, progress. Never text, never a fill under text.
- **Nuqta Soft** (#FCE9DD) with **Nuqta Ink** (#AD440C, 4.94:1 on it): the soft button, the «جديد» order state, a link-like hint, text selection. Nuqta Ink is also the colour of any small orange text on white or paper (5.82:1, 5.52:1).
- **Ring Track** (#F7E4D7): the unfilled part of a ring or a meter that measures in nuqta.

### Chart greys
- **Previous** (#8C847A): the comparison series (previous period, previous season), dashed; 3.69:1 on white, so it is a shape, never text.
- **Context** (#D3CABE): bars and segments that are context to the one the chart is about (the non-leading rows of a ranked list, the deductions of a waterfall, the free part of a stock bar).

### State
Each state is a soft wash with an ink of the same hue (all pass 4.5:1 on their wash), an icon and a word.
- **Good** #1F7A45 on #EAF4EE (4.75:1): delivered, collected, confirmed by the customer, a good KPI change.
- **Warning** #9A5800 on #FFF6DA (5.16:1): partly collected, stale, low stock, «يحتاج متابعة».
- **Danger** #B42318 on #FBEAE8 (5.65:1): cancelled, unpaid, overdue, a bad KPI change, returns in a chart, the notification count, destructive actions.
- **New** Nuqta Ink #AD440C on Nuqta Soft #FCE9DD (4.94:1): a new order waiting for the merchant (pending). It is the brand orange on purpose: the one state that asks for the merchant's action.
- **Neutral** Ink on Paper with a hairline inset: confirmed, preparing.
- **Moving** Paper on Ink (solid): out for delivery, the state in motion.
- **Done** Muted Ink on #F3EEE8 (6.56:1): finished items that should recede in a busy list (an archived row, a voided line).

### Named Rules
**Ink Selects, Orange Acts, the Nuqta Measures.** Selection is ink, the primary action is the action orange, a data mark is the nuqta. A screen that uses orange for a selected tab, or the nuqta for a button, is wrong.

**One Orange Per Area.** One primary (orange) button per panel, toolbar or dialog. Everything else is outline, soft or a row-action pill.

**The Platform Not Tenant Rule.** The dashboard's colours come from `.dash-theme` only. A tenant's brand colours never reach it; its name and logo do.

**Status Is a Word.** A state is never colour alone: the pill carries its icon and its word, and a warning on a stat card prints «يحتاج متابعة» with a warning glyph.

## Typography

**Display face:** Alexandria (D115), for the page title and panel titles only.
**Text face:** IBM Plex Sans Arabic (D40) for everything else, its Latin and its figures included. DM Sans (D104) is retired.

**Character:** Alexandria's geometric Arabic gives headings the brand's voice; Plex keeps long lists, numbers and forms calm and legible. Figures use Plex at 600: proportional for a standalone figure (a KPI, a stat card), tabular in tables, axes and anything that aligns in a column.

### Hierarchy
- **Display** (Alexandria 600, 1.75rem on phones, 2.125rem from 768px, line-height 1.3): the page title on the ground.
- **Title** (Alexandria 500, 1.0625rem): panel titles; a subtitle under it in Muted Ink at 0.8125rem.
- **Figure** (Plex 600, 1.75rem; 1.375rem in a pair of small tiles; 1.25rem on phones): stat-card and KPI values, the currency at 0.4em in Muted Ink.
- **Nav** (Plex 500, 0.95rem; 600 when active): sidebar items.
- **Body** (Plex 400, 0.875rem, line-height 1.5; 500 for the first cell of a row): table cells, lists, form text.
- **Label** (Plex 500, 0.75rem): table heads, KPI labels, hints, chart ticks (11.5px), stacked-card field labels.

### Named Rules
**The Flat Tracking Rule.** No negative letter-spacing anywhere; it breaks Arabic joining.

**The Arabic Leading Rule.** Alexandria headings at 1.3 line-height, never the Latin 1.0 to 1.1, or Arabic lines collide in their dots and ascenders.

**The Exact Money Rule.** Amounts in tables and lists use the Money component: tabular figures, «ج.م» at 0.75em in Muted Ink, a zero amount dimmed to Muted Ink at 400. The text stays «1,250.50 ج.م» for screen readers and copy.

## Layout

As D104. The shell is a white sidebar on the start side (the right in RTL), 17.5rem wide, collapsible to icons on wide screens and a drawer below 768px, on the Surface ground. Beside it a sticky top bar: the sidebar toggle and the breadcrumb («لوحة التحكم / القسم») at the start, and at the end a white pill holding the order search (a paper pill), the bell and the avatar (an ink disc with the user's initial in paper). On phones the breadcrumb gives way to the tenant's logo and name. The bar's background is the Surface at 85% with a backdrop blur.

Content sits in `<main>`, capped at 1600px, 16px gutters on phones and 28px from 768px, 24px between page sections. Card grids use 14px gaps (the boards' rhythm). Panels pad 16px on phones, 20px by 24px from 768px.

`<Table stack>` lists become white cards 12px apart below 768px, exactly as D104 describes. Wider, a table is a white panel whose first column stays put while the rest scrolls.

Reports open with their toolbar (segmented period presets, the range, filter selects in the filter panel, export) and then lead with KPI tiles and a chart; a long table folds under its chart in a DetailsBlock.

## Elevation & Depth

Depth is the step from the beige ground to a white panel, not a shadow. Panels, the sidebar, tab bars, KPI tiles, empty states and the filter panel rest flat with no border and no shadow, like the cards on belgomla.app's boards. Inside a panel, hairlines separate; nothing nested gets its own shadow or border.

Things that float above the page take a warm shadow and a hairline:
- **Menu** (`box-shadow: 0 16px 36px -14px rgb(43 43 43 / 0.32)`, 1px `rgb(43 43 43 / 0.07)` border): popovers, dropdown menus, the chart tooltip.
- **Dialog** (`box-shadow: 0 24px 60px -12px rgb(43 43 43 / 0.3)`): dialogs, alert dialogs, sheets.

### Named Rules
**The Flat Panel Rule.** No resting surface has a shadow or a border. If a panel does not separate from the ground, the ground is wrong, not the panel.

**Nothing Lifts.** A link card shows it is a link by its Row Hover wash and the pointer, not by moving.

## Shapes

Panels, tables, stacked list cards, dialogs, empty states and the filter panel: 20px. Fields, default buttons, selects, textareas and menus: 10px; small buttons 8px. Fills inside a panel (a chip group, an inner block, a highlighted row): 14px. Round things are fully round: segmented controls and their segments, the search pill, the tool pill, status badges, the avatar, the bell, the stat-card icon disc, meter and bar tracks, the sidebar's active bar (4px by 32px), legend dots.

## Components

### Buttons
- **Primary:** Action with white text, 40px, 10px corners, 600; Action Deep on hover. One per area.
- **Outline:** white, Field Line border, Ink text.
- **Soft:** Nuqta Soft with Nuqta Ink text; for a second positive action beside the primary.
- **Ghost:** transparent, Ink; used inside segmented controls and the export pill.
- **Destructive:** Danger Soft with Danger ink; solid Danger with white text only in a confirming dialog.
- **Focus:** a 2px Action ring with 2px offset.

### Segmented control and tabs
A white pill bar (3px inner padding) of 34px pills. Idle segments are Muted Ink, washing to Paper on hover; the chosen one is a solid Ink pill with Paper text. Page tabs and period presets both use it. No glow, no orange.

### Status Badges
24px pills, 600 at 0.75rem, an 11px icon before the word.
- **Order states:** pending «جديد» New (a dot icon), confirmed Neutral, preparing Neutral (a half-filled circle), out for delivery Moving (solid ink, a truck), delivered Good (a check), cancelled Danger (a ban icon).
- **Collection states:** unpaid Danger, partly collected Warning, collected Good.
- **Outline variants:** expiry (Danger outline), pre-order (Ink outline), placed-by-merchant (Field Line outline), each with its Hint.

### Cards / Containers
White, 20px, no shadow, no border, 20px by 24px padding (16px on phones). A title row: the title in Alexandria 500, a Muted Ink subtitle under it, actions or a legend at the end. A header rule, when used, is a Hairline.

### Stat Card
A link panel: a 48px Paper disc with an Ink icon beside a Muted Ink label over the figure. When the figure needs action the disc turns Warning Soft with a Warning icon and «يحتاج متابعة» appears under the figure. Hover washes the card Row Hover; nothing moves.

### KPI Tile
A panel with a Muted Ink label, the figure, and the change against the previous period as a pill: an arrow icon and the signed percentage in Good or Danger on its soft wash (a rise is bad for returns and discounts), Paper with Ink when flat, then «عن الفترة السابقة» in Muted Ink. The tile that leads a report may write its sum underneath as rows (المبيعات / الخصومات / المرتجعات) with Hairline rules, as on belgomla.app.

### Inputs / Fields
White, 1px Field Line border, 10px corners, 40px, 14px side padding. Focus: the border turns Action with a 3px halo of Action at 15%. The top bar's search is a borderless Paper pill with a leading search icon.

### Navigation
- **Sidebar:** white, flat. It opens with the BelGomla logo lockup (D115, `belgomla-horizontal-primary.svg`), then the tenant card (Paper, logo or an Ink initial disc, name over «لوحة بالجملة»), a Hairline, then grouped items under small Muted Ink group labels at 600.
- **Items:** 44px, 20px icons, Muted Ink at 500. Hover: Ink text and a Paper wash. Active: Ink at 600, the icon in Ink, and a 4px by 32px Nuqta bar on the sidebar's inner edge. No orange text, no active fill.
- **Collapsed:** icons with tooltips; the bar stays. **Phones:** a drawer that closes when an item is picked.
- **Bell:** the unread count in a Danger disc ringed in white.

### Row actions
As D104 (one style for every button in a table cell, at most two visible, the rest in a 32px «⋯» menu, the same lucide icons), recoloured: a 32px pill (44px on phones), 8px corners, no border, 13px at 600. Neutral actions sit on Paper with Ink text and an Ink icon, washing to #F3EEE8 on hover; the row's primary action starts on Nuqta Soft with Nuqta Ink and turns solid Action with white on hover; a destructive one is Danger Soft with Danger ink, solid Danger with white on hover. Menu items: 40px, 10px corners, 500, an Ink icon, a Paper wash when focused.

### Tables
White panels with 8px by 12px inner padding. Heads: Muted Ink, 0.75rem at 500, 44px, a Field Line rule under the header row. Cells: Ink at 400 (the first cell 500, sticky at the start edge), 13.6px by 12px padding, Hairline row rules. Rows hover to Row Hover. Numbers tabular. `<Table stack>` on phones as in Layout.

### Charts
One rule above all: a chart has one series that is the point, in Nuqta; everything else is context. Text on a chart (ticks, labels, legend, tooltip) is Ink or Muted Ink, never the series colour. Grid lines are solid Hairlines, the base line Field Line. In RTL, time runs right to left (the oldest day at the right) and the value axis sits on the right.
- **SalesTrendChart (line):** the current period as a 2px Nuqta line over an area wash of Nuqta fading from 18% to 0; the previous period as a 1.6px dashed Previous line; the latest point as a 10px Nuqta dot ringed 2px in white; the peak may carry one dark note («أعلى يوم · 13 نوفمبر», Ink fill, white text). A two-entry legend with line keys (a solid stroke and a dashed one) above. Hover and keyboard: a Field Line crosshair snapped to the nearest day, dots on both series, and one tooltip (Menu shadow, 12px corners) that leads with the values (Ink 600, tabular) and follows with the labels (Muted Ink) and the line keys. Arrow keys move it; a visually hidden table carries every value.
- **PeriodColumns:** the money series as Nuqta columns (at most 22px wide, 4px top corners, square at the base), Hairline grid, Muted Ink 11.5px ticks, compact values on the right axis; a tooltip per column. A highlighted period (the current one) may stay Nuqta while the others drop to Context.
- **Sales chart (overview):** net sales columns in Nuqta, returns in Danger, 4px top corners, a 2px gap between neighbours.
- **BarList (ranked bars):** one row per item: the name, the value (600, tabular) and the share in Muted Ink, then an 8px round bar on a Paper track; the leading bar in Nuqta, the others in Context. Bars share one scale from zero and grow from the start edge. Linked rows wash Row Hover.
- **Aging bar:** as D104 (one stacked bar by age with 2px gaps, the amounts in the legend), on the Danger ramp at 30%, 50%, 75% and 100% by age, «لم يستحق» in Muted Ink at 35%.
- **Ring (a single ratio against its whole):** collection rate, margin, a credit limit used. A 10 to 12px Nuqta arc on a Ring Track, starting at the top, the figure in the middle (Plex 600) with its unit in Muted Ink. Not for comparing parts (that is a BarList).
- **Meter:** the same as a ring in a line: 6 to 8px, Nuqta on Ring Track; a shortage meter (available against ordered) may pair with a Danger pill «ناقص 80».
- **Waterfall (profit and loss), when a page shows the statement as a chart:** totals in Ink, deductions in Context hanging from the previous total, the result in Nuqta, Hairline connectors, the values above each column (Muted Ink for the deductions, signed).

### DetailsBlock
A native `<details>` folding a long table under its chart: the summary in Ink at 600 with a chevron that turns on open, a Paper wash on hover, the table 12px below.

### Filter Panel
A white panel (20px, flat, 16px padding). Above it, the period segmented control at the start and the range and generated-at (Muted Ink 0.75rem) with the export pill at the end.

## Motion

The dashboard moves less than belgomla.app: it is used all day, and motion that is charming once is noise the tenth time.
- **On a page's first paint only:** panels fade in rising 8px (300ms, 40ms apart); a line chart draws from the oldest day to today (1.2s); bars and meters grow from the start edge (0.9s, 60ms apart); rings sweep to their value (1.2s); KPI figures count up (1s, ease-out).
- **Never:** on a refetch, a filter change or a period change (the chart holds its previous render at reduced opacity and changes in place), loops, floating cards, auto-turning tabs, anything driven by scroll.
- **Interaction:** colour changes at 150ms; a pressed button moves 1px down; menus open in 200ms. Nothing lifts on hover.
- **Reduced motion:** every chart and figure in its final state at once; colour changes stay.

## Do's and Don'ts

### Do:
- **Do** put every resting surface on the Surface ground (#EFE7DD) as a white, flat panel with 20px corners.
- **Do** keep the three roles apart: Ink selects, the Action orange (#C84D0A) acts, the Nuqta (#E8590C) marks data.
- **Do** write small orange text in Nuqta Ink (#AD440C), never in the Nuqta or the Action orange.
- **Do** show every state as a pill with an icon and a word, on its soft wash.
- **Do** chart one series in Nuqta and the rest as context (dashed Previous, Context beige), with a legend for two or more series and a hidden table for screen readers.
- **Do** render amounts with the Money component and tabular figures in every table and axis.
- **Do** mark every dashboard list `<Table stack>`, and lead a report with KPI tiles and a chart.
- **Do** mirror for RTL: time right to left, the value axis on the right, bars growing from the right.
- **Do** load Alexandria and IBM Plex Sans Arabic through `next/font` and name them in `.dash-theme`'s font stacks.

### Don't:
- **Don't** use orange for a selected tab, segment or nav item; selection is Ink.
- **Don't** put more than one Action-orange button in a panel, toolbar or dialog.
- **Don't** use the Nuqta (#E8590C) as text or as a fill under text (3.58:1 on white).
- **Don't** give a resting panel a shadow or a border, or a table inside a card its own panel treatment.
- **Don't** use negative letter-spacing, or Latin line-heights under Arabic headings.
- **Don't** animate on refetch or on filter changes, loop anything, or move things on hover.
- **Don't** bring back the D104 indigo (#422afb), lavender (#f4f7fe), navy (#1b2559) or DM Sans.
- **Don't** let a tenant's colours into the dashboard theme; only its name and logo appear.
- **Don't** apply this system to the storefront, which keeps its tenant-branded D67 identity (`.store-theme`).
