// Phase 106 (REQ-10601…10604): the real-phone speed meter. Anonymous, sparse, silent.
// One random session id per app run (never the guest id); samples go out in one small batch at most once a minute, on
// idle, to POST /api/perf/v1/beacon. Any failure drops the batch. Frames are only sampled in short windows (700 ms after a
// navigation, and while a scroll is moving), so the meter costs nothing while the app is idle.
import Constants from "expo-constants";
import { AppState, Platform } from "react-native";

const WEB = Platform.OS === "web";
const BASE = process.env.EXPO_PUBLIC_BACKEND_URL;
const session = Math.random().toString(36).slice(2) + Date.now().toString(36);
const t0 = Date.now(); // ~ the JS start of this run (web: performance.timeOrigin is used instead)
const S = { start: null as null | { kind: "cold" | "warm"; ms: number }, taps: [] as number[], opens: [] as number[], total: 0, janky: 0, fps: [] as number[], longest: 0, api: [] as number[],
  screens: [] as { s: string; ms: number; net: number; kb: number }[] };
// Phase 133b (REQ-13322): a screen name is the route's first segment only ("/subject", "/chapter"), never an id or a name
const screenName = (p: string) => (p.split("?")[0].split("/").slice(0, 2).join("/") || "/").slice(0, 40);
let started = false, lastSent = 0, dirty = false, lastTouch = 0, warmAt = 0;

const now = () => (WEB ? performance.now() : Date.now() - t0);
const push = (a: number[], v: number) => { if (a.length < 200 && Number.isFinite(v)) a.push(Math.round(v)); dirty = true; };

/** frames for `ms` (one window at a time): janky share for S7, longest frame as the native stand-in for long tasks */
let windowEnd = 0, framing = false;
function sampleFrames(ms: number, onDone?: (fps: number) => void) {
  windowEnd = Math.max(windowEnd, now() + ms);
  if (framing) return;
  framing = true;
  let last = now(), n = 0, sum = 0;
  const f = () => {
    const t = now(), d = t - last; last = t; n++; sum += d;
    S.total++; if (d > 20) S.janky++;
    if (!WEB && d > S.longest) S.longest = Math.round(d);
    if (t < windowEnd) requestAnimationFrame(f);
    else { framing = false; dirty = true; if (onDone && sum > 400) onDone((n / sum) * 1000); }
  };
  requestAnimationFrame(f);
}

/** Home is on screen and usable (called by Home after its first frame) - S1 / S2 */
export function markHomeReady() {
  if (S.start) return;
  if (WEB) {
    const nav = performance.getEntriesByType("navigation")[0] as PerformanceNavigationTiming | undefined;
    const code = performance.getEntriesByType("resource").find((e) => /\/entry-[^/]*\.js|index\.bundle/.test(e.name)) as PerformanceResourceTiming | undefined;
    S.start = { kind: code && code.transferSize === 0 && code.decodedBodySize > 0 ? "warm" : "cold", ms: Math.round(performance.now() - (nav ? 0 : 0)) };
  } else S.start = { kind: warmAt ? "warm" : "cold", ms: warmAt ? Date.now() - warmAt : Date.now() - t0 };
  dirty = true;
}

