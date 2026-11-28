<?php

declare(strict_types=1);

namespace App\Modules\Reports\Http\Controllers\Dashboard\Reports;

use App\Modules\Reports\Http\Resources\SeasonReportResource;
use App\Modules\Reports\Queries\SeasonReportQuery;

final readonly class SeasonReportController
{
    /** GET /api/dashboard/reports/season/{season} — D114 e; another tenant's season is 404 (BR-T04) */
    public function show(int $season, SeasonReportQuery $report): SeasonReportResource
    {
        return new SeasonReportResource($report->get($season, config()->string('app.business_timezone')));
    }
}
