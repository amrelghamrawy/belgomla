import { BanIcon, CheckIcon, CircleIcon, ContrastIcon, TruckIcon } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import type { CollectionStatus, OrderStatus, PreorderState } from "@/lib/api/types";
import { ar } from "@/lib/copy/ar";
import { expiryLeft, useMinuteClock } from "@/lib/dashboard/order-expiry";
import { cn } from "@/lib/utils";

import { Hint } from "../common/Hint";
import { DotIcon, StateBadge, type StateTone } from "../common/StateBadge";

type Look = { tone: StateTone; icon: typeof CheckIcon | typeof DotIcon };

/**
 * D116: a new order is the one state in the brand orange (it waits for the merchant); confirmed and preparing are
 * neutral, out for delivery solid Ink (the state in motion), delivered green, cancelled red. The icon follows the
 * order along: a dot, an empty circle, a half-filled one, a truck, a check; a ban when it stops.
 */
const ORDER_LOOKS: Record<OrderStatus, Look> = {
  pending: { tone: "new", icon: DotIcon },
  confirmed: { tone: "neutral", icon: CircleIcon },
  preparing: { tone: "neutral", icon: ContrastIcon },
  out_for_delivery: { tone: "moving", icon: TruckIcon },
  delivered: { tone: "good", icon: CheckIcon },
  cancelled: { tone: "danger", icon: BanIcon },
};

/** D116: collection state, red unpaid, amber partly collected, green collected; the circle fills as the money comes in. */
const COLLECTION_LOOKS: Record<CollectionStatus, Look> = {
  unpaid: { tone: "danger", icon: CircleIcon },
  partially_collected: { tone: "warning", icon: ContrastIcon },
  collected: { tone: "good", icon: CheckIcon },
};

export function OrderStatusBadge({ status }: { status: OrderStatus }) {
  const look = ORDER_LOOKS[status];

  return (
    <StateBadge tone={look.tone} icon={look.icon} data-testid="order-status">
      {ar.orders.statuses[status]}
    </StateBadge>
  );
}

/** BR-C04: collection status is separate from order status. */
export function CollectionStatusBadge({ status }: { status: CollectionStatus }) {
  const look = COLLECTION_LOOKS[status];

  return (
    <StateBadge tone={look.tone} icon={look.icon} data-testid="collection-status">
      {ar.dashboard.collectionStatuses[status]}
    </StateBadge>
  );
}

/** D81: how long a pending order has before it cancels itself, ticking every minute. */
export function ExpiryBadge({ expiresAt }: { expiresAt: string }) {
  const left = expiryLeft(expiresAt, useMinuteClock());

  return (
    <Hint text={ar.dashboard.orders.expiryHint}>
      <Badge variant="outline" className="border-destructive text-destructive" tabIndex={0} data-testid="expiry">
        {ar.dashboard.orders.expiresIn(left.hours, left.minutes)}
      </Badge>
    </Hint>
  );
}

/** BR-O11: the order was placed from the dashboard on the customer's behalf. */
export function PlacedByMerchantBadge() {
  return (
    <Hint text={ar.dashboard.orders.placedByMerchantHint}>
      <Badge variant="outline" className="border-field-line text-foreground" tabIndex={0} data-testid="placed-by-merchant">
        {ar.dashboard.orders.placedByMerchant}
      </Badge>
    </Hint>
  );
}

export function StaleBadge() {
  return (
    <Hint text={ar.dashboard.orders.staleHint}>
      <Badge variant="outline" className="bg-warn-soft text-warn border-transparent" tabIndex={0}>
        {ar.dashboard.orders.stale}
      </Badge>
    </Hint>
  );
}

/** BR-O14, D88: a pre-order, with where it stands (open, converted, cancelled), instead of a status. */
export function PreorderBadge({ state }: { state: PreorderState }) {
  return (
    <Hint text={ar.dashboard.orders.preorderHint}>
      <Badge
        variant="outline"
        className={cn(
          "border-foreground text-foreground",
          state === "cancelled" && "border-field-line text-muted-foreground",
        )}
        tabIndex={0}
        data-testid="preorder-badge"
      >
        {ar.dashboard.orders.preorder} · {ar.dashboard.orders.preorderStates[state]}
      </Badge>
    </Hint>
  );
}
