<?php

declare(strict_types=1);

namespace App\Modules\Seasons\Data;

use App\Modules\Seasons\Http\Requests\SaveSeasonRequest;

/** D114 a: a season as the merchant enters it; the end is optional. Days are `Y-m-d` business days (D60). */
final readonly class SeasonData
{
    public function __construct(
        public string $name,
        public string $startsOn,
        public ?string $endsOn,
    ) {}

    public static function fromRequest(SaveSeasonRequest $request): self
    {
        return new self($request->name(), $request->startsOn(), $request->endsOn());
    }
}
