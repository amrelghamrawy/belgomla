<?php

declare(strict_types=1);

use App\Modules\Audit\Models\AuditLog;
use App\Modules\Seasons\Models\Season;
use Carbon\CarbonImmutable;

beforeEach(function (): void {
    // 22:30 UTC on 31 July is 01:30 on 1 August in Cairo (UTC+3 in summer, D60)
    $this->travelTo(CarbonImmutable::parse('2026-07-31 22:30:00', 'UTC'));
    $this->me = $this->actingAsOwner();
    $this->season = fn (array $attributes = []): Season => $this->inTenant(fn () => Season::factory()->create($attributes));
    $this->store = fn (array $body) => $this->tenantJson('POST', '/api/dashboard/seasons', $body);
    $this->update = fn (int $id, array $body) => $this->tenantJson('PUT', "/api/dashboard/seasons/{$id}", $body);
});

test('D114 the merchant adds a season without an end and gets it back as the current one', function (): void {
    ($this->store)(['name' => '  موسم المدارس 2026  ', 'starts_on' => '2026-08-01'])
        ->assertCreated()
        ->assertExactJson(['data' => [
            'id' => $this->inTenant(fn () => Season::query()->sole()->id),
            'name' => 'موسم المدارس 2026',
            'starts_on' => '2026-08-01',
            'ends_on' => null,
            'effective_ends_on' => null,
            'status' => 'current',
            'status_label' => 'الموسم الحالي',
        ]]);

    $this->assertDatabaseHas('seasons', ['tenant_id' => $this->tenant->id, 'name' => 'موسم المدارس 2026', 'ends_on' => null]);
});

test('D114 a season can have an end', function (): void {
    ($this->store)(['name' => 'الصيف', 'starts_on' => '2026-06-01', 'ends_on' => '2026-07-15'])
        ->assertCreated()
        ->assertJsonPath('data.ends_on', '2026-07-15')
        ->assertJsonPath('data.effective_ends_on', '2026-07-15')
        ->assertJsonPath('data.status', 'ended');
});

test('BR-L adding a season is audited', function (): void {
    ($this->store)(['name' => 'موسم 2026', 'starts_on' => '2026-08-01'])->assertCreated();

    $audit = $this->inTenant(fn () => AuditLog::query()->sole());

    expect($audit->only(['action', 'actor_id', 'entity_type', 'old_values']))->toBe(['action' => 'season.created', 'actor_id' => $this->me->id, 'entity_type' => 'seasons', 'old_values' => null])
        ->and($audit->new_values)->toEqual(['name' => 'موسم 2026', 'starts_on' => '2026-08-01', 'ends_on' => null]);
});

test('D114 a season validation', function (array $body, string $field): void {
    ($this->store)($body)
        ->assertUnprocessable()
        ->assertJsonPath('error.code', 'validation_failed')
        ->assertJsonStructure(['error' => ['details' => [$field]]]);
})->with([
    'missing name' => [['starts_on' => '2026-08-01'], 'name'],
    'name too long' => [['name' => str_repeat('م', 61), 'starts_on' => '2026-08-01'], 'name'],
    'missing start' => [['name' => 'م'], 'starts_on'],
    'start not a day' => [['name' => 'م', 'starts_on' => '01/08/2026'], 'starts_on'],
    'start before 2000' => [['name' => 'م', 'starts_on' => '1999-12-31'], 'starts_on'],
    'start after 2100' => [['name' => 'م', 'starts_on' => '2101-01-01'], 'starts_on'],
    'end not a day' => [['name' => 'م', 'starts_on' => '2026-08-01', 'ends_on' => 'next year'], 'ends_on'],
    'end before start' => [['name' => 'م', 'starts_on' => '2026-08-01', 'ends_on' => '2026-07-31'], 'ends_on'],
    'end after 2100' => [['name' => 'م', 'starts_on' => '2026-08-01', 'ends_on' => '2101-01-01'], 'ends_on'],
]);

