import { ChevronDownIcon } from "lucide-react";
import type { ReactNode } from "react";

/**
 * D104: a long table folded under its chart or summary: the chart answers at a glance, the rows stay one click away
 * (and in the DOM, for screen readers and tests). Native <details>, so it works without script. D116: the summary in
 * Ink at 600 with a chevron that turns on open, washing to Paper under the pointer.
 */
export function DetailsBlock({ summary, children }: { summary: ReactNode; children: ReactNode }) {
  return (
    <details className="group">
      <summary className="text-foreground hover:bg-paper focus-visible:ring-ring inline-flex cursor-pointer list-none items-center gap-1.5 rounded-xl px-3 py-2 text-sm font-semibold transition-colors outline-none focus-visible:ring-2 [&::-webkit-details-marker]:hidden">
        <ChevronDownIcon aria-hidden className="size-4 transition-transform group-open:rotate-180" />
        {summary}
      </summary>
      <div className="pt-3">{children}</div>
    </details>
  );
}
