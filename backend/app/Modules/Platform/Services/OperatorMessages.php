<?php

declare(strict_types=1);

namespace App\Modules\Platform\Services;

use App\Modules\Messaging\Data\MessagePayload;
use App\Modules\Messaging\Enums\MessagePurpose;
use App\Modules\Messaging\Services\Messenger;
use App\Modules\Tenancy\Models\Tenant;
use App\Modules\Tenancy\Queries\TenantBySubdomainQuery;
use App\Modules\Tenancy\TenantContext;
use Illuminate\Support\Facades\Log;
use Throwable;

/**
 * D65: a WhatsApp message to the platform operator, sent through Messenger as the configured alert tenant (Messenger
 * logs every message for a tenant). Every text also goes to the `monitor` log. Without the alert tenant or phone it
 * is only logged, and a failed send is logged and never thrown: what the operator is told about must not fail
 * because the telling did. Used by the monitor (AlertOperator) and the store inquiries of the apex page (D113).
 */
final readonly class OperatorMessages
{
    public function __construct(
        private Messenger $messenger,
        private TenantContext $context,
        private TenantBySubdomainQuery $tenants,
    ) {}

    public function send(string $text): void
    {
        Log::channel('monitor')->warning($text);

        $subdomain = config('monitor.alert_tenant');
        $phone = config('monitor.alert_phone');
        $tenant = is_string($subdomain) && $subdomain !== '' ? $this->tenants->find($subdomain) : null;

        if (! $tenant instanceof Tenant || ! is_string($phone) || $phone === '') {
            Log::channel('monitor')->warning('Operator alert not sent: MONITOR_ALERT_TENANT / MONITOR_ALERT_PHONE missing or unknown.');

            return;
        }

        try {
            $this->context->runAs($tenant, fn (): mixed => $this->messenger->send(new MessagePayload($phone, MessagePurpose::SystemAlert, $text)));
        } catch (Throwable $e) {
            Log::channel('monitor')->error('Operator alert failed: '.$e->getMessage());
        }
    }
}
