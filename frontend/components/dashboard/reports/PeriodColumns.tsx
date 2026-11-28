"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  type TooltipContentProps,
  type TooltipValueType,
  XAxis,
  YAxis,
} from "recharts";

import type { Money } from "@/lib/api/types";
import { useEntranceMotion } from "@/lib/dashboard/motion";
import { formatDay } from "@/lib/format/date";
import { formatMoney } from "@/lib/format/money";

import { AXIS_TICK, CHART_COLORS, COLUMN } from "./chart-theme";
import { compact } from "./SalesChart";

export type PeriodPoint = { period_start: string; value: Money };

type Point = { label: string; value: number; money: Money };

function PeriodTooltip({ active, payload }: TooltipContentProps<TooltipValueType, string | number>) {
  const point = payload?.[0]?.payload as Point | undefined;

  if (!active || point === undefined) {
    return null;
  }

  return (
    <div className="bg-popover shadow-menu grid gap-0.5 rounded-xl border border-[rgb(43_43_43/0.07)] px-3 py-2 text-xs">
      <p className="text-sm font-semibold tabular-nums">{formatMoney(point.money)}</p>
      <p className="text-muted-foreground">{point.label}</p>
    </div>
  );
}

/**
 * D116 «PeriodColumns»: one money series per period as nuqta columns (one series, so the card title names it and no
 * legend is drawn): at most 22px wide with 4px top corners, square at the base, on a Hairline grid, Muted Ink ticks
 * and compact values on the right axis; a tooltip per column; time runs right to left in RTL. The table under it
 * carries the same numbers.
 */
export function PeriodColumns({ points, label }: { points: PeriodPoint[]; label: string }) {
  const motion = useEntranceMotion();
  const data: Point[] = points.map((point) => ({
    label: formatDay(point.period_start),
    value: Number(point.value),
    money: point.value,
  }));

  return (
    <figure aria-label={label} className="h-60 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 8, right: 4, bottom: 4, left: 10 }} barCategoryGap="20%">
          <CartesianGrid vertical={false} stroke={CHART_COLORS.grid} strokeWidth={1} />
          <XAxis
            dataKey="label"
            reversed
            tickLine={false}
            axisLine={{ stroke: CHART_COLORS.base }}
            tick={AXIS_TICK}
            tickMargin={8}
            minTickGap={16}
          />
          <YAxis
            orientation="right"
            tickLine={false}
            axisLine={false}
            width={44}
            tick={AXIS_TICK}
            tickFormatter={compact}
          />
          <Tooltip content={PeriodTooltip} cursor={{ fill: "var(--paper)" }} />
          <Bar
            dataKey="value"
            fill={CHART_COLORS.current}
            maxBarSize={COLUMN.maxBarSize}
            radius={COLUMN.radius}
            isAnimationActive={motion}
            animationDuration={900}
            animationEasing="ease-out"
          />
        </BarChart>
      </ResponsiveContainer>
    </figure>
  );
}
