// Phase 106 part 2 + Phase 133b (REQ-13329/13330): register public/sw.js, but only in an exported build, where the page loads
// content-hashed bundles. The preview's dev server serves one unhashed bundle, so it registers nothing there. Registered a
// few seconds after launch, so it never competes with the cold start. The URL carries the app bundle's hash (?v=), so each
// deploy installs a new worker that drops the old version's pages. The worker posts "update-ready" when the server has a
// newer version than the page on screen; the app then shows one line with a Refresh button (onUpdateReady).
const listeners = new Set<() => void>();
let ready = false;

export function registerStaticCache() {
  if (typeof navigator === "undefined" || !("serviceWorker" in navigator)) return;
  const entry = document.querySelector('script[src*="/_expo/static/js/web/entry-"]') as HTMLScriptElement | null;
  if (!entry) return;
  const v = (entry.getAttribute("src")?.match(/entry-([0-9a-f]{16,})\.js/) || [])[1] || "v1"; // the app bundle's own hash
  // onmessage (not addEventListener) also starts the client's message queue at once
  navigator.serviceWorker.onmessage = (e: MessageEvent) => {
    if (e.data?.type !== "update-ready" || ready) return;
    ready = true;
    listeners.forEach((f) => f());
  };
  setTimeout(() => { void navigator.serviceWorker.register(`/sw.js?v=${v}`).catch(() => undefined); }, 3000);
  // the worker's message can arrive before this screen listens, so the page also looks itself: is the stored copy of this page
  // (refreshed in the background by the worker) naming another app bundle than the one running?
  const look = async () => {
    if (ready || typeof caches === "undefined") return;
    for (const k of await caches.keys()) {
      if (k !== `wc-shell-${v}`) continue; // only this version's own pages (an older version's cache may hold older pages)
      const hit = await (await caches.open(k)).match(location.pathname);
      const other = hit ? ((await hit.text()).match(/entry-([0-9a-f]{16,})\.js/) || [])[1] : undefined;
      if (other && other !== v && !ready) { ready = true; listeners.forEach((f) => f()); }
    }
  };
  for (const ms of [8000, 30000, 120000]) setTimeout(() => { void look().catch(() => undefined); }, ms);
  // Phase 133c (REQ-13342): after the first idle, the worker stores every route chunk (not on save-data / 2g / offline)
  setTimeout(() => {
    const n = navigator as Navigator & { connection?: { saveData?: boolean; effectiveType?: string } };
    if (n.onLine === false || n.connection?.saveData || /(^|-)2g$/.test(n.connection?.effectiveType ?? "")) return;
    const idle = (f: () => void) => ("requestIdleCallback" in window ? (window as Window & { requestIdleCallback: (f: () => void) => void }).requestIdleCallback(f) : setTimeout(f, 0));
    idle(() => { void navigator.serviceWorker.ready.then((r) => r.active?.postMessage({ type: "precache", entry: entry.getAttribute("src") })); });
  }, 30000);
}

export function onUpdateReady(f: () => void) {
  if (ready) f();
  listeners.add(f);
  return () => { listeners.delete(f); };
}
