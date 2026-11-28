<?php

declare(strict_types=1);

use App\Modules\Seasons\Models\Season;
use Carbon\CarbonImmutable;

beforeEach(function (): void {
    $this->travelTo(CarbonImmutable::parse('2026-10-10 12:00:00', 'UTC'));
    $this->actingAsOwner();
});

test('D114 e the season report carries the season, its days, its age, figures, weeks and tops', function (): void {
    $book = $this->reportSku('BK-1');
    $this->reportOrder([[$book, 3, '100.00']], '2026-10-09 10:00:00');
    $season = $this->inTenant(fn () => Season::factory()->between('2026-10-01')->create(['name' => 'أكتوبر']));

    $this->tenantJson('GET', "/api/dashboard/reports/season/{$season->id}")
        ->assertOk()
        ->assertExactJsonStructure(['data' => ['season' => ['id', 'name', 'starts_on', 'ends_on', 'effective_ends_on', 'status', 'status_label'], 'from', 'to', 'days', 'generated_at', 'current' => [
            'orders', 'gross', 'discounts', 'returns', 'net', 'average_order', 'return_rate', 'cost_of_goods', 'gross_profit', 'expenses', 'net_profit', 'net_margin', 'collected', 'collection_rate', 'customers', 'new_customers',
        ], 'weeks' => ['*' => ['period_start', 'net']], 'previous', 'top_products' => ['*' => ['sku_id', 'product_id', 'product_name', 'sku_code', 'sku_name', 'quantity_base', 'revenue', 'return_rate']], 'top_customers' => ['*' => ['customer' => ['id', 'name', 'phone'], 'orders', 'revenue', 'outstanding']]]])
        ->assertJsonPath('data.season.name', 'أكتوبر')
        ->assertJsonPath('data.from', '2026-10-01')
        ->assertJsonPath('data.to', '2026-10-10')
        ->assertJsonPath('data.days', 10)
        ->assertJsonPath('data.current.net', '300.00')
        ->assertJsonPath('data.previous', null);
});

test('BR-T04 another tenant\'s season report is 404', function (): void {
    $foreign = $this->inTenant(fn () => Season::factory()->create(), $this->otherTenant());

    $this->tenantJson('GET', "/api/dashboard/reports/season/{$foreign->id}")->assertNotFound()->assertJsonPath('error.code', 'not_found');
});

test('an unknown season report is 404', function (): void {
    $this->tenantJson('GET', '/api/dashboard/reports/season/999999')->assertNotFound()->assertJsonPath('error.code', 'not_found');
});

test('the season report and its parts match the documented shapes', function (): void {
    $book = $this->reportSku('BK-1');
    $this->reportOrder([[$book, 3, '100.00']], '2026-10-09 10:00:00');
    $this->inTenant(fn () => Season::factory()->between('2025-10-01', '2026-06-30')->create());
    $season = $this->inTenant(fn () => Season::factory()->between('2026-10-01')->create());

    $data = $this->tenantJson('GET', "/api/dashboard/reports/season/{$season->id}")->assertOk()->json('data');

    expectDocumentedShape($data, 'SeasonReport');
    expectDocumentedShape($data['season'], 'Season');
    expectDocumentedShape($data['current'], 'SeasonFigures');
    expectDocumentedShape($data['weeks'][0], 'SeasonWeek');
    expectDocumentedShape($data['previous'], 'SeasonComparison');
});
