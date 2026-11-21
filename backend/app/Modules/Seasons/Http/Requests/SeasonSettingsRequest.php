<?php

declare(strict_types=1);

namespace App\Modules\Seasons\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

/** PUT /api/dashboard/seasons/settings (D114 h): `{ enabled }`. */
final class SeasonSettingsRequest extends FormRequest
{
    /**
     * @return array<string, list<string>>
     */
    public function rules(): array
    {
        return [
            'enabled' => ['required', 'boolean'],
        ];
    }

    public function enabled(): bool
    {
        return $this->boolean('enabled');
    }
}
