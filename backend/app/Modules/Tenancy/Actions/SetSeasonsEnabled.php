<?php

declare(strict_types=1);

namespace App\Modules\Tenancy\Actions;

use App\Modules\Audit\Services\AuditLogger;
use App\Modules\Tenancy\Models\TenantSetting;
use App\Modules\Tenancy\TenantContext;

/**
 * D114 h: turns seasons on or off for the store in context (PUT /api/dashboard/seasons/settings, through Seasons).
 * Audited `settings.updated` like the other settings, only when it changes.
 */
final readonly class SetSeasonsEnabled
{
    public function __construct(
        private TenantContext $context,
        private AuditLogger $audit,
    ) {}

    public function handle(bool $enabled): bool
    {
        $settings = TenantSetting::query()->whereKey($this->context->id())->firstOrFail();

        if ($settings->seasons_enabled !== $enabled) {
            $old = ['seasons_enabled' => $settings->seasons_enabled];
            $settings->update(['seasons_enabled' => $enabled]);
            $this->audit->log('settings.updated', $settings, $old, ['seasons_enabled' => $enabled], entityId: $this->context->id());
        }

        return $enabled;
    }
}
