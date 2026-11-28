<?php

declare(strict_types=1);

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;

/*
| D114: the merchant's selling seasons (موسم), a name and business days (D60). The end is optional: an open season
| runs until the day before the next one starts. Seasons never overlap (checked by the actions under a lock). New
| table, nothing to backfill; nothing references a season, so one can be deleted.
*/
return new class extends Migration
{
    public function up(): void
    {
        Schema::create('seasons', function (Blueprint $table): void {
            $table->id();
            $table->foreignId('tenant_id')->constrained('tenants')->cascadeOnDelete();
            $table->string('name', 60);
            $table->date('starts_on');
            $table->date('ends_on')->nullable();
            $table->timestamps();
            $table->unique(['tenant_id', 'starts_on']);
        });
        DB::statement('CREATE UNIQUE INDEX seasons_tenant_name_unique ON seasons (tenant_id, lower(name))');
        DB::statement('ALTER TABLE seasons ADD CONSTRAINT seasons_ends_after_start CHECK (ends_on IS NULL OR ends_on >= starts_on)');
    }

    public function down(): void
    {
        Schema::dropIfExists('seasons');
    }
};
