// Phase 75: what the splash hand-off and the Home header wordmark share. While the splash's ruby word is flying into
// the header, the header's own wordmark is hidden (no double logo); the header reports where its wordmark sits.
import { useSyncExternalStore } from "react";

export type Rect = { x: number; y: number; w: number; h: number };
let hidden = true; // until the launch hand-off has finished (or decided not to fly)
let target: Rect | null = null;
const subs = new Set<() => void>();
const emit = () => subs.forEach((f) => f());
const subscribe = (f: () => void) => { subs.add(f); return () => { subs.delete(f); }; };

// Safety net: never keep the header word hidden past the splash's worst case.
setTimeout(() => { if (hidden) { hidden = false; emit(); } }, 4000);

export function showHeaderWordmark() { if (hidden) { hidden = false; emit(); } }
export function setHeaderTarget(r: Rect) { target = r; emit(); }
export function getHeaderTarget() { return target; }
export function onHeaderTarget(f: () => void) { return subscribe(f); }
export function useHeaderWordmarkHidden() { return useSyncExternalStore(subscribe, () => hidden, () => hidden); }
