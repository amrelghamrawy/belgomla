import { act, renderHook } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { ENTRANCE_MS, motionAllowed, useEntranceMotion } from "@/lib/dashboard/motion";

const original = window.matchMedia;

/** The viewer's motion setting as matchMedia reports it. */
function prefers(noPreference: boolean) {
  window.matchMedia = ((query: string) => ({
    matches: query === "(prefers-reduced-motion: no-preference)" && noPreference,
    media: query,
    onchange: null,
    addEventListener: () => {},
    removeEventListener: () => {},
    addListener: () => {},
    removeListener: () => {},
    dispatchEvent: () => false,
  })) satisfies typeof window.matchMedia;
}

afterEach(() => {
  window.matchMedia = original;
  vi.useRealTimers();
});

describe("motionAllowed", () => {
  it("allows motion when the viewer has no preference", () => {
    prefers(true);

    expect(motionAllowed()).toBe(true);
  });

  it("D116 allows no motion under reduced motion", () => {
    prefers(false);

    expect(motionAllowed()).toBe(false);
  });

  it("allows no motion where matchMedia is missing", () => {
    // @ts-expect-error: a browser (or jsdom) without matchMedia.
    window.matchMedia = undefined;

    expect(motionAllowed()).toBe(false);
  });
});

describe("useEntranceMotion", () => {
  it("D116 animates the first paint only, then draws later changes in place", () => {
    vi.useFakeTimers();
    prefers(true);
    const { result } = renderHook(() => useEntranceMotion());

    expect(result.current).toBe(true);

    act(() => vi.advanceTimersByTime(ENTRANCE_MS));

    expect(result.current).toBe(false);
  });

  it("never animates under reduced motion", () => {
    vi.useFakeTimers();
    prefers(false);
    const { result } = renderHook(() => useEntranceMotion());

    act(() => vi.advanceTimersByTime(ENTRANCE_MS));

    expect(result.current).toBe(false);
  });
});
