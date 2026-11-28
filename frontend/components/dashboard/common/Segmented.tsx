import type { ReactNode } from "react";

import { cn } from "@/lib/utils";

export type SegmentOption<T extends string> = { value: T; label: ReactNode; disabled?: boolean };

type Props<T extends string> = {
  /** Names the group for screen readers («الفترة», «طريقة التسعير»). */
  label: string;
  options: readonly SegmentOption<T>[];
  /** The chosen option; none is pressed when it matches no option (a custom range). */
  value: T | null | undefined;
  onChange: (value: T) => void;
  className?: string;
};

/**
 * D116: the segmented control, for period presets and view or mode toggles (page tabs wear the same look through
 * `.dash-theme`): a white pill bar of 34px pills, idle ones Muted Ink washing to Paper, the chosen one solid Ink.
 * Ink selects, so no pill is ever orange. Each pill is a toggle button (`aria-pressed`) in a labelled group.
 */
export function Segmented<T extends string>({ label, options, value, onChange, className }: Props<T>) {
  return (
    <div role="group" aria-label={label} data-slot="segmented" className={className}>
      {options.map((option) => (
        <button
          key={option.value}
          type="button"
          data-slot="segment"
          aria-pressed={option.value === value}
          disabled={option.disabled}
          onClick={() => onChange(option.value)}
          className={cn(
            "inline-flex items-center justify-center gap-1.5 text-sm whitespace-nowrap outline-none",
            "focus-visible:outline-ring focus-visible:outline-2 focus-visible:outline-offset-2",
            "disabled:pointer-events-none disabled:opacity-50",
          )}
        >
          {option.label}
        </button>
      ))}
    </div>
  );
}
