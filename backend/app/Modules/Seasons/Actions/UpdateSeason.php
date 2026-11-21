<?php

declare(strict_types=1);

namespace App\Modules\Seasons\Actions;

use App\Modules\Audit\Services\AuditLogger;
use App\Modules\Seasons\Data\SeasonData;
use App\Modules\Seasons\Models\Season;
use App\Modules\Seasons\Queries\SeasonsQuery;
use App\Modules\Seasons\Services\SeasonCalendar;
use Illuminate\Support\Facades\DB;

/**
 * PUT /api/dashboard/seasons/{id} (D114): renames a season or moves its days, checked against the other seasons
 * (D114 b). Reports read the days live, so every report follows at once. Audited `season.updated` with the old and new
 * values. Owns its transaction.
 */
final readonly class UpdateSeason
{
    public function __construct(
        private SeasonCalendar $calendar,
        private SeasonsQuery $seasons,
        private AuditLogger $audit,
    ) {}

    public function handle(Season $season, SeasonData $data): Season
    {
        return DB::transaction(function () use ($season, $data): Season {
            $this->calendar->lock();
            $this->calendar->assertFits($data, $season->id);

            $old = ['name' => $season->name, 'starts_on' => $season->starts_on->toDateString(), 'ends_on' => $season->ends_on?->toDateString()];
            $season->update(['name' => $data->name, 'starts_on' => $data->startsOn, 'ends_on' => $data->endsOn]);

            $this->audit->log('season.updated', $season, $old, ['name' => $data->name, 'starts_on' => $data->startsOn, 'ends_on' => $data->endsOn]);

            return $this->seasons->find($season->id);
        });
    }
}
