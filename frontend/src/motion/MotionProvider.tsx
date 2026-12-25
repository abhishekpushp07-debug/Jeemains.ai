// Motion (pocket i) + Smooth Mode base (pocket j).
// - Reduce Motion (phone / browser setting): everything stays still, lenses jump instead of gliding.
// - Smooth Mode: a short frame-rate probe after start. Slow → drop live blur (still glass). Still slow → stop decorative motion.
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

const MotionContext = createContext<Motion>({ reduceMotion: false, animate: true, blur: true, decor: true, smoothLevel: 0, appActive: true });
export const useMotion = () => useContext(MotionContext);

/** Phase 105 (REQ-10503): the automatic low-end tier. On the web the browser's own hints (≤ 2 GB memory or ≤ 4 cores) mean a
 *  low-end phone from the first frame: Smooth Mode starts at level 2 (no live blur, static ring bands, no decorative
 *  loops; layout and art unchanged). Everywhere else the measured frame budget below (the probe) is the tier. */
const nav = typeof navigator !== "undefined" ? (navigator as Navigator & { deviceMemory?: number }) : undefined;
export const LOW_END_HINT = Platform.OS === "web" && !!nav && ((nav.deviceMemory ?? 8) <= 2 || (nav.hardwareConcurrency ?? 8) <= 4);

const PROBE_MS = 1200;
const SLOW_FPS = 45;

/** Average frames per second over `ms`, or null when the app is not in front (results would be meaningless). */
function probeFps(ms: number): Promise<number | null> {
  return new Promise((resolve) => {
    if (AppState.currentState !== "active" || typeof requestAnimationFrame !== "function") return resolve(null);
    const hidden = () => typeof document !== "undefined" && document.visibilityState === "hidden";
    if (hidden()) return resolve(null);
    let frames = 0;
    const start = Date.now();
    const tick = () => {
      frames += 1;
      const spent = Date.now() - start;
      if (spent < ms) requestAnimationFrame(tick);
      else resolve(hidden() ? null : (frames * 1000) / spent);
    };
    requestAnimationFrame(tick);
  });
}

export function MotionProvider({ children }: { children: React.ReactNode }) {
  const [reduceMotion, setReduceMotion] = useState(false);
  const [smoothLevel, setSmoothLevel] = useState<0 | 1 | 2>(LOW_END_HINT ? 2 : 0);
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

  useEffect(() => {
    let alive = true;
    if (LOW_END_HINT) return; // already at the lowest level
    const run = async () => {
      await new Promise((r) => setTimeout(r, 1500)); // let the first screen settle
      const first = await probeFps(PROBE_MS);
      if (!alive || first === null || first >= SLOW_FPS) return;
      setSmoothLevel(1); // drop live blur first
      await new Promise((r) => setTimeout(r, 800));
      const second = await probeFps(PROBE_MS);
      if (alive && second !== null && second < SLOW_FPS) setSmoothLevel(2); // then the decorative motion
    };
    void run();
    return () => { alive = false; };
  }, []);

  const value = useMemo<Motion>(() => ({
    reduceMotion,
    animate: !reduceMotion,
    blur: smoothLevel < 1,
    decor: !reduceMotion && smoothLevel < 2,
    smoothLevel,
    appActive,
  }), [reduceMotion, smoothLevel, appActive]);

  return <MotionContext.Provider value={value}>{children}</MotionContext.Provider>;
}
