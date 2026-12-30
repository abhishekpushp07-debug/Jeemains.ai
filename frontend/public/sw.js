// Phase 106 part 2 + Phase 133b (REQ-13329/13330): the web service worker of the exported app.
// - static (wc-static-v1): content-hashed /_expo/static bundles + versioned fonts, cache-first (a new build has new names;
//   an older build of the same chunk is deleted when its successor is stored).
// - shell (wc-shell-<v>): the HTML pages. A navigation is answered from the shell at once (repeat visits and offline open
//   without the network) and refreshed in the background. When the fresh page names a different app bundle, every open tab
//   gets {type: "update-ready"}: the app shows one line "Naya version aa gaya" with a Refresh button. Nothing reloads by
//   itself, so there is no reload loop; the next launch opens the new version (at most one launch on the old one).
// - data (wc-data-v1): public API GETs (Cache-Control: public), network first, the stored copy only when offline.
// - img (wc-img-v1): API images and figures (immutable URLs), cache-first, capped.
// <v> is the app bundle's hash, from the registration URL (/sw.js?v=...). Activating deletes every other shell cache.
const V = new URL(self.location).searchParams.get("v") || "v1";
const STATIC = "wc-static-v1", SHELL = "wc-shell-" + V, DATA = "wc-data-v1", IMG = "wc-img-v1";
const KEEP = new Set([STATIC, SHELL, DATA, IMG]);
const HASHED = /^\/_expo\/static\/.+-[0-9a-f]{16,}\.(js|css)$/;
const FONTS = /^\/fonts\/v[12]\/[\w-]+\.(ttf|woff2)$/; // Phase 113b: v2 = woff2
const IMAGES = /^\/api\/(art\/v1\/|stories\/svg\/|colleges\/img\/|rf\/art\/|rf\/pictures\/|witcards\/fig\/|store\/|cups\/)/;
const NEVER = /^\/api\/(perf|telemetry|health|llm|fast)\b/;
const keyOf = (p) => p.replace(/-[0-9a-f]{16,}(\.\w+)$/, "$1"); // same chunk, any build
const entryOf = (html) => (html.match(/src="(\/_expo\/static\/js\/web\/entry-[0-9a-f]+\.js)"/) || [])[1] || "";

self.addEventListener("install", (e) => {
  self.skipWaiting();
  e.waitUntil((async () => {
    try {
      const res = await fetch("/", { cache: "no-cache" });
      const html = await res.clone().text();
      const urls = [...html.matchAll(/src="([^"]+)"/g)].map((m) => m[1]).filter((u) => HASHED.test(u));
      const fonts = [...html.matchAll(/href="(\/fonts\/v[12]\/[^"]+)"/g)].map((m) => m[1]);
      await (await caches.open(STATIC)).addAll([...urls, ...fonts]);
      if (res.ok) await (await caches.open(SHELL)).put("/", res);
    } catch { /* a warm start simply uses the network */ }
  })());
});

self.addEventListener("activate", (e) => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith("wc-") && !KEEP.has(k)) await caches.delete(k); // old versions
  await self.clients.claim();
})()));

async function tellUpdate(oldHtml, fresh) {
  try {
    const a = entryOf(oldHtml), b = entryOf(await fresh.clone().text());
    if (!a || !b || a === b) return;
    for (const c of await self.clients.matchAll({ type: "window" })) c.postMessage({ type: "update-ready" });
  } catch { /* no note */ }
}

async function page(req, e) {
  const shell = await caches.open(SHELL);
  const u = new URL(req.url);
  const key = u.pathname;
  const hit = await shell.match(key); // this route's own page (the static export pre-renders one per route)
  const before = hit ? hit.clone() : null; // cloned now: the original body goes to the page
  // a navigation Request cannot be re-issued with options, so fetch its URL (same origin, with cookies)
  const net = fetch(u.href, { cache: "no-cache", credentials: "same-origin" }).then(async (res) => {
    if (res.ok && (res.headers.get("content-type") || "").includes("text/html")) {
      const old = before ? await before.text() : "";
      await shell.put(key, res.clone());
      if (old) await tellUpdate(old, res);
    }
    return res;
  });
  if (hit) { e.waitUntil(net.catch(() => undefined)); return hit; } // keep the worker alive for the background refresh
  return net.catch(async (err) => (await shell.match("/")) || Promise.reject(err)); // offline, never visited: the app shell
}