/** a route changed: tap -> the new screen's first frame (S4), and frames for the transition (S7) */
export function markScreenOpen() {
  const tap = lastTouch;
  const screen = screenName(WEB && typeof location !== "undefined" ? location.pathname : lastScreen);
  requestAnimationFrame(() => requestAnimationFrame(() => {
    if (!tap || now() - tap >= 5000) return;
    const ms = now() - tap;
    push(S.opens, ms);
    // the per-screen breakdown: API wait (tap -> last API answer that started in the open) and bytes, read 3 s later
    setTimeout(() => {
      let net = 0, kb = 0;
      if (WEB) for (const e of performance.getEntriesByType("resource") as PerformanceResourceTiming[]) {
        if (!/\/api\//.test(e.name) || /perf\/v1|\/art\/|\/svg\//.test(e.name) || e.startTime < tap || e.startTime > tap + ms) continue;
        net = Math.max(net, e.responseEnd - tap); kb += (e.transferSize || 0) / 1024;
      }
      if (S.screens.length < 50) S.screens.push({ s: screen, ms: Math.round(ms), net: Math.round(net), kb: Math.round(kb * 10) / 10 });
      dirty = true;
    }, 3000);
  }));
  sampleFrames(700);
}

// Phase 107 (REQ-10710): anonymous crash counts ride the next batch - error name + screen only, never a message or stack
const crashes: { name: string; screen: string; surface: string; build: string }[] = [];
let lastScreen = "?";
export function setPerfScreen(p: string) { lastScreen = p.slice(0, 60); }
export function recordCrash(e: unknown) {
  if (crashes.length >= 10) return;
  const name = (e instanceof Error ? e.name : typeof e === "string" ? "Error" : "Unknown").slice(0, 80);
  crashes.push({ name, screen: WEB && typeof location !== "undefined" ? location.pathname.slice(0, 60) : lastScreen, surface: WEB ? "web" : "native", build: String(Constants.expoConfig?.version ?? "") });
  dirty = true;
}

function send() {
  if (!BASE || !dirty) return;
  const body = {
    session, surface: WEB ? "web" : "native", channel: __DEV__ || /preview/.test(BASE) ? "preview" : "production",
    build: String(Constants.expoConfig?.version ?? "") + (Constants.nativeBuildVersion ? `+${Constants.nativeBuildVersion}` : ""),
    device: WEB ? { model: (navigator.userAgent.match(/\(([^;)]+;[^;)]+)/)?.[1] ?? "").slice(0, 60), os: "web", memory_gb: (navigator as Navigator & { deviceMemory?: number }).deviceMemory, cores: navigator.hardwareConcurrency, width: window.innerWidth }
      : { model: String((Platform.constants as { Model?: string }).Model ?? Platform.OS), os: `${Platform.OS} ${Platform.Version}` },
    start: S.start, taps: S.taps.splice(0), opens: S.opens.splice(0), frames: { total: S.total, janky: S.janky, scroll_fps: S.fps.splice(0) }, longest: S.longest, api: S.api.splice(0), screens: S.screens.splice(0), crashes: crashes.splice(0),
  };
  S.total = 0; S.janky = 0; S.longest = 0; dirty = false; lastSent = Date.now();
  try {
    const json = JSON.stringify(body);
    if (WEB && navigator.sendBeacon) navigator.sendBeacon(`${BASE}/api/perf/v1/beacon`, new Blob([json], { type: "text/plain" })); // a "simple" request: no CORS pre-check (the server reads JSON from any type)
    else void fetch(`${BASE}/api/perf/v1/beacon`, { method: "POST", headers: { "content-type": "application/json" }, body: json }).catch(() => undefined);
  } catch { /* REQ-10604: dropped */ }
}

/** once, from the root layout */
export function startPerfMeter() {
  if (started || !BASE || (Platform.OS !== "web" && !__DEV__)) return; // Phase 144 REQ-14403: no speed samples from release native builds
  started = true;
  try {
    if (WEB) {
      const po = (type: string, cb: (e: PerformanceEntry & { duration: number; interactionId?: number }) => void, extra = {}) => {
        try { new PerformanceObserver((l) => l.getEntries().forEach((e) => cb(e as never))).observe({ type, buffered: true, ...extra } as PerformanceObserverInit); } catch { /* unsupported */ }
      };
      po("longtask", (e) => { if (e.duration > S.longest) S.longest = Math.round(e.duration); dirty = true; });
      const seen = new Map<number, number>();
      po("event", (e) => { if (e.interactionId) seen.set(e.interactionId, Math.max(seen.get(e.interactionId) ?? 0, e.duration)); }, { durationThreshold: 16 });
      po("resource", (e) => { if (/\/api\//.test(e.name) && !/perf\/v1/.test(e.name)) push(S.api, (e as PerformanceResourceTiming).responseEnd - e.startTime); });
      let taps = 0;
      addEventListener("pointerdown", () => { lastTouch = now(); taps++; }, { capture: true, passive: true });
      // taps: every interaction's input -> next paint; taps under the 16 ms reporting floor count as 16
      setInterval(() => { const v = [...seen.values()]; seen.clear(); v.forEach((d) => push(S.taps, d)); for (let i = v.length; i < taps; i++) push(S.taps, 16); taps = 0; }, 5000);
      let scrollEnd = 0;
      addEventListener("scroll", () => { const t = now(); if (t > scrollEnd) sampleFrames(800, (fps) => push(S.fps, fps)); scrollEnd = t + 800; }, { capture: true, passive: true });
      addEventListener("pagehide", send);
    } else {
      AppState.addEventListener("change", (s) => { if (s === "active") { warmAt = Date.now(); S.start = null; } else if (s === "background") send(); });
    }
    setInterval(() => {
      if (Date.now() - lastSent < 60_000) return;
      const go = () => send();
      const ric = (globalThis as { requestIdleCallback?: (f: () => void) => void }).requestIdleCallback;
      if (ric) ric(go); else setTimeout(go, 0);
    }, 15_000);
  } catch { /* the meter never breaks the app */ }
}

/** native touch start (the root view's onTouchStart) */
export function markTouch() { lastTouch = now(); }
