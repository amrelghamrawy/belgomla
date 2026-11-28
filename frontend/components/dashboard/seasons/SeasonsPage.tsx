"use client";

import { Trash2Icon } from "lucide-react";
import { type FormEvent, useState } from "react";
import { toast } from "sonner";

import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { FieldError } from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import { Switch } from "@/components/ui/switch";
import { ApiError } from "@/lib/api/errors";
import type { Season } from "@/lib/api/types";
import { ar, messageFor } from "@/lib/copy/ar";
import {
  useDeleteSeason,
  useSaveSeason,
  useSeasonSettings,
  useSeasons,
  useSetSeasonsEnabled,
} from "@/lib/dashboard/seasons";
import { formatDay } from "@/lib/format/date";

import { EmptyBlock, ErrorBlock, LoadingBlock, PageHeader } from "../common/States";

const copy = ar.dashboard.seasons;

/**
 * D114: the store's seasons, the latest first: add one with its name and first day (the end is optional), edit or
 * delete it. An open season shows the day it ends because the next one starts (effective_ends_on). While the
 * store has seasons off (D114 h) the page shows only the switch.
 */
export function SeasonsPage() {
  const settings = useSeasonSettings();

  return (
    <>
      <PageHeader title={copy.title} description={copy.description} />
      <SeasonsSwitch />
      {settings.data?.enabled === true && <SeasonsList />}
    </>
  );
}

function SeasonsList() {
  const seasons = useSeasons();

  return (
    <>
      <div className="bg-card shadow-panel max-w-3xl rounded-[20px] p-4">
        <SeasonForm />
      </div>
      {seasons.isError && <ErrorBlock error={seasons.error} onRetry={() => void seasons.refetch()} />}
      {seasons.isPending && <LoadingBlock rows={3} />}
      {seasons.data?.length === 0 && <EmptyBlock>{copy.empty}</EmptyBlock>}
      {seasons.data !== undefined && seasons.data.length > 0 && (
        <ul className="flex max-w-3xl flex-col gap-2">
          {seasons.data.map((season) => (
            <li
              key={`${season.id}-${season.name}-${season.starts_on}-${season.ends_on}`}
              className="bg-card shadow-panel rounded-[20px] p-4"
            >
              <SeasonForm season={season} />
            </li>
          ))}
        </ul>
      )}
    </>
  );
}

/** D114 h: the store's switch; the seasons, their page and the reports' season views show only while it is on. */
function SeasonsSwitch() {
  const settings = useSeasonSettings();
  const set = useSetSeasonsEnabled();

  if (settings.data === undefined) {
    return settings.isError ? <ErrorBlock error={settings.error} onRetry={() => void settings.refetch()} /> : null;
  }

  return (
    <div className="bg-card shadow-panel flex max-w-3xl items-start justify-between gap-4 rounded-[20px] p-4">
      <div className="flex min-w-0 flex-col gap-1">
        <label htmlFor="seasons-enabled" className="text-sm font-medium">
          {copy.switchLabel}
        </label>
        <p className="text-muted-foreground text-xs">{copy.switchHint}</p>
      </div>
      <Switch
        id="seasons-enabled"
        checked={settings.data.enabled}
        disabled={set.isPending}
        onCheckedChange={(enabled) =>
          set.mutate(enabled, {
            onSuccess: () => toast.success(enabled ? copy.switchedOn : copy.switchedOff),
            onError: (failure) => toast.error(messageFor(failure)),
          })
        }
      />
    </div>
  );
}

type Errors = Partial<Record<"name" | "starts_on" | "ends_on" | "form", string>>;

/** The details a 409/422 names a field in (`season_overlap` names the day, `duplicate_name` the name). */
function fieldErrors(failure: unknown): Errors {
  if (failure instanceof ApiError && failure.details !== null) {
    const out: Errors = {};

    for (const field of ["name", "starts_on", "ends_on"] as const) {
      const messages = failure.details[field];

      if (Array.isArray(messages) && typeof messages[0] === "string") {
        out[field] = messages[0];
      }
    }

    if (Object.keys(out).length > 0) {
      return out;
    }
  }

  return { form: messageFor(failure) };
}