async function data(req, e) {
  const c = await caches.open(DATA);
  try {
    const res = await fetch(req);
    if (res.ok && /\bpublic\b/.test(res.headers.get("cache-control") || "")) e.waitUntil(c.put(req, res.clone()).catch(() => undefined)); // stored after the answer, never before it
    return res;
  } catch (err) {
    const hit = await c.match(req);
    if (hit) return hit;
    throw err;
  }
}

async function image(req) {
  const c = await caches.open(IMG);
  const hit = await c.match(req);
  if (hit) return hit;
  const res = await fetch(req);
  if (res.ok) {
    const copy = res.clone();
    (async () => { await c.put(req, copy); const ks = await c.keys(); for (const k of ks.slice(0, Math.max(0, ks.length - 400))) await c.delete(k); })();
  }
  return res;
}

// Phase 133c (REQ-13342): after the first idle the page asks for every route chunk its app bundle names, so a screen opened for
// the first time on a later visit never waits on the network for code. One file at a time (never competes with the screen),
// skipped by the page on save-data / 2g / offline; already-stored chunks are not fetched again.
self.addEventListener("message", (e) => {
  if (e.data?.type !== "precache" || typeof e.data.entry !== "string" || !HASHED.test(new URL(e.data.entry, location.origin).pathname)) return;
  e.waitUntil((async () => {
    const c = await caches.open(STATIC);
    const res = (await c.match(e.data.entry, { ignoreSearch: true })) || (await fetch(e.data.entry).catch(() => null));
    if (!res || !res.ok) return;
    const find = (text) => (text.match(/\/?_expo\/static\/js\/web\/[\w().+-]+\.js/g) || []).map((p) => "/" + p.replace(/^\//, ""));
    const want = new Set(find(await res.clone().text())), queue = [...want];
    while (queue.length) { // the entry's chunks and every chunk they load in turn (the whole build)
      const p = queue.shift();
      if (!HASHED.test(p)) continue;
      let r = await c.match(p);
      if (!r) {
        try { const f = await fetch(p); if (!f.ok) continue; await c.put(p, f.clone()); r = f; } catch { return; } // offline: stop
        await new Promise((t) => setTimeout(t, 1200)); // a trickle, one chunk at a time: never competes with the student's taps
      }
      for (const q of find(await r.text())) if (!want.has(q)) { want.add(q); queue.push(q); }
    }
    // older builds' chunks (outside this build's whole chunk graph and its shell scripts): dropped
    const shell = await (await caches.open(SHELL)).match("/");
    const own = new Set([...((shell ? await shell.text() : "").matchAll(/src="([^"]+)"/g))].map((m) => new URL(m[1], location.origin).pathname));
    if (!own.has(new URL(e.data.entry, location.origin).pathname)) return; // only the current build's page may prune
    for (const r of await c.keys()) {
      const p = new URL(r.url).pathname;
      if (/^\/_expo\/static\/js\/web\//.test(p) && !want.has(p) && !own.has(p)) await c.delete(r);
    }
  })());
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  const u = new URL(req.url);
  if (u.origin !== location.origin || req.method !== "GET") return;
  if (req.mode === "navigate") return e.respondWith(page(req, e));
  if (u.pathname.startsWith("/api/")) {
    if (NEVER.test(u.pathname) || req.headers.get("authorization") || req.headers.get("x-guest-id")) return; // personal: never stored
    return e.respondWith(IMAGES.test(u.pathname) ? image(req) : data(req, e));
  }
  if (!(HASHED.test(u.pathname) || FONTS.test(u.pathname))) return;
  e.respondWith((async () => {
    const c = await caches.open(STATIC);
    const hit = await c.match(req, { ignoreSearch: true });
    if (hit) return hit;
    const res = await fetch(req);
    if (res.ok) {
      const copy = res.clone();
      e.waitUntil((async () => {
        const k = keyOf(u.pathname);
        for (const r of await c.keys()) { const p = new URL(r.url).pathname; if (p !== u.pathname && keyOf(p) === k) await c.delete(r); } // older builds of this chunk
        await c.put(req, copy);
      })());
    }
    return res;
  })());
});
