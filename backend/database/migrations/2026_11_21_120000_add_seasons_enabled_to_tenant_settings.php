<?php

declare(strict_types=1);

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

/*
| D114 h: a store turns seasons on or off. Off by default, so every existing store keeps its reports as they were
| until it opts in; nothing to backfill.
*/
return new class extends Migration
{
    public function up(): void
    {
        Schema::table('tenant_settings', function (Blueprint $table): void {
            $table->boolean('seasons_enabled')->default(false);
        });
    }

    public function down(): void
    {
        Schema::table('tenant_settings', function (Blueprint $table): void {
            $table->dropColumn('seasons_enabled');
        });
    }
};
