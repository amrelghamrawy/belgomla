<?php

declare(strict_types=1);

use App\Modules\Seasons\Enums\SeasonStatus;
use App\Modules\Seasons\Http\Resources\SeasonResource;
use App\Modules\Seasons\Models\Season;
use App\Modules\Seasons\Queries\SeasonsQuery;
use App\Modules\Tenancy\TenantContext;
use Carbon\CarbonImmutable;

beforeEach(function (): void {
    app(TenantContext::class)->set($this->tenant);
});

test('to array', function (): void {
    $season = Season::factory()->create()->fresh();

    expect(array_keys($season?->toArray() ?? []))->toBe(['id', 'tenant_id', 'name', 'starts_on', 'ends_on', 'created_at', 'updated_at']);
});

test('casts: business days', function (): void {
    $season = Season::factory()->between('2026-08-01', '2027-06-30')->create()->fresh();

    expect($season?->starts_on)->toBeInstanceOf(CarbonImmutable::class)
        ->and($season?->starts_on->toDateString())->toBe('2026-08-01')
        ->and($season?->ends_on?->toDateString())->toBe('2027-06-30');
});

test('the season resource key set', function (): void {
    Season::factory()->create();
    $season = app(SeasonsQuery::class)->get()->sole();

    expect(array_keys(rendered(new SeasonResource($season), dashboardRequest('/api/dashboard/seasons'))))
        ->toBe(['id', 'name', 'starts_on', 'ends_on', 'effective_ends_on', 'status', 'status_label']);
});

test('D114 c every season status has a label', function (): void {
    expect(SeasonStatus::toArray())->toBe(['upcoming' => 'لم يبدأ', 'current' => 'الموسم الحالي', 'ended' => 'انتهى']);
});

test('D114 c where today falls against a season', function (string $today, ?string $end, SeasonStatus $status): void {
    expect(SeasonStatus::of('2026-08-01', $end, $today))->toBe($status);
})->with([
    'the day before it starts' => ['2026-07-31', null, SeasonStatus::Upcoming],
    'its first day' => ['2026-08-01', null, SeasonStatus::Current],
    'open, long after' => ['2030-01-01', null, SeasonStatus::Current],
    'its last day' => ['2027-06-30', '2027-06-30', SeasonStatus::Current],
    'the day after its last day' => ['2027-07-01', '2027-06-30', SeasonStatus::Ended],
]);

test('D114 a an open season ends the day before the next one, whatever the filter', function (): void {
    $first = Season::factory()->between('2025-08-01')->create();
    $closed = Season::factory()->between('2026-08-01', '2027-06-30')->create();
    $last = Season::factory()->between('2027-08-01')->create();
    $seasons = app(SeasonsQuery::class);

    expect($seasons->get()->pluck('effective_ends_on', 'id')->all())->toBe([$last->id => null, $closed->id => '2027-06-30', $first->id => '2026-07-31'])
        ->and($seasons->find($first->id)->effective_ends_on)->toBe('2026-07-31')
        ->and($seasons->before('2026-08-01'))->toBe(['id' => $first->id, 'name' => $first->name, 'starts_on' => '2025-08-01', 'ends_on' => null, 'effective_ends_on' => '2026-07-31'])
        ->and($seasons->before('2025-08-01'))->toBeNull();
});
