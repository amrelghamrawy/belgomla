<?php

declare(strict_types=1);

namespace App\Modules\Seasons\Services;

use App\Modules\Seasons\Data\SeasonData;
use App\Modules\Seasons\Exceptions\SeasonConflict;
use App\Modules\Seasons\Models\Season;
use App\Modules\Tenancy\TenantContext;
use Illuminate\Database\Eloquent\Builder;
use Illuminate\Support\Facades\DB;

/**
 * D114 b: the checks a created or edited season must pass, shared by CreateSeason and UpdateSeason, inside their
 * transaction. `lock()` serialises the season writes of one store (a transaction-level advisory lock), so two saves
 * at once cannot both pass the overlap check.
 *
 * Seasons never overlap. Kept sorted by start, that only needs the two neighbours: the season before must have ended
 * before the new start (an open one simply ends the day before, D114 a), and the new end, when there is one, must come
 * before the next season's start. No two seasons start on the same day.
 */
final readonly class SeasonCalendar
{
    private const int LOCK_SPACE = 1_114; // D114, so the key cannot meet another feature's advisory lock

    public function __construct(private TenantContext $context) {}

    public function lock(): void
    {
        DB::select('select pg_advisory_xact_lock(?, ?)', [self::LOCK_SPACE, $this->context->id()]);
    }

    public function assertFits(SeasonData $data, ?int $ignoreId = null): void
    {
        $others = Season::query()->when($ignoreId, fn (Builder $query, int $id): Builder => $query->whereKeyNot($id));

        if ((clone $others)->whereRaw('lower(name) = lower(?)', [$data->name])->exists()) {
            throw SeasonConflict::duplicateName();
        }

        $previous = (clone $others)->where('starts_on', '<=', $data->startsOn)->orderByDesc('starts_on')->first();

        if ($previous !== null && ($previous->starts_on->toDateString() === $data->startsOn || ($previous->ends_on !== null && $previous->ends_on->toDateString() >= $data->startsOn))) {
            throw SeasonConflict::overlaps('starts_on', $previous->name);
        }

        $next = (clone $others)->where('starts_on', '>', $data->startsOn)->orderBy('starts_on')->first();

        if ($next !== null && $data->endsOn !== null && $data->endsOn >= $next->starts_on->toDateString()) {
            throw SeasonConflict::overlaps('ends_on', $next->name);
        }
    }
}