test('D114 an end before the start says so in arabic', function (): void {
    ($this->store)(['name' => 'م', 'starts_on' => '2026-08-01', 'ends_on' => '2026-07-31'])
        ->assertJsonPath('error.details.ends_on.0', 'تاريخ النهاية لا يكون قبل تاريخ البداية');
});

test('D114 a season of one day, ending on its start, is accepted', function (): void {
    ($this->store)(['name' => 'يوم', 'starts_on' => '2026-08-01', 'ends_on' => '2026-08-01'])->assertCreated();
});

test('D114 b a name is unique in the store, whatever the case', function (): void {
    ($this->season)(['name' => 'Summer', 'starts_on' => '2025-06-01']);

    ($this->store)(['name' => 'summer', 'starts_on' => '2026-06-01'])
        ->assertConflict()
        ->assertJsonPath('error.code', 'duplicate_name')
        ->assertJsonPath('error.message', 'يوجد موسم بنفس الاسم')
        ->assertJsonPath('error.details.name.0', 'يوجد موسم بنفس الاسم');
});

test('D114 b another store may use the same name and days', function (): void {
    $this->inTenant(fn () => Season::factory()->create(['name' => 'موسم 2026', 'starts_on' => '2026-08-01']), $this->otherTenant());

    ($this->store)(['name' => 'موسم 2026', 'starts_on' => '2026-08-01'])->assertCreated();
});

test('D114 b seasons never overlap', function (array $existing, array $body, string $field): void {
    ($this->season)(['name' => 'القائم', ...$existing]);

    ($this->store)(['name' => 'الجديد', ...$body])
        ->assertConflict()
        ->assertJsonPath('error.code', 'season_overlap')
        ->assertJsonPath("error.details.{$field}.0", 'تتداخل هذه الفترة مع موسم «القائم»');
})->with([
    'the same start' => [['starts_on' => '2026-08-01'], ['starts_on' => '2026-08-01'], 'starts_on'],
    'starts on the last day of the one before' => [['starts_on' => '2026-08-01', 'ends_on' => '2026-12-31'], ['starts_on' => '2026-12-31'], 'starts_on'],
    'starts inside the one before' => [['starts_on' => '2026-08-01', 'ends_on' => '2026-12-31'], ['starts_on' => '2026-10-01', 'ends_on' => '2026-10-31'], 'starts_on'],
    'ends on the first day of the next' => [['starts_on' => '2026-08-01'], ['starts_on' => '2026-06-01', 'ends_on' => '2026-08-01'], 'ends_on'],
]);

test('D114 a b seasons may touch, and an open season simply ends the day before the next', function (array $existing, array $body): void {
    ($this->season)(['name' => 'القائم', ...$existing]);

    ($this->store)(['name' => 'الجديد', ...$body])->assertCreated();
})->with([
    'starts the day after the one before ends' => [['starts_on' => '2026-01-01', 'ends_on' => '2026-07-31'], ['starts_on' => '2026-08-01']],
    'ends the day before the next starts' => [['starts_on' => '2026-08-01'], ['starts_on' => '2026-06-01', 'ends_on' => '2026-07-31']],
    'starts while the one before is open' => [['starts_on' => '2025-08-01'], ['starts_on' => '2026-08-01']],
    'an open season before a later one' => [['starts_on' => '2027-08-01'], ['starts_on' => '2026-08-01']],
]);

test('D114 a the open season before a new one now ends the day before it', function (): void {
    $before = ($this->season)(['name' => 'موسم 2025', 'starts_on' => '2025-08-01']);

    ($this->store)(['name' => 'موسم 2026', 'starts_on' => '2026-08-01'])->assertCreated();

    $this->tenantJson('GET', '/api/dashboard/seasons')
        ->assertOk()
        ->assertJsonCount(2, 'data')
        ->assertJsonPath('data.0.name', 'موسم 2026')
        ->assertJsonPath('data.0.status', 'current')
        ->assertJsonPath('data.1.id', $before->id)
        ->assertJsonPath('data.1.ends_on', null)
        ->assertJsonPath('data.1.effective_ends_on', '2026-07-31')
        ->assertJsonPath('data.1.status', 'ended');
});

