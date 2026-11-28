import { CalendarCheckIcon, CalendarClockIcon, CalendarXIcon } from "lucide-react";
import type { ComponentProps } from "react";

import type { Season } from "@/lib/api/types";

import { StateBadge, type StateTone } from "../common/StateBadge";

/** D116: the current season in green, an upcoming one neutral, an ended one receding. */
const LOOKS: Record<Season["status"], { tone: StateTone; icon: typeof CalendarCheckIcon }> = {
  upcoming: { tone: "neutral", icon: CalendarClockIcon },
  current: { tone: "good", icon: CalendarCheckIcon },
  ended: { tone: "done", icon: CalendarXIcon },
};

/** A season's state (D114) as a pill; the caller passes the word (the settings' copy or the report's label). */
export function SeasonStatusBadge({
  status,
  ...props
}: { status: Season["status"] } & Omit<ComponentProps<typeof StateBadge>, "tone" | "icon">) {
  return <StateBadge {...LOOKS[status]} {...props} />;
}
