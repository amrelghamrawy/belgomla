"use client";

import { useId } from "react";
import {
  Area,
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  type TooltipContentProps,
  type TooltipValueType,
  XAxis,
  YAxis,
} from "recharts";

import type { SalesAnalyticsReport } from "@/lib/api/types";
import { ar } from "@/lib/copy/ar";
import { useEntranceMotion } from "@/lib/dashboard/motion";
import { alignPrevious, type TrendPoint } from "@/lib/dashboard/report-range";
import { formatDay } from "@/lib/format/date";
import { formatMoney } from "@/lib/format/money";

import { AXIS_TICK, CHART_COLORS } from "./chart-theme";
import { compact } from "./SalesChart";

const copy = ar.dashboard.reports;

type Point = TrendPoint & { label: string };

type Labels = { currentLabel: string; previousLabel: string };

/** The legend's line keys: a solid nuqta stroke for the period, a dashed warm grey one for the comparison. */
function CurrentKey() {
  return <span aria-hidden className="bg-nuqta inline-block h-0.5 w-4 shrink-0 rounded-full" />;
}

function PreviousKey() {
  return <span aria-hidden className="border-previous inline-block w-4 shrink-0 border-t-2 border-dashed" />;
}

/** One read-out for the day under the crosshair: the values first (Ink 600), then what they are (Muted Ink). */
function TrendTooltip({
  active,
  payload,
  currentLabel,
  previousLabel,
}: TooltipContentProps<TooltipValueType, string | number> & Labels) {
  const point = payload?.[0]?.payload as Point | undefined;

  if (!active || point === undefined) {
    return null;
  }

  return (
    <div className="bg-popover shadow-menu grid min-w-44 gap-1.5 rounded-xl border border-[rgb(43_43_43/0.07)] px-3 py-2.5 text-xs">
      <p className="text-muted-foreground font-medium">{point.label}</p>
      <p className="flex items-center gap-2">
        <CurrentKey />
        <strong className="text-sm font-semibold tabular-nums">{formatMoney(point.netMoney)}</strong>
        <span className="text-muted-foreground ms-auto">{currentLabel}</span>
      </p>
      {point.previousMoney !== null && point.previousStart !== null && (
        <p className="flex items-center gap-2">
          <PreviousKey />
          <strong className="text-sm font-semibold tabular-nums">{formatMoney(point.previousMoney)}</strong>
          <span className="text-muted-foreground ms-auto">
            {previousLabel} · {formatDay(point.previousStart)}
          </span>
        </p>
      )}
    </div>
  );
}

/**
 * D116 «SalesTrendChart»: net sales per bucket as a 2px nuqta line over a wash of the nuqta fading from 18% to 0,
 * the previous period of the same length as a 1.6px dashed warm grey line aligned by position, and the latest point
 * as a nuqta dot ringed in white; a two-entry legend with line keys, solid Hairline grid, a Field Line crosshair
 * snapped to the bucket with one read-out for both lines (arrow keys move it: Recharts' accessibility layer), and a
 * visually hidden table with every value. Time runs right to left in RTL (reversed axis, values on the right).
 */
export function SalesTrendChart({ report }: { report: SalesAnalyticsReport }) {
  return (
    <TrendChart
      buckets={report.buckets}
      previous={report.previous.buckets}
      label={copy.trendLabel(formatDay(report.from), formatDay(report.to))}
    />
  );
}

