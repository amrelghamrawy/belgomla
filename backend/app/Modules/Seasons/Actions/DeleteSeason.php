<?php

declare(strict_types=1);

namespace App\Modules\Seasons\Actions;

use App\Modules\Audit\Services\AuditLogger;
use App\Modules\Seasons\Models\Season;
use Illuminate\Support\Facades\DB;

/**
 * DELETE /api/dashboard/seasons/{id} (D114 d): a season is only a name over days, nothing references it, so it is
 * deleted; an open season before it then runs on to the next one. Audited `season.deleted` with what it was. Owns its
 * transaction.
 */
final readonly class DeleteSeason
{
    public function __construct(private AuditLogger $audit) {}

    public function handle(Season $season): void
    {
        DB::transaction(function () use ($season): void {
            $old = ['name' => $season->name, 'starts_on' => $season->starts_on->toDateString(), 'ends_on' => $season->ends_on?->toDateString()];

            $this->audit->log('season.deleted', $season, $old);
            $season->delete();
        });
    }
}
