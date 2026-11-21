<?php

declare(strict_types=1);

namespace App\Modules\Seasons\Http\Resources;

use App\Modules\Seasons\Enums\SeasonStatus;
use App\Modules\Seasons\Models\Season;
use App\Support\BusinessCalendar;
use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\JsonResource;

/**
 * D114: a season as SeasonsQuery reads it. `ends_on` is what the merchant entered (null = open), `effective_ends_on`
 * the last day it covers (the day before the next season for an open one; null while it runs on), `status` where
 * today in the store's zone (D60) falls.
 *
 * @property-read Season $resource
 */
final class SeasonResource extends JsonResource
{
    /**
     * @return array<string, mixed>
     */
    public function toArray(Request $request): array
    {
        $startsOn = $this->resource->starts_on->toDateString();
        $status = SeasonStatus::of($startsOn, $this->resource->effective_ends_on, BusinessCalendar::today(config()->string('app.business_timezone')));

        return [
            'id' => $this->resource->id,
            'name' => $this->resource->name,
            'starts_on' => $startsOn,
            'ends_on' => $this->resource->ends_on?->toDateString(),
            'effective_ends_on' => $this->resource->effective_ends_on,
            'status' => $status->value,
            'status_label' => $status->label(),
        ];
    }
}
