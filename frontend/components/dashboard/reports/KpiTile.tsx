import { ArrowDownIcon, ArrowUpIcon } from "lucide-react";
import type { ReactNode } from "react";

import { ar } from "@/lib/copy/ar";
import { formatDelta } from "@/lib/dashboard/report-range";
import { cn } from "@/lib/utils";

const copy = ar.dashboard.reports;

type Props = {
  label: string;
  value: ReactNode;
  /** The change against the previous period in %, null when there is nothing to compare. */
  delta?: number | null;
  /** Whether a rise is good news (sales) or bad (returns, discounts); colours the change. */
  upIsGood?: boolean;
  hint?: ReactNode;
  testId?: string;
};

/**
 * A headline number of a report (D116 «KPI Tile»): a flat white panel with a Muted Ink label, the figure in Plex 600,
 * and the change against the previous period as a pill: an arrow and the signed percentage in Good or Danger on its
 * soft wash (a rise is bad for returns and discounts), Paper with Ink when flat; never colour alone.
 */
export function KpiTile({ label, value, delta = null, upIsGood = true, hint, testId }: Props) {
  const good = delta !== null && delta !== 0 && delta > 0 === upIsGood;
  const tone = delta === 0 ? "flat" : good ? "good" : "bad";
  const Icon = delta !== null && delta < 0 ? ArrowDownIcon : ArrowUpIcon;

  return (
    <div className="bg-card flex min-w-0 flex-col gap-1.5 rounded-[20px] px-4 py-4 md:px-5">
      <p className="text-muted-foreground text-xs font-medium">{label}</p>
      <p
        className="text-foreground text-[1.25rem] leading-tight font-semibold sm:text-[1.375rem] sm:whitespace-nowrap"
        data-testid={testId}
      >
        {value}
      </p>
      {delta !== null && (
        <p
          className="text-muted-foreground flex flex-wrap items-center gap-1.5 text-xs"
          data-tone={tone}
          data-testid={testId === undefined ? undefined : `${testId}-delta`}
        >
          <span
            className={cn(
              "inline-flex items-center gap-0.5 rounded-full px-2 py-0.5 font-semibold",
              tone === "flat"
                ? "bg-paper text-foreground"
                : tone === "good"
                  ? "bg-ok-soft text-ok"
                  : "bg-danger-soft text-destructive",
            )}
          >
            {delta !== 0 && <Icon aria-hidden className="size-3" />}
            <bdi>{formatDelta(delta)}</bdi>
          </span>{" "}
          {copy.vsPrevious}
        </p>
      )}
      {hint !== undefined && <div className="text-muted-foreground text-xs">{hint}</div>}
    </div>
  );
}
