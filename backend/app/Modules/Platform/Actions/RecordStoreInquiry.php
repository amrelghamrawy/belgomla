<?php

declare(strict_types=1);

namespace App\Modules\Platform\Actions;

use App\Modules\Platform\Data\StoreInquiryData;
use App\Modules\Platform\Models\StoreInquiry;
use App\Modules\Platform\Services\OperatorMessages;

/**
 * D113: stores a merchant's request for a store from the apex page and tells the operator on WhatsApp right away
 * (OperatorMessages, D65). The row is kept even when the message cannot go out; the message never says more than
 * the merchant typed.
 */
final readonly class RecordStoreInquiry
{
    public function __construct(private OperatorMessages $operator) {}

    public function handle(StoreInquiryData $data): StoreInquiry
    {
        $inquiry = StoreInquiry::query()->create([
            'name' => $data->name,
            'store_name' => $data->storeName,
            'phone' => $data->phone,
            'sells' => $data->sells,
            'ip' => $data->ip,
        ]);

        $this->operator->send($this->text($inquiry));

        return $inquiry;
    }

    private function text(StoreInquiry $inquiry): string
    {
        $lines = [
            '🆕 بالجملة: طلب متجر جديد',
            "الاسم: {$inquiry->name}",
            "المكتبة أو الشركة: {$inquiry->store_name}",
            "الموبايل: {$inquiry->phone}",
        ];

        if ($inquiry->sells !== null) {
            $lines[] = "بيبيع: {$inquiry->sells}";
        }

        return implode("\n", $lines);
    }
}
