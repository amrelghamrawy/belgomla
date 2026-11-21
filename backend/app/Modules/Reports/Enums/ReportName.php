<?php

declare(strict_types=1);

namespace App\Modules\Reports\Enums;

/**
 * The advanced reports of V2 Task 16 (D5 extended, D94), the profit and loss of V2 Task 19 (D100) and the season report
 * (D114 e), by their path under `/api/dashboard/reports/`. Every one but the season report exports to a file.
 */
enum ReportName: string
{
    case SalesAnalytics = 'sales-analytics';
    case Products = 'products';
    case Customers = 'customers';
    case Inventory = 'inventory';
    case Collections = 'collections';
    case ProfitAndLoss = 'profit-and-loss';
    case Season = 'season';

    public function label(): string
    {
        return match ($this) {
            self::SalesAnalytics => 'المبيعات',
            self::Products => 'المنتجات',
            self::Customers => 'العملاء',
            self::Inventory => 'المخزون',
            self::Collections => 'التحصيل',
            self::ProfitAndLoss => 'الأرباح والخسائر',
            self::Season => 'الموسم',
        };
    }

    /**
     * The reports `/{report}/export` takes. The season report is one season's summary against the last (D114 e); each
     * of its figures exports from its own report over the season's days.
     *
     * @return list<self>
     */
    public static function exportable(): array
    {
        return [self::SalesAnalytics, self::Products, self::Customers, self::Inventory, self::Collections, self::ProfitAndLoss];
    }

    /** The file name of its export, without the extension (Latin, so every browser keeps it). */
    public function fileName(string $from, string $to): string
    {
        return "report-{$this->value}-{$from}-{$to}";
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