/** The trend line itself, for any buckets and the previous period's (the season report's weeks too, D114 e). */
export function TrendChart({
  buckets,
  previous,
  label,
  currentLabel = copy.currentPeriod,
  previousLabel = copy.previousPeriod,
}: {
  buckets: readonly { period_start: string; net: string }[];
  previous: readonly { period_start: string; net: string }[];
  label: string;
  currentLabel?: string;
  previousLabel?: string;
}) {
  const motion = useEntranceMotion();
  const wash = `trend-wash-${useId().replace(/[^a-zA-Z0-9_-]/g, "")}`;
  const points: Point[] = alignPrevious(buckets, previous).map((point) => ({
    ...point,
    label: formatDay(point.periodStart),
  }));
  const last = points.length - 1;
  const comparing = previous.length > 0;

  return (
    <figure aria-label={label} className="flex w-full flex-col gap-3">
      <figcaption className="text-muted-foreground flex flex-wrap gap-x-4 gap-y-1 text-[0.8125rem]">
        <span className="flex items-center gap-2">
          <CurrentKey />
          {currentLabel}
        </span>
        {comparing && (
          <span className="flex items-center gap-2">
            <PreviousKey />
            {previousLabel}
          </span>
        )}
      </figcaption>
      <div className="h-64 w-full md:h-72">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={points} margin={{ top: 10, right: 4, bottom: 4, left: 10 }}>
            <defs>
              <linearGradient id={wash} x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor={CHART_COLORS.current} stopOpacity={0.18} />
                <stop offset="100%" stopColor={CHART_COLORS.current} stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid vertical={false} stroke={CHART_COLORS.grid} strokeWidth={1} />
            <XAxis
              dataKey="label"
              reversed
              tickLine={false}
              axisLine={{ stroke: CHART_COLORS.base }}
              tick={AXIS_TICK}
              tickMargin={8}
              minTickGap={20}
            />
            <YAxis
              orientation="right"
              tickLine={false}
              axisLine={false}
              width={48}
              tick={AXIS_TICK}
              tickFormatter={compact}
            />
            <Tooltip
              content={(props) => <TrendTooltip {...props} currentLabel={currentLabel} previousLabel={previousLabel} />}
              cursor={{ stroke: CHART_COLORS.base, strokeWidth: 1 }}
            />
            {comparing && (
              <Line
                dataKey="previous"
                stroke={CHART_COLORS.previous}
                strokeWidth={1.6}
                strokeDasharray="5 5"
                strokeLinecap="round"
                dot={false}
                activeDot={{ r: 5, fill: CHART_COLORS.previous, stroke: "#ffffff", strokeWidth: 2 }}
                connectNulls
                isAnimationActive={motion}
                animationDuration={1200}
                animationEasing="ease-out"
              />
            )}
            <Area
              dataKey="net"
              type="linear"
              stroke={CHART_COLORS.current}
              strokeWidth={2}
              strokeLinejoin="round"
              fill={`url(#${wash})`}
              dot={(props: { cx?: number; cy?: number; index?: number }) =>
                props.index === last && props.cx !== undefined && props.cy !== undefined ? (
                  <circle
                    key="latest"
                    cx={props.cx}
                    cy={props.cy}
                    r={5}
                    fill={CHART_COLORS.current}
                    stroke="#ffffff"
                    strokeWidth={2}
                  />
                ) : (
                  <g key={`dot-${props.index ?? 0}`} />
                )
              }
              activeDot={{ r: 5, fill: CHART_COLORS.current, stroke: "#ffffff", strokeWidth: 2 }}
              isAnimationActive={motion}
              animationDuration={1200}
              animationEasing="ease-out"
            />
          </ComposedChart>
        </ResponsiveContainer>
      </div>
      {/* In a wrapper: a <table> ignores overflow, so sr-only on the table itself let it widen the page on phones. */}
      <div className="sr-only">
        <table>
          <caption>{label}</caption>
          <thead>
            <tr>
              <th scope="col">{copy.period}</th>
              <th scope="col">{currentLabel}</th>
              {comparing && <th scope="col">{previousLabel}</th>}
            </tr>
          </thead>
          <tbody>
            {points.map((point) => (
              <tr key={point.periodStart}>
                <th scope="row">{point.label}</th>
                <td>{formatMoney(point.netMoney)}</td>
                {comparing && <td>{point.previousMoney === null ? "" : formatMoney(point.previousMoney)}</td>}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </figure>
  );
}
