<?php

declare(strict_types=1);

use App\Modules\Collections\Models\CashCollection;
use App\Modules\Expenses\Models\Expense;
use App\Modules\Orders\Models\OrderItem;
use App\Modules\Reports\Queries\SeasonReportQuery;
use App\Modules\Seasons\Models\Season;
use App\Modules\Tenancy\TenantContext;
use Carbon\CarbonImmutable;
use Illuminate\Database\Eloquent\ModelNotFoundException;

/*
| D114 e, now 2026-11-21 12:00 UTC (Cairo UTC+2). «موسم 2025» opens 2025-08-01, «موسم 2026» opens 2026-08-01, both
| without an end: 2025 covers up to 2026-07-31, 2026 runs on. Day 1..113 of 2026 = 2026-08-01..2026-11-21, so the
| like-for-like range of 2025 is 2025-08-01..2025-11-21. Every book costs 60.00.
|
| 2026: O1 A 10 × 100.00 on 08-10 (2 back for 200.00 on 11-01, 700.00 paid 08-11); O2 B 5 at 100.00 listed 120.00 on
|       11-20; O3 C 1 × 100.00 at 07-31 21:30 UTC = 08-01 00:30 Cairo (in). O4 A 1 × 100.00 at 07-31 20:30 UTC = 23:30
|       Cairo on 07-31 (out), 100.00 paid then (out). Rent 150.00 on 09-15.
|   gross 1,000 + 600 + 100 = 1,700.00; discounts 100.00; returns 200.00; net 1,400.00; average (1,700 − 100) ÷ 3 =
|   533.33; return rate 200 ÷ 1,700 = 11.76 %; cost (10 + 5 + 1 − 2) × 60 = 840.00; gross profit 560.00; net profit
|   560 − 150 = 410.00, margin 29.29 %; collected 700.00 of 1,400.00 = 50.00 %; customers A B C, new only C (A had O4,
|   B had O6 before 08-01).
| 2025: O5 A 4 × 100.00 on 2025-09-01 (in); O6 B 1 × 100.00 on 2025-12-01 = day 123 (out of the like-for-like range).
|   gross = net 400.00, cost 240.00, profit 160.00, margin 40.00 %, one customer, new.
*/

beforeEach(function (): void {
    $this->travelTo(CarbonImmutable::parse('2026-11-21 12:00:00', 'UTC'));
    app(TenantContext::class)->set($this->tenant);
    $book = $this->reportSku('BK-1');
    $a = $this->makeCustomer(['name' => 'عميل أ']);
    $b = $this->makeCustomer(['name' => 'عميل ب']);
    $c = $this->makeCustomer(['name' => 'عميل ج']);
    $o1 = $this->reportOrder([[$book, 10, '100.00']], '2026-08-10 10:00:00', $a);
    $this->reportOrder([[$book, 5, '100.00', 'list' => '120.00']], '2026-11-20 10:00:00', $b);
    $this->reportOrder([[$book, 1, '100.00']], '2026-07-31 21:30:00', $c);
    $o4 = $this->reportOrder([[$book, 1, '100.00']], '2026-07-31 20:30:00', $a);
    $this->reportOrder([[$book, 4, '100.00']], '2025-09-01 10:00:00', $a);
    $this->reportOrder([[$book, 1, '100.00']], '2025-12-01 10:00:00', $b);
    OrderItem::query()->update(['unit_cost' => '60.0000']);
    $this->reportReturn($o1, [[$o1->items()->sole(), 2, '200.00']], '2026-11-01 10:00:00');
    CashCollection::factory()->create(['order_id' => $o1->id, 'amount' => '700.00', 'collected_at' => '2026-08-11 10:00:00']);
    CashCollection::factory()->create(['order_id' => $o4->id, 'amount' => '100.00', 'collected_at' => '2026-07-31 20:45:00']);
    Expense::factory()->create(['spent_on' => '2026-09-15', 'amount' => '150.00', 'category' => 'rent']);
    $this->previous = Season::factory()->between('2025-08-01')->create(['name' => 'موسم 2025']);
    $this->season = Season::factory()->between('2026-08-01')->create(['name' => 'موسم 2026']);

    $this->report = fn (?Season $season = null): array => app(SeasonReportQuery::class)->get(($season ?? $this->season)->id, 'Africa/Cairo')['data'];
});

test('D114 e the season runs from its first day to today, 113 days', function (): void {
    expect(($this->report)())->toMatchArray([
        'season' => ['id' => $this->season->id, 'name' => 'موسم 2026', 'starts_on' => '2026-08-01', 'ends_on' => null, 'effective_ends_on' => null, 'status' => 'current', 'status_label' => 'الموسم الحالي'],
        'from' => '2026-08-01',
        'to' => '2026-11-21',
        'days' => 113,
    ]);
});