/** The "add" form without a season; an editable row with one. */
function SeasonForm({ season }: { season?: Season }) {
  const save = useSaveSeason();
  const [name, setName] = useState(season?.name ?? "");
  const [startsOn, setStartsOn] = useState(season?.starts_on ?? "");
  const [endsOn, setEndsOn] = useState(season?.ends_on ?? "");
  const [errors, setErrors] = useState<Errors>({});
  const id = season === undefined ? "season-new" : `season-${season.id}`;

  const submit = (event: FormEvent) => {
    event.preventDefault();
    const found: Errors = {};

    if (name.trim() === "") {
      found.name = ar.validation.required;
    }

    if (startsOn === "") {
      found.starts_on = ar.validation.required;
    }

    if (endsOn !== "" && startsOn !== "" && endsOn < startsOn) {
      found.ends_on = copy.endBeforeStart;
    }

    setErrors(found);

    if (Object.keys(found).length > 0) {
      return;
    }

    save.mutate(
      { id: season?.id, name: name.trim(), starts_on: startsOn, ends_on: endsOn === "" ? null : endsOn },
      {
        onSuccess: () => {
          toast.success(ar.dashboard.saved);

          if (season === undefined) {
            setName("");
            setStartsOn("");
            setEndsOn("");
          }
        },
        onError: (failure) => setErrors(fieldErrors(failure)),
      },
    );
  };

  return (
    <form onSubmit={submit} noValidate className="flex flex-col gap-3" aria-label={season?.name ?? copy.add}>
      {season !== undefined && (
        <div className="flex flex-wrap items-center gap-2 text-sm">
          <Badge variant={season.status === "current" ? "default" : "secondary"} data-testid={`${id}-status`}>
            {copy.status[season.status]}
          </Badge>
          <span className="text-muted-foreground" data-testid={`${id}-range`}>
            {formatDay(season.starts_on)} –{" "}
            {season.effective_ends_on === null ? copy.runsOn : formatDay(season.effective_ends_on)}
            {season.ends_on === null && ` (${copy.open})`}
          </span>
        </div>
      )}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-[2fr_1fr_1fr]">
        <div className="flex min-w-0 flex-col gap-1 text-xs">
          <label htmlFor={`${id}-name`}>{copy.name}</label>
          <Input
            id={`${id}-name`}
            value={name}
            maxLength={60}
            placeholder={season === undefined ? copy.namePlaceholder : undefined}
            aria-invalid={errors.name !== undefined}
            onChange={(event) => setName(event.target.value)}
          />
          {errors.name !== undefined && <FieldError role="alert">{errors.name}</FieldError>}
        </div>
        <div className="flex min-w-0 flex-col gap-1 text-xs">
          <label htmlFor={`${id}-starts`}>{copy.startsOn}</label>
          <Input
            id={`${id}-starts`}
            type="date"
            value={startsOn}
            aria-invalid={errors.starts_on !== undefined}
            onChange={(event) => setStartsOn(event.target.value)}
          />
          {errors.starts_on !== undefined && <FieldError role="alert">{errors.starts_on}</FieldError>}
        </div>
        <div className="flex min-w-0 flex-col gap-1 text-xs">
          <label htmlFor={`${id}-ends`}>{copy.endsOn}</label>
          <Input
            id={`${id}-ends`}
            type="date"
            value={endsOn}
            min={startsOn === "" ? undefined : startsOn}
            aria-invalid={errors.ends_on !== undefined}
            onChange={(event) => setEndsOn(event.target.value)}
          />
          {errors.ends_on !== undefined && <FieldError role="alert">{errors.ends_on}</FieldError>}
        </div>
      </div>
      {errors.form !== undefined && <FieldError role="alert">{errors.form}</FieldError>}
      <div className="flex items-center gap-2">
        <Button type="submit" variant={season === undefined ? "default" : "outline"} disabled={save.isPending}>
          {season === undefined ? copy.add : ar.save}
        </Button>
        {season !== undefined && <DeleteSeason season={season} />}
      </div>
    </form>
  );
}

function DeleteSeason({ season }: { season: Season }) {
  const remove = useDeleteSeason();

  return (
    <AlertDialog>
      <AlertDialogTrigger asChild>
        <Button type="button" variant="ghost" disabled={remove.isPending}>
          <Trash2Icon aria-hidden />
          {copy.delete}
        </Button>
      </AlertDialogTrigger>
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>{copy.deleteTitle(season.name)}</AlertDialogTitle>
          <AlertDialogDescription>{copy.deleteBody}</AlertDialogDescription>
        </AlertDialogHeader>
        <AlertDialogFooter>
          <AlertDialogCancel>{ar.cancel}</AlertDialogCancel>
          <AlertDialogAction
            variant="destructive"
            onClick={() =>
              remove.mutate(season.id, {
                onSuccess: () => toast.success(copy.deleted),
                onError: (failure) => toast.error(messageFor(failure)),
              })
            }
          >
            {copy.delete}
          </AlertDialogAction>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  );
}
