import React, { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import { useFocusEffect, useIsFocused } from "expo-router";
import { useReducedMotion } from "react-native-reanimated";
import { STILL, shineMoves, useShineLevel } from "@/src/jl/analysis/smooth";
import { ARENA } from "@/src/jl/arenaMode";

// Endless decoration (glitter rings, floating art, twinkles, clocks that tick every second) belongs to the screen the
// student is looking at. A screen covered by another one (the lobby under a match, Home under a test) stays mounted, so
// without this its animations and timers kept running behind the match and took frames away from it.
const InFront = createContext(true);

/** Put around a screen: everything inside learns whether that screen is the one in front. */
export function ScreenMotion({ children }: { children: React.ReactNode }) {
  const [front, setFront] = useState(true);
  const seen = useRef(true);
  // Coming back into view, the endless motion starts again once the screen is drawn (Phase 23, Q-152); leaving, it
  // rests a moment later, so the next screen draws first (Q-162).
  useFocusEffect(useCallback(() => {
    seen.current = true;
    const t = setTimeout(() => setFront(true), 300);
    return () => { clearTimeout(t); seen.current = false; setTimeout(() => { if (!seen.current) setFront(false); }, 700); };
  }, []));
  return <InFront.Provider value={front}>{children}</InFront.Provider>;
}

/** Put around a part of a screen that stays mounted while it is hidden (a pane of a tab): its endless motion rests while `on` is false. */
export function MotionWhile({ on, children }: { on: boolean; children: React.ReactNode }) {
  const front = useContext(InFront);
  return <InFront.Provider value={front && on}>{children}</InFront.Provider>;
}

/** False while this screen is covered by another screen. */
export const useScreenInFront = () => useContext(InFront);

/** True when a celebration or a pop-in takes its calm form (the one made for Reduce Motion): Reduce Motion is on, or
 *  this phone cannot move anything smoothly (Smooth Mode's lowest level, src/analysis/smooth.ts). */
export function useLowMotion() {
  // Phase 133b owner decision (REQ-13336): one look for every device - Rapid Fire's endless loops always rest at their
  // static picture (the still tier), whatever the phone. Hooks stay called in the same order.
  useReducedMotion();
  useShineLevel();
  return true;
}

/** True when endless motion must rest: the screen is covered, Reduce Motion is on, or this phone cannot keep up. */
export function useStill() {
  const low = useLowMotion();
  return !useContext(InFront) || low;
}

/** For the lobby of Rapid Fire. Smooth Mode looks at the frames only while a Shine moves, and the browser copy of
 *  Rapid Fire (/api/arena) has no Home and so no Shine: a slow device was never noticed there. In that copy the lobby
 *  says "I am moving" the way a Shine does, while it is in front and not resting. In the app nothing changes: Home's
 *  Shines do this there. */
export function useArenaFrameWatch() {
  const still = useStill();
  useEffect(() => (ARENA && !still ? shineMoves() : undefined), [still]);
}

/** Phase 23 (Q-152): a screen's refresh on coming into view waits until the screen is drawn (about 350 ms), so the arena
 *  paints at once and its lists catch up a moment later. Same as useFocusEffect otherwise; cleaned up on blur. */
export function useFocusSoon(effect: () => void | (() => void), deps: React.DependencyList) {
  const run = useRef(effect);
  useEffect(() => { run.current = effect; });
  const focused = useIsFocused();
  useEffect(() => {
    if (!focused) return;
    let undo: void | (() => void);
    const t = setTimeout(() => { undo = run.current(); }, 350);
    return () => { clearTimeout(t); if (typeof undo === "function") undo(); };
  }, [focused, ...deps]); // eslint-disable-line react-hooks/exhaustive-deps
}
