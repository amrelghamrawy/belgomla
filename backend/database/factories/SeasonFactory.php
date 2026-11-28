<?php

declare(strict_types=1);

namespace Database\Factories;

use App\Modules\Seasons\Models\Season;
use Illuminate\Database\Eloquent\Factories\Factory;

/** @extends Factory<Season> */
final class SeasonFactory extends Factory
{
    protected $model = Season::class;

    /**
     * @return array<string, mixed>
     */
    public function definition(): array
    {
        return [
            'name' => 'موسم '.fake()->unique()->numberBetween(1, 9_999_999),
            'starts_on' => '2026-08-01',
            'ends_on' => null,
        ];
    }

    public function between(string $startsOn, ?string $endsOn = null): static
    {
        return $this->state(['starts_on' => $startsOn, 'ends_on' => $endsOn]);
    }
}
