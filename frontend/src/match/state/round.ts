// Phase 94c (rules 2.0.0, UI v5): what the play screen renders for a timed round, plus the small helpers around the
// REAL engine round (src/match/engine v2: startRound / step / tick / finishRound). The 94c local adapter is gone: lives,
// time-outs, undo, hint, tiles left, stars and the time bonus all come from the engine's Round, and the verified score,
// stars, best and next level from POST /sessions/{id}/finish.
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { AppState } from "react-native";

import { type Event } from "@/src/match/engine";

export type StatusKind = "start" | "moved" | "matched" | "trap" | "life" | "time" | "hint" | "undo";
export type Status = { key: number; kind: StatusKind; title: string };
export type Stars = 0 | 1 | 2 | 3;
/** The round's end as shown: the server-verified values when verified, else the phone's (practice / unverified). */
export type RoundOutcome = { outcome: "cleared" | "failed"; stars: Stars; score: number; timeBonus: number; best: number; nextLevel: number; livesLost: number; leftS: number;
  verified: boolean; client: { score: number; stars: Stars }; error?: string; bonusCapped?: boolean /* 3.0.0: the bonus hit its pair-points cap */ };

export const STATUS: Record<StatusKind, string> = { start: "READY", moved: "TILE MOVED", matched: "MATCHED!", trap: "TRAP", life: "LIFE LOST", time: "+15s", hint: "HINT", undo: "UNDONE" };
export const tipFor = (_level?: number) => "Match each fact to its formula"; // v5.3: colours never hint, at any level

/** The status line for one move's events (the most telling one wins). */
export function statusOf(events: Event[]): StatusKind {
  if (events.some((e) => e.t === "rescue")) return "life";
  if (events.some((e) => e.t === "trap")) return "trap";
  if (events.some((e) => e.t === "merge" || e.t === "complete")) return "matched";
  return "moved";
}

/** Offline practice only: a local deck pick (the server's rotation picks it online) - `cap` sets nearest the level. */
export { localDeck } from "@/src/match/engine"; // Phase 137: moved next to the engine so the headless level test can use it

/** The app is in the foreground (the clock stops in the background). */
export function useAppActive() {
  const [on, setOn] = useState(AppState.currentState !== "background");
  useEffect(() => { const sub = AppState.addEventListener("change", (s) => setOn(s === "active")); return () => sub.remove(); }, []);
  return on;
}

/** The round's running time in whole ms: counts only while `running` (pause, help, coach and background stop it), so the
 *  deltas logged to the server are exactly the time the player could act. `add` advances it (dev auto-play only). */
export function useRunClock(running: boolean) {
  const acc = useRef(0), since = useRef<number | null>(null);
  useEffect(() => {
    if (!running) return;
    since.current = performance.now();
    return () => { if (since.current !== null) acc.current += performance.now() - since.current; since.current = null; };
  }, [running]);
  const now = useCallback(() => Math.floor(acc.current + (since.current === null ? 0 : performance.now() - since.current)), []);
  const reset = useCallback(() => { acc.current = 0; if (since.current !== null) since.current = performance.now(); }, []);
  const add = useCallback((ms: number) => { acc.current += ms; }, []);
  return useMemo(() => ({ now, reset, add }), [now, reset, add]); // stable: callers list it as a dependency
}
