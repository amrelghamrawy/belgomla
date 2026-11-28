"use client";

import { CalendarRangeIcon } from "lucide-react";
import Link from "next/link";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { NativeSelect } from "@/components/ui/native-select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import type { SeasonFigures, SeasonReport } from "@/lib/api/types";
import { ar } from "@/lib/copy/ar";
import type { ListQuery } from "@/lib/dashboard/list-query";
import { useCan } from "@/lib/dashboard/permissions";
import { deltaPercent } from "@/lib/dashboard/report-range";
import { defaultSeasonId, useSeasonReport, useSeasons } from "@/lib/dashboard/seasons";
import { formatDateTime, formatDay } from "@/lib/format/date";
import { formatMoney, formatPercent } from "@/lib/format/money";

import { Money } from "../common/Money";
import { EmptyBlock, ErrorBlock, LoadingBlock } from "../common/States";
import { SeasonStatusBadge } from "../seasons/SeasonStatusBadge";
import { KpiTile } from "./KpiTile";
import type { SetQuery } from "./ReportToolbar";
import { TrendChart } from "./SalesTrendChart";

const copy = ar.dashboard.reports;
const season = copy.season;

/**
 * D114 e «الموسم»: pick a season (the current one by default, kept in `?season_id=`), see its headline figures against
 * the season before over as many days, its weekly net beside that season's, and its top products and customers.
 */
