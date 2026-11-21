<?php

declare(strict_types=1);

namespace App\Modules\Platform\Http\Requests;

use App\Modules\Tenancy\Rules\EgyptianPhone;
use App\Support\PhoneNumber;
use Illuminate\Contracts\Validation\ValidationRule;
use Illuminate\Foundation\Http\FormRequest;

/**
 * POST /api/store-inquiries on the apex (D113): `{ name, store, phone, sells? }`, sent as form data by the marketing
 * page. `website` is a field people never see: a form that fills it is a bot and is refused like any invalid form.
 */
final class SubmitStoreInquiryRequest extends FormRequest
{
    /**
     * @return array<string, list<string|ValidationRule>>
     */
    public function rules(): array
    {
        return [
            'name' => ['required', 'string', 'max:100'],
            'store' => ['required', 'string', 'max:150'],
            'phone' => ['required', 'string', 'max:30', new EgyptianPhone],
            'sells' => ['nullable', 'string', 'max:200'],
            'website' => ['prohibited'],
        ];
    }

    public function name(): string
    {
        return $this->string('name')->trim()->value();
    }

    public function storeName(): string
    {
        return $this->string('store')->trim()->value();
    }

    public function phone(): string
    {
        return PhoneNumber::toE164($this->string('phone')->value()) ?? '';
    }

    public function sells(): ?string
    {
        return $this->filled('sells') ? $this->string('sells')->trim()->value() : null;
    }
}
