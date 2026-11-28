<?php

declare(strict_types=1);

namespace App\Modules\Seasons\Http\Resources;

use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\JsonResource;

/**
 * D114 h: whether the store uses seasons.
 *
 * @property-read bool $resource
 */
final class SeasonSettingsResource extends JsonResource
{
    /**
     * @return array<string, mixed>
     */
    public function toArray(Request $request): array
    {
        return ['enabled' => $this->resource];
    }
}