export function SeasonTab({ query, setQuery }: { query: ListQuery; setQuery: SetQuery }) {
  const allowed = useCan();
  const seasons = useSeasons();
  const id = seasons.data === undefined ? null : defaultSeasonId(seasons.data, query.season_id);
  const report = useSeasonReport(id);
  const manage = allowed("settings.manage") && (
    <Button asChild variant="outline" size="sm">
      <Link href="/dashboard/seasons">
        <CalendarRangeIcon aria-hidden />
        {season.manage}
      </Link>
    </Button>
  );

  if (seasons.isError) {
    return <ErrorBlock error={seasons.error} onRetry={() => void seasons.refetch()} />;
  }

  if (seasons.isPending) {
    return <LoadingBlock rows={4} />;
  }

  if (seasons.data.length === 0) {
    return (
      <div className="flex flex-col items-start gap-3">
        <EmptyBlock>{season.none}</EmptyBlock>
        {manage}
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center gap-3">
        <NativeSelect
          aria-label={season.pick}
          value={id ?? ""}
          onChange={(event) => setQuery({ season_id: event.target.value })}
        >
          {seasons.data.map((item) => (
            <option key={item.id} value={item.id}>
              {item.name}
            </option>
          ))}
        </NativeSelect>
        {report.data !== undefined && (
          <>
            <SeasonStatusBadge status={report.data.season.status}>{report.data.season.status_label}</SeasonStatusBadge>
            <div className="text-muted-foreground flex min-w-0 flex-col text-xs leading-relaxed">
              <span>{copy.rangeLabel(formatDay(report.data.from), formatDay(report.data.to))}</span>
              <span data-testid="generated-at">{copy.generatedAt(formatDateTime(report.data.generated_at))}</span>
            </div>
          </>
        )}
        <div className="ms-auto">{manage}</div>
      </div>
      {report.isError && <ErrorBlock error={report.error} onRetry={() => void report.refetch()} />}
      {report.isPending && <LoadingBlock rows={6} />}
      {report.data !== undefined && <SeasonBody report={report.data} />}
    </div>
  );
}

function SeasonBody({ report }: { report: SeasonReport }) {
  if (report.days === 0) {
    return <EmptyBlock>{season.upcoming(formatDay(report.season.starts_on))}</EmptyBlock>;
  }

  const { current, previous } = report;

  return (
    <>
      <p className="text-muted-foreground text-sm" data-testid="season-comparison">
        {season.days(report.days)} ·{" "}
        {previous === null
          ? season.noPrevious
          : season.comparedTo(previous.season.name, formatDay(previous.from), formatDay(previous.to))}
      </p>
      <Kpis current={current} before={previous?.figures ?? null} />
      <Card className="min-w-0">
        <CardHeader>
          <CardTitle>{season.trendTitle}</CardTitle>
        </CardHeader>
        <CardContent>
          <TrendChart
            buckets={report.weeks}
            previous={previous?.weeks ?? []}
            label={copy.trendLabel(formatDay(report.from), formatDay(report.to))}
            currentLabel={season.thisSeason}
            previousLabel={previous?.season.name ?? season.previousSeason}
          />
        </CardContent>
      </Card>
      <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
        <TopProducts report={report} />
        <TopCustomers report={report} />
      </div>
    </>
  );
}

function Kpis({ current, before }: { current: SeasonFigures; before: SeasonFigures | null }) {
  const delta = (pick: (figures: SeasonFigures) => string | number | null) =>
    before === null ? null : deltaPercent(pick(current), pick(before));
  const percent = (value: string | null, text: (rate: string) => string) =>
    value === null ? undefined : text(formatPercent(value));

  return (
    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-4">
      <KpiTile
        label={season.net}
        value={<Money value={current.net} figure />}
        delta={delta((f) => f.net)}
        testId="season-net"
      />
      <KpiTile
        label={season.orders}
        value={current.orders}
        delta={delta((f) => f.orders)}
        hint={
          current.average_order === null ? undefined : `${season.averageOrder}: ${formatMoney(current.average_order)}`
        }
        testId="season-orders"
      />
      <KpiTile
        label={season.netProfit}
        value={current.net_profit === null ? season.unknown : <Money value={current.net_profit} figure />}
        delta={delta((f) => f.net_profit)}
        hint={percent(current.net_margin, season.margin)}
        testId="season-profit"
      />
      <KpiTile
        label={season.collected}
        value={<Money value={current.collected} figure />}
        delta={delta((f) => f.collected)}
        hint={percent(current.collection_rate, season.collectionRate)}
        testId="season-collected"
      />
      <KpiTile
        label={season.returns}
        value={<Money value={current.returns} figure />}
        delta={delta((f) => f.returns)}
        upIsGood={false}
        hint={percent(current.return_rate, season.returnRate)}
        testId="season-returns"
      />
      <KpiTile
        label={season.customers}
        value={current.customers}
        delta={delta((f) => f.customers)}
        hint={season.newCustomers(current.new_customers)}
        testId="season-customers"
      />
    </div>
  );
}

function TopProducts({ report }: { report: SeasonReport }) {
  return (
    <Card className="min-w-0">
      <CardHeader>
        <CardTitle>{season.topProducts}</CardTitle>
      </CardHeader>
      <CardContent className="overflow-x-auto">
        {report.top_products.length === 0 ? (
          <p className="text-muted-foreground text-sm">{season.nothingSold}</p>
        ) : (
          <Table data-testid="season-top-products">
            <TableHeader>
              <TableRow>
                <TableHead>{season.product}</TableHead>
                <TableHead>{season.units}</TableHead>
                <TableHead>{season.revenue}</TableHead>
                <TableHead>{season.returnRateColumn}</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {report.top_products.map((row) => (
                <TableRow key={row.sku_id}>
                  <TableCell>
                    <span className="font-medium">{row.product_name}</span>
                    {row.sku_name !== null && <span className="text-muted-foreground"> · {row.sku_name}</span>}
                    <bdi className="text-muted-foreground block text-xs">{row.sku_code}</bdi>
                  </TableCell>
                  <TableCell className="tabular-nums">{row.quantity_base}</TableCell>
                  <TableCell className="tabular-nums">{formatMoney(row.revenue)}</TableCell>
                  <TableCell className="tabular-nums">
                    {row.return_rate === null ? "—" : `${formatPercent(row.return_rate)}%`}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}
      </CardContent>
    </Card>
  );
}

function TopCustomers({ report }: { report: SeasonReport }) {
  return (
    <Card className="min-w-0">
      <CardHeader>
        <CardTitle>{season.topCustomers}</CardTitle>
      </CardHeader>
      <CardContent className="overflow-x-auto">
        {report.top_customers.length === 0 ? (
          <p className="text-muted-foreground text-sm">{season.nothingSold}</p>
        ) : (
          <Table data-testid="season-top-customers">
            <TableHeader>
              <TableRow>
                <TableHead>{season.customer}</TableHead>
                <TableHead>{season.ordersColumn}</TableHead>
                <TableHead>{season.revenue}</TableHead>
                <TableHead>{season.outstanding}</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {report.top_customers.map((row) => (
                <TableRow key={row.customer.id}>
                  <TableCell>
                    <Link href={`/dashboard/customers/${row.customer.id}`} className="font-medium hover:underline">
                      {row.customer.name}
                    </Link>
                  </TableCell>
                  <TableCell className="tabular-nums">{row.orders}</TableCell>
                  <TableCell className="tabular-nums">{formatMoney(row.revenue)}</TableCell>
                  <TableCell className="tabular-nums">{formatMoney(row.outstanding)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}
      </CardContent>
    </Card>
  );
}
