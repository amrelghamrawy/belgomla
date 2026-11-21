<?php

declare(strict_types=1);

namespace App\Modules\Platform\Http\Controllers;

use App\Modules\Platform\Actions\RecordStoreInquiry;
use App\Modules\Platform\Data\StoreInquiryData;
use App\Modules\Platform\Http\Requests\SubmitStoreInquiryRequest;
use App\Support\ApiResponse;
use Illuminate\Http\JsonResponse;

final readonly class StoreInquiryController
{
    /** POST /api/store-inquiries on the apex — D113, the marketing page's request form */
    public function store(SubmitStoreInquiryRequest $request, RecordStoreInquiry $record): JsonResponse
    {
        $record->handle(StoreInquiryData::fromRequest($request));

        return ApiResponse::noContent();
    }
}