test('D114 e every figure of the season, worked out by hand', function (): void {
    expect(($this->report)()['current'])->toBe([
        'orders' => 3,
        'gross' => '1700.00',
        'discounts' => '100.00',
        'returns' => '200.00',
        'net' => '1400.00',
        'average_order' => '533.33',
        'return_rate' => '11.76',
        'cost_of_goods' => '840.00',
        'gross_profit' => '560.00',
        'expenses' => '150.00',
        'net_profit' => '410.00',
        'net_margin' => '29.29',
        'collected' => '700.00',
        'collection_rate' => '50.00',
        'customers' => 3,
        'new_customers' => 1,
    ]);
});

test('D114 e the previous season is compared over the same number of days from its start', function (): void {
    $previous = ($this->report)()['previous'];

    expect($previous['season'])->toBe(['id' => $this->previous->id, 'name' => 'موسم 2025'])
        ->and($previous['from'])->toBe('2025-08-01')
        ->and($previous['to'])->toBe('2025-11-21')
        ->and($previous['figures'])->toMatchArray([
            'orders' => 1, 'gross' => '400.00', 'net' => '400.00', 'return_rate' => '0.00', 'cost_of_goods' => '240.00',
            'gross_profit' => '160.00', 'net_profit' => '160.00', 'net_margin' => '40.00', 'collected' => '0.00', 'customers' => 1, 'new_customers' => 1,
        ]);
});

test('D114 a an ended open season covers up to the day before the next one', function (): void {
    $report = ($this->report)($this->previous);

    // 2025-08-01..2026-07-31: O5 400 + O6 100 + O4 100 (23:30 Cairo on 07-31); no season before it
    expect($report['season']['effective_ends_on'])->toBe('2026-07-31')
        ->and($report['season']['status'])->toBe('ended')
        ->and($report['to'])->toBe('2026-07-31')
        ->and($report['days'])->toBe(365)
        ->and($report['current']['net'])->toBe('600.00')
        ->and($report['previous'])->toBeNull();
});

test('D114 e the previous range never runs past the previous season\'s own end', function (): void {
    $this->previous->update(['ends_on' => '2025-08-31']);

    // day 113 would be 2025-11-21, the season ended 2025-08-31: O5 (09-01) falls outside
    expect(($this->report)()['previous'])->toMatchArray(['from' => '2025-08-01', 'to' => '2025-08-31'])
        ->and(($this->report)()['previous']['figures']['net'])->toBe('0.00');
});

test('D114 e a season that has not started has no days and nothing to compare', function (): void {
    $upcoming = Season::factory()->between('2027-08-01')->create();

    expect(($this->report)($upcoming))->toMatchArray([
        'from' => '2027-08-01', 'to' => '2027-08-01', 'days' => 0, 'weeks' => [], 'previous' => null, 'top_products' => [], 'top_customers' => [],
    ])->and(($this->report)($upcoming)['current'])->toMatchArray(['orders' => 0, 'net' => '0.00', 'average_order' => null, 'customers' => 0]);
});

test('D58 the weeks start on saturdays and add up to the net', function (): void {
    $weeks = ($this->report)()['weeks'];

    // 2026-08-01 is a Saturday; 113 days = 16 weeks and a day, the last week starting Saturday 2026-11-21
    expect($weeks)->toHaveCount(17)
        ->and($weeks[0])->toBe(['period_start' => '2026-08-01', 'net' => '100.00'])
        ->and($weeks[1])->toBe(['period_start' => '2026-08-08', 'net' => '1000.00'])
        ->and($weeks[16]['period_start'])->toBe('2026-11-21')
        ->and(array_reduce($weeks, fn (string $sum, array $week): string => bcadd($sum, $week['net'], 2), '0.00'))->toBe('1400.00');
});

test('the top products and customers are the season\'s, by net revenue', function (): void {
    $report = ($this->report)();

    // A: 1,000 − 200 = 800.00 on one order; B 500.00; C 100.00
    expect($report['top_products'])->toHaveCount(1)
        ->and($report['top_products'][0])->toMatchArray(['sku_code' => 'BK-1', 'quantity_base' => 16, 'revenue' => '1400.00', 'return_rate' => '12.50'])
        ->and(array_column(array_column($report['top_customers'], 'customer'), 'name'))->toBe(['عميل أ', 'عميل ب', 'عميل ج'])
        ->and($report['top_customers'][0])->toMatchArray(['orders' => 1, 'revenue' => '800.00']);
});

test('BR-T04 another tenant\'s season is not found', function (): void {
    $other = $this->otherTenant();
    $foreign = $this->inTenant(fn () => Season::factory()->create(), $other);

    app(SeasonReportQuery::class)->get($foreign->id, 'Africa/Cairo');
})->throws(ModelNotFoundException::class);
