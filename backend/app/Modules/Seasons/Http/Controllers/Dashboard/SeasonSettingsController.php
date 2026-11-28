<?php

declare(strict_types=1);

namespace App\Modules\Seasons\Http\Controllers\Dashboard;

use App\Modules\Seasons\Http\Requests\SeasonSettingsRequest;
use App\Modules\Seasons\Http\Resources\SeasonSettingsResource;
use App\Modules\Tenancy\Actions\SetSeasonsEnabled;
use App\Modules\Tenancy\Queries\CurrentTenantSettingsQuery;

final readonly class SeasonSettingsController
{
    /** GET /api/dashboard/seasons/settings — D114 h */
    public function show(CurrentTenantSettingsQuery $settings): SeasonSettingsResource
    {
        return new SeasonSettingsResource($settings->seasonsEnabled());
    }

    /** PUT /api/dashboard/seasons/settings — D114 h */
    public function update(SeasonSettingsRequest $request, SetSeasonsEnabled $set): SeasonSettingsResource
    {
        return new SeasonSettingsResource($set->handle($request->enabled()));
    }
}
