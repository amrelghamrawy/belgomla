<?php

declare(strict_types=1);

use App\Modules\Platform\Http\Controllers\StoreInquiryController;
use Illuminate\Support\Facades\Route;

/*
| The apex {base_domain} (D113): only the marketing page's request form. No tenant, no session; 5 a minute per IP.
*/

Route::post('store-inquiries', [StoreInquiryController::class, 'store'])
    ->middleware('throttle:5,1')
    ->name('store-inquiries.store');
