<?php

declare(strict_types=1);

use App\Modules\Seasons\Http\Controllers\Dashboard\SeasonController;
use Illuminate\Support\Facades\Route;

/*
| Dashboard seasons (D114). Listing needs `reports.view` (the reports' «هذا الموسم» and season tab read it); creating,
| editing and deleting need `settings.manage`. {season} binds a tenant-scoped row, so another tenant's id is 404 (BR-T04).
*/

Route::middleware(['auth:tenant_user', 'session.tenant:tenant_user'])->group(function (): void {
    Route::get('seasons', [SeasonController::class, 'index'])->middleware('permission:reports.view')->name('seasons.index');
    Route::post('seasons', [SeasonController::class, 'store'])->middleware('permission:settings.manage')->name('seasons.store');
    Route::put('seasons/{season}', [SeasonController::class, 'update'])->whereNumber('season')->middleware('permission:settings.manage')->name('seasons.update');
    Route::delete('seasons/{season}', [SeasonController::class, 'destroy'])->whereNumber('season')->middleware('permission:settings.manage')->name('seasons.destroy');
});
