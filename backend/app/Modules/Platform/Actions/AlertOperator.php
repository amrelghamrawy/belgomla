<?php

declare(strict_types=1);

namespace App\Modules\Platform\Actions;

use App\Modules\Platform\Services\OperatorMessages;
use Illuminate\Support\Facades\Cache;

/**
 * Tells the platform operator what `platform:monitor` found (tasks/11, D65). A new problem is alerted at once,
 * an open one again every `monitor.realert_minutes`, and one message reports the problems that cleared. The text
 * goes out through OperatorMessages (the `monitor` log, then WhatsApp as the alert tenant); a failed send is
 * logged and never stops the monitor.
 */
final readonly class AlertOperator
{
    private const string OPEN_PROBLEMS = 'monitor.open_problems';

    public function __construct(private OperatorMessages $operator) {}

    /**
     * @param  array<string, string>  $problems  problem key => description
     * @return array{alerted: list<string>, recovered: list<string>}
     */
    public function handle(array $problems): array
    {
        $open = $this->openProblems();
        $now = now()->getTimestamp();
        $realertAfter = config()->integer('monitor.realert_minutes') * 60;

        $due = array_filter($problems, fn (string $key): bool => ! isset($open[$key]) || $now - $open[$key] >= $realertAfter, ARRAY_FILTER_USE_KEY);
        $recovered = array_values(array_diff(array_keys($open), array_keys($problems)));

        foreach (array_keys($due) as $key) {
            $open[$key] = $now;
        }

        Cache::forever(self::OPEN_PROBLEMS, array_diff_key($open, array_flip($recovered)));

        if ($due !== []) {
            $lines = array_map(fn (string $key, string $description): string => "{$key}: {$description}", array_keys($due), $due);
            $this->notify("⚠️ بالجملة: مشكلة في الإنتاج\n- ".implode("\n- ", $lines));
        }

        if ($recovered !== []) {
            $this->notify("✅ بالجملة: عادت للعمل\n- ".implode("\n- ", $recovered));
        }

        return ['alerted' => array_keys($due), 'recovered' => $recovered];
    }

    /**
     * @return array<string, int> problem key => when it was last alerted
     */
    private function openProblems(): array
    {
        $cached = Cache::get(self::OPEN_PROBLEMS);
        $open = [];

        foreach (is_array($cached) ? $cached : [] as $key => $alertedAt) {
            if (is_string($key) && is_int($alertedAt)) {
                $open[$key] = $alertedAt;
            }
        }

        return $open;
    }

    private function notify(string $text): void
    {
        $this->operator->send($text);
    }
}
