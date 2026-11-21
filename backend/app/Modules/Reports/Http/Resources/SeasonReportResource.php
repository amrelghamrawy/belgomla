<?php

declare(strict_types=1);

namespace App\Modules\Reports\Http\Resources;

use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\JsonResource;

/**
 * GET /api/dashboard/reports/season/{season} (D114 e): the season, the days it covers so far, its age, its figures
 * and weeks, the season before over as many days, and its top products and customers.
 *
 * @phpstan-import-type SeasonReport from \App\Modules\Reports\Queries\SeasonReportQuery
 *
 * @property-read array{generated_at: string, data: SeasonReport} $resource
 */
final class SeasonReportResource extends JsonResource
{
    /**
     * @return array<string, mixed>
     */
    public function toArray(Request $request): array
    {
        $report = $this->resource['data'];

        return [
            'season' => $report['season'],
            'from' => $report['from'],
            'to' => $report['to'],
            'days' => $report['days'],
            'generated_at' => $this->resource['generated_at'],
            'current' => $report['current'],
            'weeks' => $report['weeks'],
            'previous' => $report['previous'],
            'top_products' => $report['top_products'],
            'top_customers' => $report['top_customers'],
        ];
    }
}
