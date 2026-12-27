// Phase 106 part 2: warm starts of the exported web app. Caches ONLY content-hashed static files (the Expo export's
// /_expo/static/... bundles, whose name changes with every build) and the versioned fonts, cache-first. Never API calls,
// never HTML, never the dev server's unhashed bundle. Scripts cached while installing get V8's code cache at once.
const CACHE = "wc-static-v1";
const HASHED = /^\/_expo\/static\/.+-[0-9a-f]{16,}\.(js|css)$/;
const FONTS = /^\/fonts\/v[12]\/[\w-]+\.(ttf|woff2)$/; // Phase 113b: v2 = woff2
const keyOf = (p) => p.replace(/-[0-9a-f]{16,}(\.\w+)$/, "$1"); // same chunk, any build

self.addEventListener("install", (e) => {
  self.skipWaiting();
  e.waitUntil((async () => {
    try {
      const html = await (await fetch("/", { cache: "no-cache" })).text();
      const urls = [...html.matchAll(/src="([^"]+)"/g)].map((m) => m[1]).filter((u) => HASHED.test(u));
      const fonts = [...html.matchAll(/href="(\/fonts\/v[12]\/[^"]+)"/g)].map((m) => m[1]);
      await (await caches.open(CACHE)).addAll([...urls, ...fonts]);
    } catch { /* a warm start simply uses the network */ }
  })());
});
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (u.origin !== location.origin || e.request.method !== "GET" || !(HASHED.test(u.pathname) || FONTS.test(u.pathname))) return;
  e.respondWith((async () => {
    const c = await caches.open(CACHE);
    const hit = await c.match(e.request, { ignoreSearch: true });
    if (hit) return hit;
    const res = await fetch(e.request);
    if (res.ok) {
      const copy = res.clone();
      e.waitUntil((async () => {
        const k = keyOf(u.pathname);
        for (const r of await c.keys()) { const p = new URL(r.url).pathname; if (p !== u.pathname && keyOf(p) === k) await c.delete(r); } // older builds of this chunk
        await c.put(e.request, copy);
      })());
    }
    return res;
  })());
});
