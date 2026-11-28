import type { ComponentProps, ComponentType } from "react";

import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

/**
 * D116 (DESIGN.md «State»): the tones a state can wear, each a soft wash with an ink of the same hue (all at 4.5:1 or
 * more on their wash). `new` is the brand orange on purpose: the one state that asks for the merchant's action.
 */
export type StateTone = "new" | "neutral" | "moving" | "good" | "warning" | "danger" | "done";

const TONES: Record<StateTone, string> = {
  new: "bg-nuqta-soft text-nuqta-ink",
  neutral: "bg-paper text-foreground shadow-[inset_0_0_0_1px_var(--hairline)]",
  moving: "bg-foreground text-paper",
  good: "bg-ok-soft text-ok",
  warning: "bg-warn-soft text-warn",
  danger: "bg-danger-soft text-destructive",
  done: "bg-done-soft text-muted-foreground",
};

type Icon = ComponentType<{ className?: string; "aria-hidden"?: boolean }>;

/** A small filled dot, the «جديد» state's icon. */
export function DotIcon({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 12 12" className={className} aria-hidden>
      <circle cx="6" cy="6" r="3.5" fill="currentColor" />
    </svg>
  );
}

type Props = Omit<ComponentProps<typeof Badge>, "variant"> & { tone: StateTone; icon: Icon };

/** «Status Is a Word»: a 24px pill with its icon and its word on the tone's wash, never colour alone. */
export function StateBadge({ tone, icon: Glyph, className, children, ...props }: Props) {
  return (
    <Badge variant="outline" data-tone={tone} className={cn("border-transparent", TONES[tone], className)} {...props}>
      <Glyph aria-hidden />
      {children}
    </Badge>
  );
}
