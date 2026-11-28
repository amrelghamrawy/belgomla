<?php

declare(strict_types=1);

namespace App\Modules\Seasons\Models;

use App\Modules\Tenancy\Concerns\BelongsToTenant;
use Carbon\CarbonImmutable;
use Database\Factories\SeasonFactory;
use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

/**
 * D114: a selling season of the store (موسم المدارس 2026), on business days (D60). `ends_on` is optional: an open
 * season runs until the day before the next season starts, or on while none follows. `effective_ends_on` is filled
 * only by SeasonsQuery, which works it out from the next season.
 *
 * @property int $id
 * @property int $tenant_id
 * @property string $name
 * @property CarbonImmutable $starts_on
 * @property CarbonImmutable|null $ends_on
 * @property-read string|null $effective_ends_on
 * @property CarbonImmutable $created_at
 * @property CarbonImmutable $updated_at
 */
final class Season extends Model
{
    use BelongsToTenant;

    /** @use HasFactory<SeasonFactory> */
    use HasFactory;

    protected static function newFactory(): SeasonFactory
    {
        return SeasonFactory::new();
    }

    /**
     * @return array<string, string>
     */
    protected function casts(): array
    {
        return [
            'starts_on' => 'date',
            'ends_on' => 'date',
        ];
    }
}
