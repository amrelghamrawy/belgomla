"use client";

import { keepPreviousData, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { apiFetch } from "@/lib/api/client";
import { queryKeys } from "@/lib/api/keys";
import type { Season, SeasonReport, SeasonSettings } from "@/lib/api/types";

// D114: the store's selling seasons and the season report.

/** D114 h: whether the store uses seasons (off by default). */
export function useSeasonSettings(enabled = true) {
  return useQuery({
    queryKey: queryKeys.dashboardSeasonSettings,
    queryFn: () => apiFetch<SeasonSettings>("/api/dashboard/seasons/settings"),
    enabled,
  });
}

/** D114 h: turns seasons on or off; the reports' preset and season tab follow. */
export function useSetSeasonsEnabled() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (enabled: boolean) =>
      apiFetch<SeasonSettings>("/api/dashboard/seasons/settings", { method: "PUT", body: { enabled } }),
    onSuccess: (settings) => queryClient.setQueryData(queryKeys.dashboardSeasonSettings, settings),
  });
}

/** Every season, the latest first, with its effective end and status. */
export function useSeasons(enabled = true) {
  return useQuery({
    queryKey: queryKeys.dashboardSeasons,
    queryFn: () => apiFetch<Season[]>("/api/dashboard/seasons"),
    enabled,
  });
}

export type SeasonInput = { id?: number; name: string; starts_on: string; ends_on: string | null };

/**
 * Adds or edits a season. A season's days decide every «هذا الموسم» range and the season report, so the reports are
 * refreshed too.
 */
export function useSaveSeason() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ id, ...body }: SeasonInput) =>
      id === undefined
        ? apiFetch<Season>("/api/dashboard/seasons", { method: "POST", body })
        : apiFetch<Season>(`/api/dashboard/seasons/${id}`, { method: "PUT", body }),
    onSuccess: () => invalidate(queryClient),
  });
}

export function useDeleteSeason() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: number) => apiFetch<void>(`/api/dashboard/seasons/${id}`, { method: "DELETE" }),
    onSuccess: () => invalidate(queryClient),
  });
}

function invalidate(queryClient: ReturnType<typeof useQueryClient>) {
  return Promise.all([
    queryClient.invalidateQueries({ queryKey: queryKeys.dashboardSeasons }),
    queryClient.invalidateQueries({ queryKey: ["dashboard", "reports", "season"] }),
  ]);
}

/** D114 e: one season against the season before over as many days, its weeks, top products and customers. */
export function useSeasonReport(id: number | null) {
  return useQuery({
    queryKey: queryKeys.dashboardSeasonReport(id ?? 0),
    queryFn: () => apiFetch<SeasonReport>(`/api/dashboard/reports/season/${id}`),
    enabled: id !== null,
    placeholderData: keepPreviousData,
  });
}

/**
 * The season the report opens on: the one in the URL, else the current one, else the latest that has started, else
 * the latest (an upcoming one); null without seasons.
 */
export function defaultSeasonId(seasons: readonly Season[], requested: string | undefined): number | null {
  const asked = seasons.find((season) => String(season.id) === requested);

  return (
    asked?.id ??
    seasons.find((season) => season.status === "current")?.id ??
    seasons.find((season) => season.status === "ended")?.id ??
    seasons[0]?.id ??
    null
  );
}
