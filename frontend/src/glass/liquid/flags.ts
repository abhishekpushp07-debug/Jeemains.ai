// Phase 63a: what the Liquid Glass material may use on this device, as one tiny store (no provider needed).
// - Reduce Transparency (iOS setting; web: prefers-reduced-transparency) → solid tinted surfaces (REQ-6305).
// - Dev flag (QA, JRN-6306/6307): `?glass=noblur` or `?glass=solid` on the web URL (remembered in localStorage
//   "witcards.dev.glass"; `?glass=auto` clears it), or setLiquidDevFlag() on a phone.
// - Real blur: iOS 26+ native Liquid Glass (expo-glass-effect), older iOS expo-blur, Android 12+ expo-blur
//   (dimezisBlurViewSdk31Plus, needs a blur target), web backdrop-filter when the browser supports it.
import { isGlassEffectAPIAvailable, isLiquidGlassAvailable } from "expo-glass-effect";
import { useSyncExternalStore } from "react";
import { AccessibilityInfo, Platform } from "react-native";

export type DevGlass = "auto" | "noblur" | "solid";
const KEY = "witcards.dev.glass";
const WEB = Platform.OS === "web" && typeof window !== "undefined";

const safe = (f: () => boolean) => { try { return f(); } catch { return false; } };
/** iOS 26+: the native Liquid Glass view is available. */
export const NATIVE_GLASS = Platform.OS === "ios" && safe(() => isLiquidGlassAvailable() && isGlassEffectAPIAvailable());
/** The platform can draw a real backdrop blur (Android: 12+, the SDK 31 blur; web: backdrop-filter). */
export const CAN_BLUR = Platform.OS === "ios" ? true
  // Phase 106 (REQ-10607): Android draws the frosted tint + gloss, never a live BlurView (each live blur re-renders the whole
  // tab screen behind the bar every frame; that was the scroll jank on mid phones). Was: Number(Platform.Version) >= 31.
  : Platform.OS === "android" ? false
    : WEB && safe(() => typeof CSS !== "undefined" && (CSS.supports("backdrop-filter", "blur(2px)") || CSS.supports("-webkit-backdrop-filter", "blur(2px)")));

function readDev(): DevGlass {
  if (!WEB) return "auto";
  try {
    const q = new URLSearchParams(window.location.search).get("glass");
    if (q === "noblur" || q === "solid") localStorage.setItem(KEY, q);
    else if (q === "auto") localStorage.removeItem(KEY);
    const v = localStorage.getItem(KEY);
    return v === "noblur" || v === "solid" ? v : "auto";
  } catch { return "auto"; }
}

type State = { reduceTransparency: boolean; dev: DevGlass };
let state: State = { reduceTransparency: false, dev: readDev() };
const subs = new Set<() => void>();
const set = (p: Partial<State>) => { const n = { ...state, ...p }; if (n.reduceTransparency === state.reduceTransparency && n.dev === state.dev) return; state = n; subs.forEach((f) => f()); };

let started = false;
function start() {
  if (started) return;
  started = true;
  if (WEB) {
    const m = safe(() => typeof window.matchMedia === "function") ? window.matchMedia("(prefers-reduced-transparency: reduce)") : null;
    if (m) { set({ reduceTransparency: m.matches }); m.addEventListener?.("change", (e) => set({ reduceTransparency: e.matches })); }
    return;
  }
  AccessibilityInfo.isReduceTransparencyEnabled?.().then((v) => set({ reduceTransparency: !!v })).catch(() => {});
  AccessibilityInfo.addEventListener?.("reduceTransparencyChanged", (v: boolean) => set({ reduceTransparency: !!v }));
}

const subscribe = (f: () => void) => { start(); subs.add(f); return () => { subs.delete(f); }; };
const snap = () => state;

/** Reduce Transparency + the dev glass flag, live. */
export const useLiquidFlags = () => useSyncExternalStore(subscribe, snap, snap);

/** QA: force the blur-off or solid fallback (or "auto"). */
export function setLiquidDevFlag(v: DevGlass) {
  if (WEB) safe(() => { if (v === "auto") localStorage.removeItem(KEY); else localStorage.setItem(KEY, v); return true; });
  set({ dev: v });
}
