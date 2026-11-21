<?php

declare(strict_types=1);

namespace App\Modules\Seasons\Actions;

use App\Modules\Audit\Services\AuditLogger;
use App\Modules\Seasons\Data\SeasonData;
use App\Modules\Seasons\Models\Season;
use App\Modules\Seasons\Queries\SeasonsQuery;
use App\Modules\Seasons\Services\SeasonCalendar;
use Illuminate\Support\Facades\DB;

/** POST /api/dashboard/seasons (D114): a new season, checked against the others (D114 b). Audited `season.created`. Owns its transaction. */
final readonly class CreateSeason
{
    public function __construct(
        private SeasonCalendar $calendar,
        private SeasonsQuery $seasons,
        private AuditLogger $audit,
    ) {}

    public function handle(SeasonData $data): Season
    {
        return DB::transaction(function () use ($data): Season {
            $this->calendar->lock();
            $this->calendar->assertFits($data);

            $season = Season::query()->create(['name' => $data->name, 'starts_on' => $data->startsOn, 'ends_on' => $data->endsOn]);

            $this->audit->log('season.created', $season, null, ['name' => $data->name, 'starts_on' => $data->startsOn, 'ends_on' => $data->endsOn]);

            return $this->seasons->find($season->id);
        });
    }
}
