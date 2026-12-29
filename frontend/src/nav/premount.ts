// Phase 106 part 3 (S4/S7): Home pre-builds its likely next screens while the phone is idle (Expo Router's
// router.prefetch, i.e. a React Navigation preload). It does one screen per idle moment, at low priority, and stops at
// the first touch or key. Opening one of them then reveals a tree that is already built. At most four stack screens
// all read-only (no live duel or score-writing screens). A screen is pre-built again only after
// it has been opened (opening it used up the preloaded copy). Tab roots are not pre-built: on the web a preloaded tab
// mounts as if focused (the Quiz arena's daily pop-up would open over Home, and its scene would catch taps).
import { router } from "expo-router";
import { Platform } from "react-native";

type Nav = { getRootState?: () => { preloadedRoutes?: { name: string }[] } | undefined } | null;
let nav: Nav = null;
/** The root navigation ref (Home passes useNavigationContainerRef()), to check what is really pre-built: a browser back
 *  rebuilds the stack from the URL and can drop the preloaded copies. */
export function premountNav(n: Nav) { nav = n; }
const routeName = (href: string) => {
  const p = href.split("?")[0].replace(/^\//, "");
  if (p.startsWith("subject/")) return "subject/[subject]";
  return p === "colleges" || p === "match" ? `${p}/index` : p;
};
const isBuilt = (href: string) => !!nav?.getRootState?.()?.preloadedRoutes?.some((r) => r.name === routeName(href));

type Idle = { requestIdleCallback?: (f: () => void, o?: { timeout: number }) => number; cancelIdleCallback?: (h: number) => void };
const g = globalThis as Idle;
let queue: string[] = [];
let handle: number | ReturnType<typeof setTimeout> | undefined;
const built = new Set<string>();
const base = (href: string) => href.split("?")[0];

function cancel() {
  if (handle === undefined) return;
  if (g.cancelIdleCallback && typeof handle === "number") g.cancelIdleCallback(handle);
  else clearTimeout(handle as ReturnType<typeof setTimeout>);
  handle = undefined;
}
function step() {
  handle = undefined;
  const href = queue.shift();
  if (!href) return;
  if (!built.has(base(href)) || !isBuilt(href)) {
    built.add(base(href));
    try { router.prefetch(href as never); } catch { /* before the first render or an unknown route: skip */ }
  }
  schedule(600);
}
function schedule(wait: number) {
  cancel();
  if (!queue.length) return;
  handle = setTimeout(() => { handle = g.requestIdleCallback ? g.requestIdleCallback(step, { timeout: 2500 }) : setTimeout(step, 50); }, wait);
}

let listening = false;
function stopOnInput() {
  if (listening || typeof addEventListener !== "function") return;
  listening = true;
  const stop = () => { queue = []; cancel(); };
  for (const t of ["pointerdown", "keydown", "touchstart", "wheel"]) addEventListener(t, stop, { capture: true, passive: true });
}

/** Home calls this while it is focused: pre-build these, one per idle moment (starting after `delay` ms). */
export function premount(hrefs: string[], delay = 1500) {
  if (Platform.OS !== "web") return; // phones: not until it has been timed on a device (react-native-screens preloads)
  // Phase 133b (REQ-13328): no background downloads when the phone asks to save data or is offline
  const n = typeof navigator !== "undefined" ? (navigator as Navigator & { connection?: { saveData?: boolean; effectiveType?: string } }) : undefined;
  if (n && (n.onLine === false || n.connection?.saveData || /(^|-)2g$/.test(n.connection?.effectiveType ?? ""))) return;
  stopOnInput();
  queue = hrefs.filter((h) => !built.has(base(h)) || !isBuilt(h));
  // never in the first 4 s after launch: that is the start's own tail (art, images, first scrolls)
  schedule(Math.max(delay, 4000 - (typeof performance !== "undefined" ? performance.now() : 0)));
}
export function stopPremount() { queue = []; cancel(); }
/** The route changed (root layout): a pre-built screen that was opened is used up, so build it again next time. */
export function premountSawPath(path: string) { if (built.has(path)) built.delete(path); }
