"use client";

import { useEffect, useState } from "react";

/** How long a chart's entrance may take before later renders stop animating (the longest is a ring's 1.2s). */
export const ENTRANCE_MS = 1500;

/** Whether the viewer allows motion; false where matchMedia is missing (tests, old browsers): no motion by default. */
export function motionAllowed(): boolean {
  return (
    typeof window !== "undefined" &&
    typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-reduced-motion: no-preference)").matches
  );
}

/**
 * D116 e: a chart animates on its first paint only (a line draws from the oldest day, columns grow), never on a
 * refetch, a filter change or a period change, and never under reduced motion. True from mount for ENTRANCE_MS,
 * then false for good, so data that changes later is drawn in place.
 */
export function useEntranceMotion(): boolean {
  const [on, setOn] = useState(motionAllowed);

  useEffect(() => {
    if (!on) {
      return;
    }

    const timer = window.setTimeout(() => setOn(false), ENTRANCE_MS);

    return () => window.clearTimeout(timer);
  }, [on]);

  return on;
}
