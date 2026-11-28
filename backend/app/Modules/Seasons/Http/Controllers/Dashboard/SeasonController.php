<?php

declare(strict_types=1);

namespace App\Modules\Seasons\Http\Controllers\Dashboard;

use App\Modules\Seasons\Actions\CreateSeason;
use App\Modules\Seasons\Actions\DeleteSeason;
use App\Modules\Seasons\Actions\UpdateSeason;
use App\Modules\Seasons\Data\SeasonData;
use App\Modules\Seasons\Http\Requests\SaveSeasonRequest;
use App\Modules\Seasons\Http\Resources\SeasonResource;
use App\Modules\Seasons\Models\Season;
use App\Modules\Seasons\Queries\SeasonsQuery;
use App\Support\ApiResponse;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Resources\Json\AnonymousResourceCollection;

final readonly class SeasonController
{
    /** GET /api/dashboard/seasons — D114 */
    public function index(SeasonsQuery $seasons): AnonymousResourceCollection
    {
        return SeasonResource::collection($seasons->get());
    }

    /** POST /api/dashboard/seasons — D114 */
    public function store(SaveSeasonRequest $request, CreateSeason $create): JsonResponse
    {
        return new SeasonResource($create->handle(SeasonData::fromRequest($request)))->response()->setStatusCode(201);
    }

    /** PUT /api/dashboard/seasons/{season} — D114 */
    public function update(SaveSeasonRequest $request, Season $season, UpdateSeason $update): SeasonResource
    {
        return new SeasonResource($update->handle($season, SeasonData::fromRequest($request)));
    }

    /** DELETE /api/dashboard/seasons/{season} — D114 d */
    public function destroy(Season $season, DeleteSeason $delete): JsonResponse
    {
        $delete->handle($season);

        return ApiResponse::noContent();
    }
}
