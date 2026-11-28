<?php

declare(strict_types=1);

namespace App\Modules\Seasons\Queries;

use App\Modules\Seasons\Models\Season;
use Illuminate\Database\Eloquent\Builder;
use Illuminate\Database\Eloquent\Collection;

/**
 * D114: the store's seasons, the latest first, each with `effective_ends_on`: its own end, or for an open season the
 * day before the next season starts (null while none follows). The window runs over every season of the tenant
 * before any filter, so one season read alone still knows its next one. `period()` / `before()` give Reports the
 * plain days (Reports never touches the model).
 *
 * @phpstan-type SeasonPeriod array{id: int, name: string, starts_on: string, ends_on: string|null, effective_ends_on: string|null}
 */
final readonly class SeasonsQuery
{
    /**
     * @return Builder<Season>
     */
    public function builder(): Builder
    {
        $windowed = Season::query()
            ->select('seasons.*')
            ->selectRaw('coalesce(ends_on, (lead(starts_on) over (order by starts_on)) - 1) as effective_ends_on');

        return Season::query()->fromSub($windowed, 'seasons')->select('seasons.*')->orderByDesc('starts_on');
    }

    /**
     * @return Collection<int, Season>
     */
    public function get(): Collection
    {
        return $this->builder()->get();
    }

    /** One season with its effective end; another tenant's id is not found (BR-T04). */
    public function find(int $id): Season
    {
        return $this->builder()->where('seasons.id', $id)->firstOrFail();
    }

    /**
     * @return SeasonPeriod
     */
    public function period(int $id): array
    {
        return $this->toPeriod($this->find($id));
    }

    /**
     * The season that starts last before `$startsOn`, if any.
     *
     * @return SeasonPeriod|null
     */
    public function before(string $startsOn): ?array
    {
        $season = $this->builder()->where('seasons.starts_on', '<', $startsOn)->first();

        return $season === null ? null : $this->toPeriod($season);
    }

    /**
     * @return SeasonPeriod
     */
    private function toPeriod(Season $season): array
    {
        return [
            'id' => $season->id,
            'name' => $season->name,
            'starts_on' => $season->starts_on->toDateString(),
            'ends_on' => $season->ends_on?->toDateString(),
            'effective_ends_on' => $season->effective_ends_on,
        ];
    }
}
