<?php

declare(strict_types=1);

namespace App\Modules\Reports\Queries;

use App\Modules\Reports\Data\ReportFiltersData;
use App\Modules\Reports\Enums\CustomerView;
use App\Modules\Reports\Enums\ProductSort;
use App\Modules\Reports\Enums\ReportName;
use App\Modules\Reports\Enums\SalesGrouping;
use App\Modules\Reports\Http\Requests\ReportFiltersRequest;
use App\Modules\Reports\Services\ReportCache;
use App\Modules\Seasons\Enums\SeasonStatus;
use App\Modules\Seasons\Queries\SeasonsQuery;
use App\Support\BusinessCalendar;
use App\Support\Money;
use Carbon\CarbonImmutable;
use Illuminate\Database\Query\Builder as QueryBuilder;

/**
 * GET /api/dashboard/reports/season/{season} (D114 e): one season, from its first day to its last (its own end, the
 * day before the next season for an open one) or to today while it runs (Cairo days, D60). No figure has a second
 * formula: the sales are the sales analytics' (D94: delivered by `delivered_at`, returns by `returned_at`, BR-R05), the
 * profit the profit and loss's (D98, D100), the collections the collections report's.
 *
 * - `current`: orders, gross, discounts, returns, net, average order, return rate (returns ÷ gross, %), cost of goods,
 *   gross profit, expenses, net profit and margin, net collected and collection rate, the customers who got a delivery
 *   in the season and how many of them got their first delivery ever in it; `weeks`: the net per Saturday week (D58).
 * - `previous`: the season before it, over as many days from its start as this one has run (like for like: day 40
 *   against day 40), never past its own last day; null when there is none or this one has not started.
 * - `top_products` / `top_customers`: the first 10 of the products and customers reports over the season.
 *
 * A season that has not started yet has no days: every figure is zero and `previous` is null. Cached (D94).
 *
 * @phpstan-import-type SeasonPeriod from SeasonsQuery
 *
 * @phpstan-type Figures array{orders: int, gross: string, discounts: string, returns: string, net: string, average_order: string|null, return_rate: string|null, cost_of_goods: string, gross_profit: string|null, expenses: string, net_profit: string|null, net_margin: string|null, collected: string, collection_rate: string|null, customers: int, new_customers: int}
 * @phpstan-type Week array{period_start: string, net: string}
 * @phpstan-type TopProduct array{sku_id: int, product_id: int, product_name: string, sku_code: string, sku_name: string|null, quantity_base: int, revenue: string, return_rate: string|null}
 * @phpstan-type TopCustomer array{customer: array{id: int, name: string, phone: string}, orders: int, revenue: string, outstanding: string}
 * @phpstan-type Previous array{season: array{id: int, name: string}, from: string, to: string, figures: Figures, weeks: list<Week>}
 * @phpstan-type SeasonReport array{season: array{id: int, name: string, starts_on: string, ends_on: string|null, effective_ends_on: string|null, status: string, status_label: string}, from: string, to: string, days: int, current: Figures, weeks: list<Week>, previous: Previous|null, top_products: list<TopProduct>, top_customers: list<TopCustomer>}
 */
