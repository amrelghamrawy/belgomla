/**
 * D116 (DESIGN.md «Charts»): one series is the point, in the nuqta; the comparison is a dashed warm grey, the rest
 * context beige. Text on a chart is Ink or Muted Ink, never a series colour. The values are `.dash-theme`'s tokens,
 * so a chart follows the theme rather than repeating its hex.
 */
export const CHART_COLORS = {
  current: "var(--nuqta)",
  previous: "var(--previous)",
  context: "var(--context)",
  danger: "var(--destructive)",
  grid: "var(--hairline)",
  base: "var(--field-line)",
  ink: "var(--foreground)",
  muted: "var(--muted-foreground)",
} as const;

/** Axis ticks: Muted Ink at 11.5px, tabular figures. */
export const AXIS_TICK = { fill: CHART_COLORS.muted, fontSize: 11.5, style: { fontVariantNumeric: "tabular-nums" } };

/** Column bars: at most 22px wide, 4px top corners, square at the base. */
export const COLUMN = { maxBarSize: 22, radius: [4, 4, 0, 0] as [number, number, number, number] };
