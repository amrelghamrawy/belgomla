import { BanIcon, CheckIcon, ClockIcon, MailIcon } from "lucide-react";

import type { CustomerStatus, InviteResult } from "@/lib/api/types";
import { ar } from "@/lib/copy/ar";
import { formatDateTime } from "@/lib/format/date";

import { StateBadge, type StateTone } from "../common/StateBadge";

/** D116: an active customer in green, an invitation neutral, one waiting for approval or its code amber, a block red. */
const LOOKS: Record<CustomerStatus, { tone: StateTone; icon: typeof CheckIcon }> = {
  active: { tone: "good", icon: CheckIcon },
  invited: { tone: "neutral", icon: MailIcon },
  pending_approval: { tone: "warning", icon: ClockIcon },
  pending_verification: { tone: "warning", icon: ClockIcon },
  blocked: { tone: "danger", icon: BanIcon },
};

export function CustomerStatusBadge({ status }: { status: CustomerStatus }) {
  const look = LOOKS[status];

  return (
    <StateBadge tone={look.tone} icon={look.icon}>
      {ar.dashboard.customerStatuses[status]}
    </StateBadge>
  );
}

/** "Sent via WhatsApp, valid until …": the channel the invitation actually went out on (BR-CU07). */
export function inviteMessage(sent: InviteResult): string {
  const copy = ar.dashboard.customers;

  return copy.invited(copy.channels[sent.sent_via] ?? sent.sent_via, formatDateTime(sent.expires_at));
}
