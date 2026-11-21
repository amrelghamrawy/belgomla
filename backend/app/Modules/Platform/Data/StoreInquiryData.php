<?php

declare(strict_types=1);

namespace App\Modules\Platform\Data;

use App\Modules\Platform\Http\Requests\SubmitStoreInquiryRequest;

/** D113: what a merchant sends from the marketing page's form. */
final readonly class StoreInquiryData
{
    public function __construct(
        public string $name,
        public string $storeName,
        public string $phone,
        public ?string $sells,
        public ?string $ip,
    ) {}

    public static function fromRequest(SubmitStoreInquiryRequest $request): self
    {
        return new self(
            name: $request->name(),
            storeName: $request->storeName(),
            phone: $request->phone(),
            sells: $request->sells(),
            ip: $request->ip(),
        );
    }
}
