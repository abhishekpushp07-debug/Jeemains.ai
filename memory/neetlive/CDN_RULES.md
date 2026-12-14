# NeetLive CDN rule set (Phase 100 B, REQ-583)

Status: **written for the owner to apply. Nothing is bought or connected.** Today there is no CDN; the platform's edge sits in front of the app and it forces `no-store` on static files and on `/api/live/status` (Phase 97/98 note, owned by the platform).
The app already sends the right `Cache-Control` on every path below, so a CDN that "respects origin headers" needs only the rules in §2 and §3.
Proof with a stand-in CDN: `tests/cdn_iso100.py` (on / off / fallback, the headers below checked path by path).

## 1. How it switches on
- Env name: `MEDIA_CDN_URL` (for example `https://cdn.neetlive.example`). Read once at worker start, so set it, then restart the workers.
- With it set, picture parts and the paper pack are handed out as CDN links. Students' phones try the CDN first and fall back to the API host on any CDN error (`frontend/src/lib/pack.js`, `lib/privateResources.js`). The CDN going down is slower pictures, never a broken test.
- Unset it and restart = today exactly (links point at the API host; no `cdn` field in any answer).

## 2. Cache rules (in this order; first match wins)

| # | Path | Cache at the CDN | Browser | Key | Why |
|---|---|---|---|---|---|
| 1 | `/static/js/*.[hash].js`, `/static/css/*.[hash].css`, `/static/media/*.[hash].*` | 1 year, immutable | 1 year, immutable | path only (no query, no cookie) | the file name changes when the content changes |
| 2 | `/api/packs/{id}` | 1 year (origin: `public, max-age=31536000, immutable`, `ETag`) | same | path only; ignore cookies | a pack id is the hash of its questions; a new paper version is a new id |
| 3 | `/api/media/pack/{pack}/{part}` (picture parts) | origin `s-maxage` (≤ 1 day, never past the signed link's end) | origin `max-age` | full URL incl. the signature query | every student of one paper on one day gets the same links |
| 4 | `/api/media/feed/v1/{sha}.png` | 1 year, immutable | same | path only | the name is the picture's sha256 |
| 5 | `/api/media/probe.bin` | origin (`s-maxage=3600`) | 5 min | path | the owner's "is the CDN working" probe: the 2nd fetch should be a HIT |
| 6 | `/api/live/status` | 5 s (origin `public, max-age=5`) | 5 s | path only; strip cookies | the same small answer for every student; at 10M this saves ~1 request per student per poll |
| 7 | `/index.html`, `/`, any page route | **no cache** (revalidate) | no cache | — | it names the current hashed files |
| 8 | everything else under `/api/` | **bypass** (never cache) | origin (`private, no-store` on personal answers) | — | personal, signed-in data |

Never cache a response that carries `Set-Cookie`, `Cache-Control: private` or `no-store`. Never let the CDN add cookies to rules 1–6.

## 3. Bot / scraper limits for public pages (the Phase 97 scraper-guard item)
Public, signed-out surfaces: the home and NEET UG pages, `/api/catalog/*`, `/api/series/*` (schedule), `/api/live/status`, `/api/exams`, the sitemap.
- Rate limit per IP on public pages and public `/api/catalog/*`, `/api/series/*`: **120 requests / minute**, burst 40; over it → 429 with `Retry-After: 30`. Shared Wi-Fi in a coaching centre is many students on one IP: these pages are cached (rule 6/7), so a real classroom stays far below this.
- Do **not** rate-limit `/api/auth/*`, `/api/attempts/*`, `/api/sets/*/start` at the CDN: the app already limits by phone (strict) and by address (soft, 300 on one Wi-Fi pass), Phase 97. A CDN limit there would lock out a classroom.
- Known good bots (Google, Bing) allowed on page routes and the sitemap only; all bots blocked from `/api/` except `/api/live/status`.
- Challenge (JS / managed challenge) for: no `User-Agent`, headless-browser signatures, > 300 requests / minute / IP on page routes, ASNs flagged as hosting with no real browser.
- Block outright: `/api/admin/*` from outside the owner's countries (optional); any path with `..`, `%2e%2e`, `/.env`, `/.git`.
- The Witcircle feed (`/api/feed/v1/*`) is signed (HMAC) and has its own `Retry-After` limit (Phase 99): **bypass** cache, no challenge (a server, not a browser).

## 4. Purge
Not needed: everything cached is content-addressed (hash in the name) or lives ≤ 1 day / 5 s. After a deploy the new `index.html` names new files. "Purge everything" is safe at any time and only costs one origin fetch per file.

## 5. Example (Cloudflare words; any CDN has the same three things)
1. DNS: `cdn.<domain>` proxied → origin = the app host.
2. Cache Rules: rules 1–6 above as "Eligible for cache, respect origin TTL"; rule 7–8 "Bypass cache".
3. Rate limiting rules: §3. WAF custom rules: §3 blocks.
4. Set `MEDIA_CDN_URL=https://cdn.<domain>` on the app, restart, open Super Admin › Infra: CDN "connected"; fetch `/api/media/probe.bin` twice through the CDN: `cf-cache-status: HIT` on the second.
