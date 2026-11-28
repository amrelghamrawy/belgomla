"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  type TooltipContentProps,
  XAxis,
  YAxis,
  type TooltipValueType,
} from "recharts";

import type { SalesReport } from "@/lib/api/types";
import { ar } from "@/lib/copy/ar";
import { useEntranceMotion } from "@/lib/dashboard/motion";
import { formatDate } from "@/lib/format/date";
import { formatMoney } from "@/lib/format/money";
import { cn } from "@/lib/utils";

import { AXIS_TICK, CHART_COLORS, COLUMN } from "./chart-theme";

const copy = ar.dashboard.reports;

type Point = { label: string; net: number; returns: number; netMoney: string; returnsMoney: string; orders: number };

/** Compact axis ticks: 950 / 1.2K / 3.4M (Western digits, D39). */
export function compact(value: number): string {
  if (Math.abs(value) >= 1_000_000) {
    return `${Number((value / 1_000_000).toFixed(1))}M`;
  }

  if (Math.abs(value) >= 1_000) {
    return `${Number((value / 1_000).toFixed(1))}K`;
  }

  return String(value);
}

function SalesTooltip({ active, payload }: TooltipContentProps<TooltipValueType, string | number>) {
  const point = payload?.[0]?.payload as Point | undefined;

  if (!active || point === undefined) {
    return null;
  }

  return (
    <div className="bg-popover shadow-menu grid min-w-40 gap-1 rounded-xl border border-[rgb(43_43_43/0.07)] px-3 py-2.5 text-xs">
      <p className="text-muted-foreground font-medium">{point.label}</p>
      <p className="flex items-center gap-2">
        <span aria-hidden className="bg-nuqta inline-block size-2.5 shrink-0 rounded-[3px]" />
        <strong className="text-sm font-semibold tabular-nums">{formatMoney(point.netMoney)}</strong>
        <span className="text-muted-foreground ms-auto">{copy.net}</span>
      </p>
      {point.returns > 0 && (
        <p className="flex items-center gap-2">
          <span aria-hidden className="bg-destructive inline-block size-2.5 shrink-0 rounded-[3px]" />
          <strong className="text-sm font-semibold tabular-nums">{formatMoney(point.returnsMoney)}</strong>
          <span className="text-muted-foreground ms-auto">{copy.returns}</span>
        </p>
      )}
      <p className="text-muted-foreground">
        {copy.orders}: <span className="tabular-nums">{point.orders}</span>
      </p>
    </div>
  );
}

/**
 * D116 «Sales chart (overview)»: net sales per period as nuqta columns with the period's returns (BR-R05) in Danger
 * beside them, 4px top corners and a 2px gap between neighbours, a two-entry legend, a Hairline grid and a tooltip
 * per period; time runs right to left in RTL (the axis is reversed and the value axis sits on the right). The table
 * view carries the same numbers.
 */
export function SalesChart({ report, className = "h-72" }: { report: SalesReport; className?: string }) {
  const motion = useEntranceMotion();
  const points: Point[] = report.buckets.map((bucket) => ({
    label: formatDate(bucket.period_start),
    net: Number(bucket.net),
    returns: Number(bucket.returns),
    netMoney: bucket.net,
    returnsMoney: bucket.returns,
    orders: bucket.orders,
  }));

  return (
    <figure
      aria-label={copy.chartLabel(formatDate(report.from), formatDate(report.to))}
      className={cn("flex w-full flex-col gap-2", className)}
    >
      <figcaption className="text-muted-foreground flex gap-4 text-[0.8125rem]">
        <span className="flex items-center gap-1.5">
          <span aria-hidden className="bg-nuqta inline-block size-2.5 rounded-[3px]" />
          {copy.net}
        </span>
        <span className="flex items-center gap-1.5">
          <span aria-hidden className="bg-destructive inline-block size-2.5 rounded-[3px]" />
          {copy.returns}
        </span>
      </figcaption>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={points} margin={{ top: 8, right: 4, bottom: 4, left: 10 }} barGap={2} barCategoryGap="18%">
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
            width={48}
            tick={AXIS_TICK}
            tickFormatter={compact}
          />
          <Tooltip content={SalesTooltip} cursor={{ fill: "var(--paper)" }} />
          <Bar
            dataKey="net"
            fill={CHART_COLORS.current}
            maxBarSize={COLUMN.maxBarSize}
            radius={COLUMN.radius}
            isAnimationActive={motion}
            animationDuration={900}
            animationEasing="ease-out"
          />
          <Bar
            dataKey="returns"
            fill={CHART_COLORS.danger}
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
