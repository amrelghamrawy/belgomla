<?php

declare(strict_types=1);

namespace App\Modules\Seasons\Enums;

/** D114 c: where today (a business day, D60) falls against a season's days, its open end counting as "still on". */
enum SeasonStatus: string
{
    case Upcoming = 'upcoming';
    case Current = 'current';
    case Ended = 'ended';

    public static function of(string $startsOn, ?string $effectiveEndsOn, string $today): self
    {
        if ($today < $startsOn) {
            return self::Upcoming;
        }

        return $effectiveEndsOn === null || $today <= $effectiveEndsOn ? self::Current : self::Ended;
    }

    public function label(): string
    {
        return match ($this) {
            self::Upcoming => 'لم يبدأ',
            self::Current => 'الموسم الحالي',
            self::Ended => 'انتهى',
        };
    }

    /**
     * @return array<string, string>
     */
    public static function toArray(): array
    {
        $out = [];

        foreach (self::cases() as $case) {
            $out[$case->value] = $case->label();
        }

        return $out;
    }
}
