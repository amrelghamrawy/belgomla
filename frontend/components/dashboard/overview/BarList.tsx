import Link from "next/link";
import type { CSSProperties } from "react";

import { cn } from "@/lib/utils";

export type BarItem = {
  key: string;
  label: string;
  value: number;
  /** The value as shown next to the bar (formatted money, a count). */
  display: string;
  /** The list behind the row; without one the row is a plain bar (a report breakdown). */
  href?: string;
  /** An item that is not part of the story (cancelled orders): never the leading bar. */
  muted?: boolean;
};

/** An item's part of the whole list, one decimal: «42.5%» (Western digits, D39); empty when the list sums to zero. */
export function shareOf(value: number, total: number): string {
  return total > 0 ? `${Number(((value / total) * 100).toFixed(1))}%` : "";
}

/**
 * D116 «BarList»: a ranked list as bars on one scale from zero. Each row has its name, its value (600, tabular) and,
 * with `share`, its part of the whole in Muted Ink; then an 8px round bar on a Paper track. The leading bar (the
 * largest) is the nuqta, the rest context beige; text never wears a bar's colour. Bars grow from the start edge on
 * the page's first paint, and every row with a list behind it is a link that washes Row Hover.
 */
export function BarList({
  items,
  label,
  testId,
  share = false,
}: {
  items: BarItem[];
  label: string;
  testId?: string;
  share?: boolean;
}) {
  const max = Math.max(...items.map((item) => item.value), 0);
  const total = items.reduce((sum, item) => sum + item.value, 0);
  // The leading bar is the largest of the items in the story; a muted item may be longer but never leads.
  const top = Math.max(...items.filter((item) => !item.muted).map((item) => item.value), 0);
  const lead = top > 0 ? items.findIndex((item) => !item.muted && item.value === top) : -1;

  return (
    <ul aria-label={label} className="flex flex-col gap-1" data-testid={testId}>
      {items.map((item, index) => {
        const row = (
          <Row
            item={item}
            max={max}
            index={index}
            leading={index === lead}
            share={share ? shareOf(item.value, total) : undefined}
          />
        );

        return (
          <li key={item.key}>
            {item.href === undefined ? (
              <div
                data-testid={testId === undefined ? undefined : `${testId}-${item.key}`}
                className="flex flex-col gap-1.5 px-2 py-1.5"
              >
                {row}
              </div>
            ) : (
              <Link
                href={item.href}
                data-testid={testId === undefined ? undefined : `${testId}-${item.key}`}
                className="hover:bg-row-hover focus-visible:ring-ring flex flex-col gap-1.5 rounded-xl px-2 py-1.5 transition-colors outline-none focus-visible:ring-2"
              >
                {row}
              </Link>
            )}
          </li>
        );
      })}
    </ul>
  );
}

type RowProps = { item: BarItem; max: number; index: number; leading: boolean; share: string | undefined };

function Row({ item, max, index, leading, share }: RowProps) {
  const width = max === 0 ? 0 : Math.max((item.value / max) * 100, item.value > 0 ? 2 : 0);

  return (
    <>
      <span className="flex items-baseline gap-3 text-sm">
        <span className="min-w-0 flex-1 truncate">{item.label}</span>
        <span className="font-semibold whitespace-nowrap tabular-nums">{item.display}</span>
        {share !== undefined && (
          <span className="text-muted-foreground min-w-11 text-end text-xs tabular-nums">{share}</span>
        )}
      </span>
      <span className="bg-paper block h-2 overflow-hidden rounded-full" aria-hidden>
        <span
          data-grow
          data-leading={leading || undefined}
          className={cn("block h-full rounded-full", leading ? "bg-nuqta" : "bg-context")}
          style={{ width: `${width}%`, "--grow-index": index } as CSSProperties}
        />
      </span>
    </>
  );
}
