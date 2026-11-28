<?php

declare(strict_types=1);

namespace App\Modules\Seasons\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

/** POST and PUT /api/dashboard/seasons (D114 a): a name and business days (D60); the end is optional. */
final class SaveSeasonRequest extends FormRequest
{
    public const string EARLIEST = '2000-01-01';

    public const string LATEST = '2100-12-31';

    /**
     * @return array<string, list<string>>
     */
    public function rules(): array
    {
        return [
            'name' => ['required', 'string', 'max:60'],
            'starts_on' => ['required', 'date_format:Y-m-d', 'after_or_equal:'.self::EARLIEST, 'before_or_equal:'.self::LATEST],
            'ends_on' => ['nullable', 'date_format:Y-m-d', 'after_or_equal:starts_on', 'before_or_equal:'.self::LATEST],
        ];
    }

    /**
     * @return array<string, string>
     */
    public function messages(): array
    {
        return [
            'ends_on.after_or_equal' => 'تاريخ النهاية لا يكون قبل تاريخ البداية',
        ];
    }

    public function name(): string
    {
        return mb_trim($this->string('name')->value());
    }

    public function startsOn(): string
    {
        return $this->string('starts_on')->value();
    }

    public function endsOn(): ?string
    {
        return $this->filled('ends_on') ? $this->string('ends_on')->value() : null;
    }
}
