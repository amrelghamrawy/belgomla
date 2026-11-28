<?php

declare(strict_types=1);

namespace App\Modules\Seasons\Exceptions;

use App\Support\ApiException;

/** D114 b: a season name is unique in the store, and two seasons never share a day (409). */
final class SeasonConflict extends ApiException
{
    public static function duplicateName(): self
    {
        $message = 'يوجد موسم بنفس الاسم';

        return new self(409, 'duplicate_name', $message, ['name' => [$message]]);
    }

    /** `$field` is the day that runs into the other season: `starts_on` or `ends_on`. */
    public static function overlaps(string $field, string $name): self
    {
        $message = "تتداخل هذه الفترة مع موسم «{$name}»";

        return new self(409, 'season_overlap', $message, [$field => [$message]]);
    }
}
