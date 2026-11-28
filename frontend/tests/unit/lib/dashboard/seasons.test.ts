import { describe, expect, it } from "vitest";

import type { Season } from "@/lib/api/types";
import { defaultSeasonId } from "@/lib/dashboard/seasons";

const season = (id: number, status: Season["status"]): Season => ({
  id,
  name: `موسم ${id}`,
  starts_on: "2026-08-01",
  ends_on: null,
  effective_ends_on: null,
  status,
  status_label: status,
});

describe("defaultSeasonId (D114 e)", () => {
  it("takes the season in the URL when it exists", () => {
    expect(defaultSeasonId([season(3, "current"), season(1, "ended")], "1")).toBe(1);
  });

  it("falls back to the current season, then the latest ended, then the first", () => {
    expect(defaultSeasonId([season(4, "upcoming"), season(3, "current")], "99")).toBe(3);
    expect(defaultSeasonId([season(4, "upcoming"), season(2, "ended"), season(1, "ended")], undefined)).toBe(2);
    expect(defaultSeasonId([season(4, "upcoming")], undefined)).toBe(4);
    expect(defaultSeasonId([], undefined)).toBeNull();
  });
});
