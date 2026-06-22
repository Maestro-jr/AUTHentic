// Survivor Score — the habit/pride mechanic. Local-storage first (no accounts yet, per M1).
// Every scam a user spots and survives builds a streak. See docs/VISION.md §3.

import type { Verdict } from "./types";

const KEY = "authentic.survivor.v1";

export interface SurvivorState {
  analyzed: number; // total messages dissected
  caught: number; // DANGER / SUSPICIOUS verdicts spotted
  safe: number; // SAFE verdicts
  lastAt: string | null;
}

const EMPTY: SurvivorState = { analyzed: 0, caught: 0, safe: 0, lastAt: null };

export function loadSurvivor(): SurvivorState {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return { ...EMPTY };
    return { ...EMPTY, ...(JSON.parse(raw) as Partial<SurvivorState>) };
  } catch {
    return { ...EMPTY };
  }
}

export function recordVerdict(verdict: Verdict): SurvivorState {
  const s = loadSurvivor();
  s.analyzed += 1;
  if (verdict === "SAFE") s.safe += 1;
  else s.caught += 1;
  s.lastAt = new Date().toISOString();
  try {
    localStorage.setItem(KEY, JSON.stringify(s));
  } catch {
    /* storage may be unavailable (private mode) — score is best-effort */
  }
  return s;
}

// A friendly "harder to fool than X% of users" line. Heuristic until we have real aggregates.
export function survivorBlurb(s: SurvivorState): string {
  if (s.caught === 0) return "Spot your first scam to start your streak.";
  const pct = Math.min(99, 50 + s.caught * 3);
  return `You've spotted ${s.caught} scam${s.caught === 1 ? "" : "s"} — harder to fool than ${pct}% of people.`;
}
