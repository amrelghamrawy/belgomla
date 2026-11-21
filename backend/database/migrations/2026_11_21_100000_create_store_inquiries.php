<?php

declare(strict_types=1);

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

/**
 * D113: a merchant asks for a store from the marketing page on the apex. Platform data, no tenant: the operator
 * reads the row and creates the store with tenant:create.
 */
return new class extends Migration
{
    public function up(): void
    {
        Schema::create('store_inquiries', function (Blueprint $table): void {
            $table->id();
            $table->string('name', 100);
            $table->string('store_name', 150);
            $table->string('phone', 20); // E.164
            $table->string('sells', 200)->nullable();
            $table->string('ip', 45)->nullable();
            $table->timestamps();

            $table->index('created_at');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('store_inquiries');
    }
};
