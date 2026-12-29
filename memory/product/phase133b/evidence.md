# Phase 133b evidence: real-world speed on Indian phones (web; native config untouched)

All lab numbers: **India-mid profile** (REQ-13321) = production web export, 6× CPU, 4G 190 ms RTT (150 ms + ~40 ms measured RTT to
our server) / 9 Mbps down, 412×915, fresh guest, median of the runs. Same-hour pairs, HEAD measured in the same window as each variant.
Harnesses (all in this folder): `lab133b.mjs` (Speed Score S1–S8 + blocking calls), `screens133b.mjs` (tap → painted, 12 screens),
`apilog133b.mjs` (API calls before / after Home), `where133b.mjs` (repeat-visit breakdown + CPU profile), `tapprof133b.mjs`
(one tap's CPU profile), `swtest133b.mjs` (service worker v1 → v2 + offline), `shots133b.mjs` (before/after shots).
Note: P106/P133a's lab server sent no `content-type`, so the browser never registered the service worker in the lab. The 133b
harnesses send real types (as production does); every HEAD number below is re-measured with them.

## Pockets and same-hour A/B

| pocket | what | result | ships |
|---|---|---|---|
| 1 | lab profile; per-screen beacon breakdown (`screens`: route's first segment, open ms, API wait, KB; no ids/names); owner page "Screen-wise" table. Production intake was already on (write-only, 32 KB cap, 30/min per IP, no PII) and `/owner-speed` is already in production behind OWNER_ADMIN_TOKEN | measuring only | yes |
| 2a | `core/cache_policy.py`: every public GET → route policy + `s-maxage` + `stale-while-revalidate` (default `public, max-age=60, s-maxage=300, swr=86400`) + strong ETag / 304; personal GETs (read Authorization / X-Guest-Id, from the OpenAPI schema) → `private, no-store` | 304 = 0 B body verified | yes |
| 2b | `GET /api/app/bootstrap` = /app/home + /app/config + Match catalog in one answer (each byte-identical to its own endpoint, test) | Home's public calls 3 → 1 | yes |
| 3 | device cache paints up to 7 days (was 10 min), then network refresh; idle prefetch skipped on save-data / 2g / offline | in c1 | yes |
| 4 | service worker v2: versioned shell cache (`wc-shell-<entry hash>`), stale-while-revalidate pages, public-GET runtime cache (offline fallback), image cache (capped 400), old versions deleted on activate, "Naya version aa gaya · Refresh" (tap only) | see SW test | yes |
| 5 | **one look** (owner, REQ-13336..13340): no live blur (static glass layers), no decorative/looping motion, entrance staggers off, functional motion ≤ 150 ms (toasts, steppers, sheet, droplet/lens glide), Stack = 150 ms fade; Smooth-mode toggle + probe removed | biggest win | yes (root approved the shots) |
| 6 | profiled the slowest taps (Quiz arena, Rank, Settings) | time is React render of the screen tree, spread (no single hotspot); pocket 5 removed the loop work | report |

### Speed Score + Musts (HEAD → variant, same hour)

| run | Speed | S1 first visit | S2 repeat visit | S4 opens p95 | S5 scroll fps | S6 longest task | S7 janky % | blocking calls |
|---|---|---|---|---|---|---|---|---|
| HEAD (b) | 52 | 4,900 | 2,832 | 1,385 | 44.9 | 314 | 20.6 | 1 |
| c1 = pockets 1–4 | 54 | 4,694 | 2,556 | 1,439 | 48.3 | 322 | 19.7 | 1 |
| HEAD (d) | 51 | 4,706 | 2,842 | 1,323 | 45.8 | 351 | 19.9 | 1 |
| one look (a) | 58 | 4,763 | 2,494 | 1,321 | 53.9 | 278 | 22.7 | 1 |
| HEAD (e) | 51 | 4,621 | 2,720 | 1,449 | 41.1 | 312 | 20.3 | 1 |
| one look (b) | 58 | 4,478 | 2,307 | 1,172 | 55.8 | 411 | 20.7 | 1 |
| HEAD (f) | 51 | 4,883 | 2,802 | 1,395 | 43.6 | 344 | 18.8 | 1 |
| one look (c) | 58 | 4,626 | 2,451 | 1,269 | 53.0 | 282 | 22.8 | 1 |
| final build (four: + SW data store after the answer) | 59 | 4,695 | 2,414 | 1,244 | 53.5 | 286 | 21.3 | 1 |
| all pockets (two) | 61 | **4,406** | **2,346** | **1,162** | **54.2** | **277** | 23.2 | 1 |

- **S7 janky %** looks a few points higher after the one look, but the count of janky frames is the same (HEAD 47–63, one look
  52–58 per run); the denominator fell because no animation frames are drawn any more (HEAD 271–301 frames, one look 244–270).
  It is a ratio artefact, not new jank. Q-13325 (≤ 10 %) is not met on either side: the janky frames are the screen-open renders.
- **"blocking 1"** is `/api/guest` (fire-and-forget, it does not gate the paint; Home paints with 0 waits for a guest). A signed-in
  student still waits for `/api/me` before Home (auth, left as is).

### Tap → painted, 12 screens (repeat visit; HEAD (g) → final build, same hour, median of 3)

| screen | HEAD | final | change |
|---|---|---|---|
| Home | 2239 | 1746 | -22 % |
| Subject | 664 | 640 | -4 % |
| Colleges | 573 | 460 | -20 % |
| Match setup | 1874 | 1632 | -13 % |
| Quiz arena | 2508 | 1793 | -29 % |
| Rank | 1316 | 696 | -47 % |
| Meri chances | 1274 | 1061 | -17 % |
| Me | 486 | 445 | -8 % |
| Stories | 653 | 841 | 29 % |
| Formula | 457 | 380 | -17 % |
| Battles | 209 | 134 | -36 % |
| Settings | 1718 | 1437 | -16 % |

- Stories looked slower in two runs (674 → 841-866) but a Stories-only A/B (5 alternating runs of HEAD-era `one`, final with and
  without the orb bloom) spread 480-893 ms for every build: within the noise of that screen, no cause found in the diff.
- Deep links (Home, Match setup, Meri chances, Settings) include the page boot.

## Q-133xx before → after

| Q | target | before (HEAD) | after | met |
|---|---|---|---|---|
| Q-13321 repeat visit → Home usable | ≤ 1.5 s | 2.72–2.84 s | 2.31–2.49 s | no (−15 %) |
| Q-13322 first visit → Home usable | ≤ 5 s | 4.62–4.90 s | 4.41–4.76 s | yes |
| Q-13323 tap → painted, key screens | ≤ 600 ms | 209–2,508 ms | 134–1,793 ms | 4 of 12 (HEAD 4); 10 of 12 faster |
| Q-13324 blocking calls before first paint | ≤ 1 | 0 real (guest) | 0 real; Home public calls 3 → 1 | yes |
| Q-13325 janky frames | ≤ 10 % | 18.8–20.6 % | 20.7–23.2 % (same janky count, see above) | no |
| Speed Score (India-mid) | ≥ 75 | 51–52 | 58–61 (final build 59) | no (+7 to +10) |

## Edge cache (REQ-13326)

Preview public URL, `GET /api/stories/rings?exam=JEE`: the origin sends `cache-control: public, max-age=60, s-maxage=300,
stale-while-revalidate=86400` + `etag`, but the preview edge answers **`cf-cache-status: DYNAMIC`** and rewrites
`cache-control: no-store, no-cache, must-revalidate` (Cloudflare + Google front, the preview ingress). The ETag passes through.
**Production check for the owner** (owner_speed_check.md §4): the same URL on the deployed link; `HIT` = edge caching works.

## Service worker v1 → v2 (Q-13327, `swtest.json`)

Exported build v1, then a new deploy v2 (a new app bundle):
- first visit v1: Home opens, 1 document load; repeat v1: from the worker (controlled), 1 load.
- **launch 1 after deploy: still v1 (cached page), the line "Naya version aa gaya · Refresh" shows, 1 load (no reload by itself).**
- **launch 2: v2**, the old `wc-shell-<v1>` cache deleted (only `wc-shell-<v2>` + `wc-static-v1` remain), 1 load.
- offline reopen: Home opens from the worker.
Three bugs found and fixed on the way (all in the new worker): a navigation Request cannot be re-fetched with options; the
background refresh needs `waitUntil`; the old page body must be cloned before it is handed to the page. The page also checks the
stored page itself (8 s / 30 s / 2 min), because the worker's message can arrive before the screen listens.

## Shots (root's gate for pocket 5)

`shots/index.md`: 16 screens × light/dark × 390/673, before | after pairs. Root approved ("still reads premium, glass depth kept").
Root's optional nit done: the still QUIZ orb has a stronger top-left specular bloom.

## Not changed

Game rules, timers that affect scoring, rewards, copy, data, URLs, deep links. Native config: `app.json`, `package.json`,
`yarn.lock`, `metro.config.js`, `eas.json` untouched (git diff empty); no babel config (a web-only `lazyImports` try changed
nothing and was removed).
