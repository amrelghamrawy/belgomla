"use client";

import { PlusIcon } from "lucide-react";
import Link from "next/link";
import { type FormEvent, useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { NativeSelect } from "@/components/ui/native-select";
import { Switch } from "@/components/ui/switch";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import type { CollectionStatus, OrderKind, OrderStatus } from "@/lib/api/types";
import { ar } from "@/lib/copy/ar";
import { activeFilters, hasFilters } from "@/lib/dashboard/list-query";
import { ORDER_LIST_KEYS, useOrders } from "@/lib/dashboard/orders";
import { useCan } from "@/lib/dashboard/permissions";
import { useListQuery } from "@/lib/dashboard/use-list-query";
import { formatDateTime } from "@/lib/format/date";
import { formatMoney } from "@/lib/format/money";
import { cn } from "@/lib/utils";

import { CustomerPicker } from "../common/CustomerPicker";
import { FilterPanel } from "../common/FilterPanel";
import { Pager } from "../common/Pager";
import { EmptyBlock, ErrorBlock, LoadingBlock, PageHeader } from "../common/States";
import {
  CollectionStatusBadge,
  ExpiryBadge,
  OrderStatusBadge,
  PlacedByMerchantBadge,
  PreorderBadge,
  StaleBadge,
} from "./OrderBadges";

const copy = ar.dashboard.orders;
const STATUSES: OrderStatus[] = ["pending", "confirmed", "preparing", "out_for_delivery", "delivered", "cancelled"];
const COLLECTIONS: CollectionStatus[] = ["unpaid", "partially_collected", "collected"];
const KINDS: OrderKind[] = ["order", "preorder"];

/**
 * Orders with status tabs, collection status, the stale badge (D10) and filters, all in the URL. Pre-orders (BR-O14)
 * are marked and can be kept apart with the kind filter.
 */
export function OrdersPage() {
  const [query, setQuery] = useListQuery(ORDER_LIST_KEYS);
  const orders = useOrders(query);
  const [q, setQ] = useState(query.q ?? "");
  const allowed = useCan();

  const search = (event: FormEvent) => {
    event.preventDefault();
    setQuery({ q: q.trim() });
  };

  return (
    <>
      <PageHeader
        title={copy.title}
        actions={
          allowed("orders.create") ? (
            <Button asChild>
              <Link href="/dashboard/orders/new">
                <PlusIcon />
                {copy.newOrder}
              </Link>
            </Button>
          ) : undefined
        }
      />
      {/* D116: the statuses as a segmented bar; the open one is solid Ink. On a phone the bar scrolls, the page does not. */}
      <nav aria-label={copy.status} data-slot="segmented" className="self-start">
        {[undefined, ...STATUSES].map((status) => {
          const active = query.status === status;

          return (
            <button
              key={status ?? "all"}
              type="button"
              data-slot="segment"
              aria-current={active ? "page" : undefined}
              className="focus-visible:outline-ring text-sm whitespace-nowrap outline-none focus-visible:outline-2 focus-visible:outline-offset-2"
              onClick={() => setQuery({ status: status ?? null })}
            >
              {status === undefined ? copy.all : ar.orders.statuses[status]}
            </button>
          );
        })}
      </nav>
      <FilterPanel
        active={activeFilters(query, ["collection_status", "from", "to", "sort", "stale", "kind"])}
        onClear={
          hasFilters(query)
            ? () => {
                setQ("");
                setQuery(Object.fromEntries(Object.keys(query).map((key) => [key, null])));
              }
            : undefined
        }
        leading={
          <>
            <form onSubmit={search} role="search" className="flex gap-2">
              <Input
                aria-label={ar.dashboard.list.search}
                placeholder={copy.number}
                value={q}
                onChange={(event) => setQ(event.target.value)}
                className="w-40"
              />
              <Button type="submit" variant="outline">
                {ar.dashboard.list.search}
              </Button>
            </form>
            <CustomerPicker value={query.customer_id} onChange={(id) => setQuery({ customer_id: id })} />
          </>
        }
      >
        <NativeSelect
          aria-label={copy.kind}
          value={query.kind ?? ""}
          onChange={(event) => setQuery({ kind: event.target.value })}
        >
          <option value="">{copy.allKinds}</option>
          {KINDS.map((kind) => (
            <option key={kind} value={kind}>
              {copy.kinds[kind]}
            </option>
          ))}
        </NativeSelect>
        <NativeSelect
          aria-label={copy.collection}
          value={query.collection_status ?? ""}
          onChange={(event) => setQuery({ collection_status: event.target.value })}
        >
          <option value="">{copy.allCollections}</option>
          {COLLECTIONS.map((status) => (
            <option key={status} value={status}>
              {ar.dashboard.collectionStatuses[status]}
            </option>
          ))}
        </NativeSelect>
        <label className="flex flex-col gap-1 text-xs">
          {ar.dashboard.list.from}
          <Input type="date" value={query.from ?? ""} onChange={(event) => setQuery({ from: event.target.value })} />
        </label>
        <label className="flex flex-col gap-1 text-xs">
          {ar.dashboard.list.to}
          <Input type="date" value={query.to ?? ""} onChange={(event) => setQuery({ to: event.target.value })} />
        </label>
        <NativeSelect
          aria-label={copy.sort}
          value={query.sort ?? "-placed_at"}
          onChange={(event) => setQuery({ sort: event.target.value === "-placed_at" ? null : event.target.value })}
        >
          {Object.entries(copy.sorts).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </NativeSelect>
        <div className="flex h-10 items-center gap-2">
          <Switch
            id="orders-stale"
            checked={query.stale === "1"}
            onCheckedChange={(checked) => setQuery({ stale: checked ? "1" : null })}
          />
          <Label htmlFor="orders-stale">{copy.staleOnly}</Label>
        </div>
      </FilterPanel>
      {orders.isError && <ErrorBlock error={orders.error} onRetry={() => void orders.refetch()} />}
      {orders.isPending && <LoadingBlock />}
      {orders.data?.data.length === 0 && <EmptyBlock>{copy.empty}</EmptyBlock>}
      {orders.data !== undefined && orders.data.data.length > 0 && (
        <div className="overflow-x-auto rounded-md border">
          <Table stack>
            <TableHeader>
              <TableRow>
                <TableHead>{copy.number}</TableHead>
                <TableHead>{copy.customer}</TableHead>
                <TableHead>{copy.placedAt}</TableHead>
                <TableHead>{copy.status}</TableHead>
                <TableHead>{copy.collection}</TableHead>
                <TableHead>{copy.total}</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {orders.data.data.map((order) => (
                <TableRow
                  key={order.number}
                  data-testid={`order-${order.number}`}
                  className={cn(order.is_stale && "bg-warn-soft/60")}
                >
                  <TableCell className="font-medium">
                    <Link href={`/dashboard/orders/${order.number}`} className="hover:underline">
                      <bdi className="text-foreground font-semibold tabular-nums">#{order.number}</bdi>
                    </Link>
                  </TableCell>
                  <TableCell>{order.customer?.name ?? order.delivery.name}</TableCell>
                  <TableCell className="whitespace-nowrap">{formatDateTime(order.placed_at)}</TableCell>
                  <TableCell className="whitespace-nowrap">
                    <span className="flex items-center gap-1">
                      {order.preorder_state === null ? (
                        <OrderStatusBadge status={order.status} />
                      ) : (
                        <PreorderBadge state={order.preorder_state} />
                      )}
                      {order.is_stale && <StaleBadge />}
                      {order.expires_at !== null && <ExpiryBadge expiresAt={order.expires_at} />}
                      {order.placed_by === "tenant_user" && <PlacedByMerchantBadge />}
                    </span>
                  </TableCell>
                  <TableCell>
                    <CollectionStatusBadge status={order.collection_status} />
                  </TableCell>
                  <TableCell className="whitespace-nowrap">{formatMoney(order.order_total)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      )}
      <Pager meta={orders.data?.meta} onPage={(page) => setQuery({ page })} />
    </>
  );
}
