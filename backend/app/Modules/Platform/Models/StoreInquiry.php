<?php

declare(strict_types=1);

namespace App\Modules\Platform\Models;

use Carbon\CarbonImmutable;
use Database\Factories\StoreInquiryFactory;
use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

/**
 * D113: a merchant's request for a store, sent from the marketing page on the apex. Platform data, not tenant-owned;
 * the operator is told on WhatsApp and creates the store with tenant:create.
 *
 * @property int $id
 * @property string $name
 * @property string $store_name
 * @property string $phone E.164
 * @property string|null $sells
 * @property string|null $ip
 * @property CarbonImmutable $created_at
 * @property CarbonImmutable $updated_at
 */
final class StoreInquiry extends Model
{
    /** @use HasFactory<StoreInquiryFactory> */
    use HasFactory;

    protected static function newFactory(): StoreInquiryFactory
    {
        return StoreInquiryFactory::new();
    }
}