final readonly class SeasonReportQuery
{
    public const int TOP = 10;

    public function __construct(
        private SeasonsQuery $seasons,
        private SalesAnalyticsQuery $sales,
        private ProfitAndLossQuery $profitAndLoss,
        private CollectionsReportQuery $collections,
        private ProductPerformanceQuery $products,
        private CustomerPatternsQuery $customers,
        private SalesFactsQuery $facts,
        private ReportCache $cache,
    ) {}

    /**
     * @return array{generated_at: string, data: SeasonReport}
     */
    public function get(int $seasonId, string $timezone): array
    {
        $season = $this->seasons->period($seasonId);
        $previous = $this->seasons->before($season['starts_on']);
        $today = BusinessCalendar::today($timezone);

        // The key carries both seasons' days, so editing a season is seen at once; the figures still keep the TTL (D94).
        return $this->cache->remember(
            ReportName::Season,
            ['season' => $season, 'previous' => $previous, 'today' => $today, 'timezone' => $timezone],
            fn (): array => $this->compute($season, $previous, $today, $timezone),
        );
    }

    /**
     * @param  SeasonPeriod  $season
     * @param  SeasonPeriod|null  $previous
     * @return SeasonReport
     */
    private function compute(array $season, ?array $previous, string $today, string $timezone): array
    {
        $status = SeasonStatus::of($season['starts_on'], $season['effective_ends_on'], $today);
        $from = $season['starts_on'];
        $days = $status === SeasonStatus::Upcoming ? 0 : $this->daysBetween($from, min($season['effective_ends_on'] ?? $today, $today));
        $to = $days === 0 ? $from : $this->addDays($from, $days - 1);
        $filters = new ReportFiltersData($from, $to, SalesGrouping::Week, null, null, $timezone);
        $started = $days > 0;

        return [
            'season' => [...$season, 'status' => $status->value, 'status_label' => $status->label()],
            'from' => $from,
            'to' => $to,
            'days' => $days,
            'current' => $started ? $this->figures($filters) : $this->zero(),
            'weeks' => $started ? $this->weeks($filters) : [],
            'previous' => $started && $previous !== null ? $this->previous($previous, $days, $timezone) : null,
            'top_products' => $started ? $this->topProducts($filters) : [],
            'top_customers' => $started ? $this->topCustomers($filters) : [],
        ];
    }

    /**
     * Day 1 to day `$days` of the season before, cut at its last day (it always has one: this season follows it).
     *
     * @param  SeasonPeriod  $previous
     * @return Previous
     */
    private function previous(array $previous, int $days, string $timezone): array
    {
        $from = $previous['starts_on'];
        $to = min($this->addDays($from, $days - 1), $previous['effective_ends_on'] ?? $from);
        $filters = new ReportFiltersData($from, $to, SalesGrouping::Week, null, null, $timezone);

        return [
            'season' => ['id' => $previous['id'], 'name' => $previous['name']],
            'from' => $from,
            'to' => $to,
            'figures' => $this->figures($filters),
            'weeks' => $this->weeks($filters),
        ];
    }

    /**
     * @return Figures
     */
    private function figures(ReportFiltersData $filters): array
    {
        $sales = $this->sales->period($filters, $filters->from, $filters->to)['totals'];
        $money = $this->profitAndLoss->figures($filters, $filters->from, $filters->to);
        $collected = $this->collections->get($filters)['data']['totals'];
        [$customers, $newCustomers] = $this->customerCounts($filters);

        return [
            'orders' => $sales['orders'],
            'gross' => $sales['gross'],
            'discounts' => $sales['discounts'],
            'returns' => $sales['returns'],
            'net' => $sales['net'],
            'average_order' => $sales['average_order'],
            'return_rate' => Money::percentOf($sales['returns'], $sales['gross']),
            'cost_of_goods' => $money['cost_of_goods'],
            'gross_profit' => $money['gross_profit'],
            'expenses' => $money['expenses'],
            'net_profit' => $money['net_profit'],
            'net_margin' => $money['net_margin'],
            'collected' => $collected['net'],
            'collection_rate' => $collected['collection_rate'],
            'customers' => $customers,
            'new_customers' => $newCustomers,
        ];
    }

    /**
     * The customers with a delivery in the range, and those of them with none before it.
     *
     * @return array{0: int, 1: int}
     */
    private function customerCounts(ReportFiltersData $filters): array
    {
        $start = BusinessCalendar::dayStart($filters->from, $filters->timezone);
        $lines = $this->facts->lines($start, BusinessCalendar::dayEnd($filters->to, $filters->timezone));
        $before = $this->facts->lines(BusinessCalendar::dayStart(ReportFiltersRequest::EARLIEST, 'UTC'), $start->subMicrosecond());
        $active = $lines->newQuery()->fromSub($lines, 'f');

        $customers = (clone $active)->distinct()->count('f.customer_id');
        $new = $active
            ->whereNotExists(fn (QueryBuilder $query): QueryBuilder => $query->fromSub($before, 'p')->whereColumn('p.customer_id', 'f.customer_id')->selectRaw('1'))
            ->distinct()
            ->count('f.customer_id');

        return [$customers, $new];
    }

    /**
     * @return list<Week>
     */
    private function weeks(ReportFiltersData $filters): array
    {
        return array_map(
            fn (array $bucket): array => ['period_start' => $bucket['period_start'], 'net' => $bucket['net']],
            $this->sales->period($filters, $filters->from, $filters->to)['buckets'],
        );
    }

    /**
     * @return list<TopProduct>
     */
    private function topProducts(ReportFiltersData $filters): array
    {
        $rows = [];

        foreach ($this->products->paginate($filters, ProductSort::Revenue, 1, self::TOP)['page']->items() as $row) {
            $rows[] = [
                'sku_id' => $row['sku_id'],
                'product_id' => $row['product_id'],
                'product_name' => $row['product_name'],
                'sku_code' => $row['sku_code'],
                'sku_name' => $row['sku_name'],
                'quantity_base' => $row['quantity_base'],
                'revenue' => $row['revenue'],
                'return_rate' => $row['return_rate'],
            ];
        }

        return $rows;
    }

    /**
     * @return list<TopCustomer>
     */
    private function topCustomers(ReportFiltersData $filters): array
    {
        $rows = [];

        foreach ($this->customers->paginate($filters, CustomerView::Top, config()->integer('reports.dormant_days'), 1, self::TOP)['page']->items() as $row) {
            $rows[] = ['customer' => $row['customer'], 'orders' => $row['orders'], 'revenue' => $row['revenue'], 'outstanding' => $row['outstanding']];
        }

        return $rows;
    }

    /**
     * @return Figures
     */
    private function zero(): array
    {
        return [
            'orders' => 0, 'gross' => '0.00', 'discounts' => '0.00', 'returns' => '0.00', 'net' => '0.00', 'average_order' => null,
            'return_rate' => null, 'cost_of_goods' => '0.00', 'gross_profit' => null, 'expenses' => '0.00', 'net_profit' => null,
            'net_margin' => null, 'collected' => '0.00', 'collection_rate' => null, 'customers' => 0, 'new_customers' => 0,
        ];
    }

    /** Days from `$from` to `$to`, both counted. */
    private function daysBetween(string $from, string $to): int
    {
        return (int) $this->day($from)->diffInDays($this->day($to)) + 1;
    }

    private function addDays(string $day, int $days): string
    {
        return $this->day($day)->addDays($days)->toDateString();
    }

    private function day(string $day): CarbonImmutable
    {
        return CarbonImmutable::createFromFormat('!Y-m-d', $day, 'UTC') ?: CarbonImmutable::now('UTC')->startOfDay();
    }
}
