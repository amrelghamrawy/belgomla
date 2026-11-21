<?php

declare(strict_types=1);

use App\Modules\Messaging\Enums\MessagePurpose;
use App\Modules\Messaging\Models\OutboundMessage;
use App\Modules\Platform\Models\StoreInquiry;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Queue;

/*
| D113: the marketing page on the apex sends a merchant's request for a store. It is stored as platform data and the
| operator is told on WhatsApp right away (D65, as the alert tenant).
*/

beforeEach(function (): void {
    Queue::fake();
    $this->monitorLog = storage_path('logs/store-inquiry-test.log');
    @unlink($this->monitorLog);
    config(['logging.channels.monitor' => ['driver' => 'single', 'path' => $this->monitorLog, 'level' => 'info']]);
    Log::forgetChannel('monitor');
    config(['monitor.alert_tenant' => 'alnoor', 'monitor.alert_phone' => '01099887766']);
});

afterEach(function (): void {
    @unlink($this->monitorLog);
});

function sendInquiry(array $body = []): Illuminate\Testing\TestResponse
{
    return test()->hostJson('gomal.test', 'POST', '/api/store-inquiries', $body + [
        'name' => 'أحمد سالم',
        'store' => 'مكتبة الفجر',
        'phone' => '0101 234 5678',
        'sells' => 'كتب خارجية وأدوات مكتبية',
    ]);
}

test('D113 a request for a store is stored with the phone in E.164', function (): void {
    sendInquiry()->assertNoContent();

    $inquiry = StoreInquiry::query()->sole();

    expect($inquiry->name)->toBe('أحمد سالم')
        ->and($inquiry->store_name)->toBe('مكتبة الفجر')
        ->and($inquiry->phone)->toBe('+201012345678')
        ->and($inquiry->sells)->toBe('كتب خارجية وأدوات مكتبية')
        ->and($inquiry->ip)->toBe('127.0.0.1');
});

test('D113 D65 the operator is told on whatsapp as the alert tenant', function (): void {
    sendInquiry()->assertNoContent();

    $message = OutboundMessage::withoutTenantScope()->sole();

    expect($message->tenant_id)->toBe($this->tenant->id)
        ->and($message->to_phone)->toBe('+201099887766')
        ->and($message->purpose)->toBe(MessagePurpose::SystemAlert)
        ->and($message->body)->toContain('طلب متجر جديد')
        ->and($message->body)->toContain('مكتبة الفجر')
        ->and($message->body)->toContain('+201012345678')
        ->and($message->body)->toContain('كتب خارجية وأدوات مكتبية');
});

test('D113 what they sell is optional and left out of the message', function (): void {
    sendInquiry(['sells' => ''])->assertNoContent();

    expect(StoreInquiry::query()->sole()->sells)->toBeNull()
        ->and(OutboundMessage::withoutTenantScope()->sole()->body)->not->toContain('بيبيع');
});

test('D113 the request is kept when the operator cannot be told', function (): void {
    config(['monitor.alert_tenant' => null]);

    sendInquiry()->assertNoContent();

    expect(StoreInquiry::query()->count())->toBe(1)
        ->and(OutboundMessage::withoutTenantScope()->count())->toBe(0)
        ->and((string) file_get_contents($this->monitorLog))->toContain('Operator alert not sent');
});

test('D113 a form that fills the hidden field is refused and stores nothing', function (): void {
    sendInquiry(['website' => 'https://spam.example'])
        ->assertUnprocessable()
        ->assertJsonPath('error.code', 'validation_failed');

    expect(StoreInquiry::query()->count())->toBe(0);
});

test('D113 the form is checked', function (array $body, string $field): void {
    sendInquiry($body)
        ->assertUnprocessable()
        ->assertJsonPath('error.code', 'validation_failed')
        ->assertJsonStructure(['error' => ['details' => [$field]]]);
})->with([
    'no name' => [['name' => ''], 'name'],
    'no store' => [['store' => ''], 'store'],
    'a landline' => [['phone' => '0223456789'], 'phone'],
    'a long note' => [['sells' => str_repeat('ك', 201)], 'sells'],
]);

test('D113 the form takes plain form data, as the page sends it', function (): void {
    app(App\Modules\Tenancy\TenantContext::class)->clear();

    $this->post('http://gomal.test/api/store-inquiries', ['name' => 'منى', 'store' => 'مكتبة النيل', 'phone' => '01112345678'], ['Accept' => 'application/json'])
        ->assertNoContent();

    expect(StoreInquiry::query()->sole()->phone)->toBe('+201112345678');
});

test('D113 a store host does not answer the form', function (): void {
    $this->tenantJson('POST', '/api/store-inquiries', ['name' => 'x', 'store' => 'y', 'phone' => '01012345678'])
        ->assertNotFound();

    expect(StoreInquiry::query()->count())->toBe(0);
});

test('D113 at most 5 requests a minute from one address', function (): void {
    foreach (range(1, 5) as $ignored) {
        sendInquiry()->assertNoContent();
    }

    sendInquiry()->assertTooManyRequests();

    expect(StoreInquiry::query()->count())->toBe(5);
});
