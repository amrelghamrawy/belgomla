<?php

declare(strict_types=1);

namespace Database\Factories;

use App\Modules\Platform\Models\StoreInquiry;
use Illuminate\Database\Eloquent\Factories\Factory;

/** @extends Factory<StoreInquiry> */
final class StoreInquiryFactory extends Factory
{
    protected $model = StoreInquiry::class;

    /**
     * @return array<string, mixed>
     */
    public function definition(): array
    {
        return [
            'name' => 'أحمد سالم',
            'store_name' => 'مكتبة الفجر',
            'phone' => '+201012345678',
            'sells' => null,
            'ip' => '127.0.0.1',
        ];
    }
}
