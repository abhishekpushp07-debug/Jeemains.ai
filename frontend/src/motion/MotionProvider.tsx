// Motion (pocket i). Phase 133b owner decision (REQ-13336..13340): ONE look for every device - "same look me simple kr do,
// animations hta do". No live backdrop blur (static look-alike glass layers), no decorative or looping motion; only functional
// motion stays (press feedback, the Match snap/drag, RF flash, timers/progress, sheets). The old Smooth Mode probe is gone:
// every device now gets what its level 2 drew, and nothing switches mid-session.
// - Reduce Motion (phone / browser setting): everything stays still, lenses jump instead of gliding (unchanged).
import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { AccessibilityInfo, AppState, Platform } from "react-native";

type Motion = {
  reduceMotion: boolean;
  /** Functional transitions (lens glide, entrance). Off under Reduce Motion. */
  animate: boolean;
  /** Live blur on the few large surfaces. Off in Smooth Mode level ≥ 1. */
  blur: boolean;
  /** Decorative loops (orb sheen, dial drift). Off under Reduce Motion or Smooth Mode level 2. */
  decor: boolean;
  smoothLevel: 0 | 1 | 2;
  /** The app is in front (loops pause in the background). */
  appActive: boolean;
};

const MotionContext = createContext<Motion>({ reduceMotion: false, animate: true, blur: false, decor: false, smoothLevel: 2, appActive: true });
export const useMotion = () => useContext(MotionContext);
/** Phase 133b (REQ-13336): decorative loops, shimmers and entrance staggers never run (one static look for every device). */
export const LOOPS = false;

/** Phase 105 (REQ-10503): the automatic low-end tier. On the web the browser's own hints (≤ 2 GB memory or ≤ 4 cores) mean a
 *  low-end phone from the first frame: Smooth Mode starts at level 2 (no live blur, static ring bands, no decorative
 *  loops; layout and art unchanged). Everywhere else the measured frame budget below (the probe) is the tier. */
const nav = typeof navigator !== "undefined" ? (navigator as Navigator & { deviceMemory?: number }) : undefined;
export const LOW_END_HINT = Platform.OS === "web" && !!nav && ((nav.deviceMemory ?? 8) <= 2 || (nav.hardwareConcurrency ?? 8) <= 4);


export function MotionProvider({ children }: { children: React.ReactNode }) {
  const [reduceMotion, setReduceMotion] = useState(false);
  const [appActive, setAppActive] = useState(AppState.currentState !== "background");

  useEffect(() => {
    const sub = AppState.addEventListener("change", (s) => setAppActive(s === "active"));
    return () => sub.remove();
  }, []);

  useEffect(() => {
    let alive = true;
    AccessibilityInfo.isReduceMotionEnabled().then((v) => alive && setReduceMotion(!!v)).catch(() => {});
    const sub = AccessibilityInfo.addEventListener("reduceMotionChanged", (v) => setReduceMotion(!!v));
    return () => { alive = false; sub?.remove?.(); };
  }, []);

  const value = useMemo<Motion>(() => ({
    reduceMotion,
    animate: !reduceMotion,
    blur: false, // REQ-13338: static look-alike glass everywhere
    decor: false, // REQ-13336: no decorative / looping motion anywhere
    smoothLevel: 2,
    appActive,
  }), [reduceMotion, appActive]);

  return <MotionContext.Provider value={value}>{children}</MotionContext.Provider>;
}