test('D114 c a season that starts tomorrow in cairo is upcoming', function (): void {
    ($this->store)(['name' => 'القادم', 'starts_on' => '2026-08-02'])->assertCreated()->assertJsonPath('data.status', 'upcoming')->assertJsonPath('data.status_label', 'لم يبدأ');
});

test('D114 the merchant edits a season, audited with the old and new values', function (): void {
    $season = ($this->season)(['name' => 'موسم', 'starts_on' => '2026-08-01']);

    ($this->update)($season->id, ['name' => 'موسم المدارس', 'starts_on' => '2026-08-01', 'ends_on' => '2027-06-30'])
        ->assertOk()
        ->assertJsonPath('data.name', 'موسم المدارس')
        ->assertJsonPath('data.ends_on', '2027-06-30');

    $audit = $this->inTenant(fn () => AuditLog::query()->sole());
    expect($audit->action)->toBe('season.updated')
        ->and($audit->old_values)->toEqual(['name' => 'موسم', 'ends_on' => null])
        ->and($audit->new_values)->toEqual(['name' => 'موسم المدارس', 'ends_on' => '2027-06-30']);
});

test('D114 b an edit is checked against the other seasons, not itself', function (): void {
    $season = ($this->season)(['name' => 'أ', 'starts_on' => '2026-08-01']);
    ($this->season)(['name' => 'ب', 'starts_on' => '2027-08-01']);

    ($this->update)($season->id, ['name' => 'أ', 'starts_on' => '2026-08-01', 'ends_on' => '2027-07-31'])->assertOk();
    ($this->update)($season->id, ['name' => 'أ', 'starts_on' => '2026-08-01', 'ends_on' => '2027-08-01'])
        ->assertConflict()
        ->assertJsonPath('error.details.ends_on.0', 'تتداخل هذه الفترة مع موسم «ب»');
    ($this->update)($season->id, ['name' => 'ب', 'starts_on' => '2026-08-01'])->assertConflict()->assertJsonPath('error.code', 'duplicate_name');
});

test('D114 d the merchant deletes a season, audited with what it was', function (): void {
    $season = ($this->season)(['name' => 'خطأ', 'starts_on' => '2026-08-01']);

    $this->tenantJson('DELETE', "/api/dashboard/seasons/{$season->id}")->assertNoContent();

    $this->assertDatabaseMissing('seasons', ['id' => $season->id]);
    expect($this->inTenant(fn () => AuditLog::query()->sole()->only(['action', 'entity_id', 'old_values', 'new_values'])))
        ->toEqual(['action' => 'season.deleted', 'entity_id' => $season->id, 'old_values' => ['name' => 'خطأ', 'starts_on' => '2026-08-01', 'ends_on' => null], 'new_values' => null]);
});

test('BR-T04 another tenant\'s season cannot be edited or deleted', function (string $method): void {
    $other = $this->otherTenant();
    $foreign = $this->inTenant(fn () => Season::factory()->create(['name' => 'لهم']), $other);

    $this->tenantJson($method, "/api/dashboard/seasons/{$foreign->id}", ['name' => 'لنا', 'starts_on' => '2026-08-01'])
        ->assertNotFound()
        ->assertJsonPath('error.code', 'not_found');

    $this->assertDatabaseHas('seasons', ['id' => $foreign->id, 'name' => 'لهم']);
})->with(['PUT', 'DELETE']);

test('BR-T04 the list shows only this store\'s seasons', function (): void {
    ($this->season)(['name' => 'لنا']);
    $this->inTenant(fn () => Season::factory()->create(['name' => 'لهم']), $this->otherTenant());

    $this->tenantJson('GET', '/api/dashboard/seasons')->assertOk()->assertJsonCount(1, 'data')->assertJsonPath('data.0.name', 'لنا');
});

test('a season matches the documented shape', function (): void {
    $data = ($this->store)(['name' => 'موسم', 'starts_on' => '2026-08-01'])->assertCreated()->json('data');

    expectDocumentedShape($data, 'Season');
});
