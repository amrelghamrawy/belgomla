<?php

declare(strict_types=1);

use App\Modules\Audit\Models\AuditLog;
use App\Modules\Tenancy\Models\TenantSetting;

beforeEach(function (): void {
    $this->me = $this->actingAsOwner();
});

test('D114 h seasons are off for a store until it turns them on', function (): void {
    $this->tenantJson('GET', '/api/dashboard/seasons/settings')
        ->assertOk()
        ->assertExactJson(['data' => ['enabled' => false]]);
});

test('D114 h the merchant turns seasons on, audited as a settings change', function (): void {
    $this->tenantJson('PUT', '/api/dashboard/seasons/settings', ['enabled' => true])
        ->assertOk()
        ->assertExactJson(['data' => ['enabled' => true]]);

    $this->tenantJson('GET', '/api/dashboard/seasons/settings')->assertJsonPath('data.enabled', true);
    $audit = $this->inTenant(fn () => AuditLog::query()->sole());
    expect($audit->only(['action', 'actor_id', 'entity_id']))->toBe(['action' => 'settings.updated', 'actor_id' => $this->me->id, 'entity_id' => $this->tenant->id])
        ->and($audit->old_values)->toEqual(['seasons_enabled' => false])
        ->and($audit->new_values)->toEqual(['seasons_enabled' => true]);
});

test('D114 h turning seasons off again keeps the seasons', function (): void {
    $this->tenantJson('PUT', '/api/dashboard/seasons/settings', ['enabled' => true])->assertOk();
    $this->tenantJson('POST', '/api/dashboard/seasons', ['name' => 'موسم', 'starts_on' => '2026-08-01'])->assertCreated();

    $this->tenantJson('PUT', '/api/dashboard/seasons/settings', ['enabled' => false])->assertOk()->assertJsonPath('data.enabled', false);

    $this->tenantJson('GET', '/api/dashboard/seasons')->assertOk()->assertJsonCount(1, 'data');
});

test('setting the same value again writes no audit row', function (): void {
    $this->tenantJson('PUT', '/api/dashboard/seasons/settings', ['enabled' => false])->assertOk();

    expect($this->inTenant(fn () => AuditLog::query()->count()))->toBe(0);
});

test('the switch needs a boolean', function (array $body): void {
    $this->tenantJson('PUT', '/api/dashboard/seasons/settings', $body)
        ->assertUnprocessable()
        ->assertJsonPath('error.code', 'validation_failed')
        ->assertJsonStructure(['error' => ['details' => ['enabled']]]);
})->with([
    'missing' => [[]],
    'not a boolean' => [['enabled' => 'yes please']],
]);

test('BR-T04 the switch is per store', function (): void {
    $other = $this->otherTenant();

    $this->tenantJson('PUT', '/api/dashboard/seasons/settings', ['enabled' => true])->assertOk();

    expect(TenantSetting::query()->whereKey($other->id)->value('seasons_enabled'))->toBeFalse();
});

test('the switch matches the documented shape', function (): void {
    expectDocumentedShape($this->tenantJson('GET', '/api/dashboard/seasons/settings')->json('data'), 'SeasonSettings');
});
