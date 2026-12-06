# RCA — jeelive.ai (deployment `campus-search-debug`, active run `05bb85f6-bede-4f0b-9c74-aca0bbd928d8`)

Read-only diagnosis. No deploy, redeploy, secret change, or DB write was performed.

---

## SYMPTOM 1 — prerender ships 0 guides (sitemap has 14 URLs, 0 `/guides/`)

### ROOT CAUSE (proven)
`frontend/scripts/prerender.js` reads the backend URL from the **process environment**, not from `.env`, and the standalone prerender process never receives it:

- `prerender.js:169`: `const api = (process.env.REACT_APP_BACKEND_URL || '').replace(/\/+$/, ''); if (!api || typeof fetch !== 'function') return [];`
- `prerender.js` requires only `fs`, `path`, `./route-preload`, and three JSON files — **no `require('dotenv')`**. Only `frontend/craco.config.js:3` does `require("dotenv").config()`, and that applies to the craco/webpack process **only**.
- The build command is `"build": "craco build && node scripts/prerender.js"`. `craco build` loads `.env` into its own process for the bundle, but the subsequent `node scripts/prerender.js` is a **separate process** and does not load `.env`.
- The Cloudflare build (`build-frontend-artifacts.sh`) and `Dockerfile.cloudbuild` only `sed` the value into `frontend/.env` and set a **mis-named** `ENV FRONTEND_ENV=REACT_APP_BACKEND_URL=${BACKEND_URL}` — they never export `REACT_APP_BACKEND_URL` into the shell that runs `yarn build`.

Result: in the prerender process `process.env.REACT_APP_BACKEND_URL` is **undefined** → `api=''` → `publishedGuides()` hits the silent `if(!api) return []` branch (no log line) → no guide pages, no guide sitemap entries → `prerender: 14 pages (0 guides)`.

Verified in an eph sandbox built from this run's source:
- `cd frontend && node -e "console.log(process.env.REACT_APP_BACKEND_URL)"` → `undefined` (bare node does NOT read `.env`).
- `grep` of prerender.js/route-preload.js → no dotenv/env loading; only craco.config.js loads dotenv.
- With the var set, the gate flips to "fetch will RUN".

Why "preview works but prod doesn't": in preview the runtime container exports `REACT_APP_BACKEND_URL` as a real env var, so the prerender process sees it (and prints 0 only because preview DB has no published guides). In the prod build it is NOT exported, so the fetch is skipped entirely.

### Specific question answers
(a) Exact prerender log line in the production build (run 05bb85f6):
`"prerender: 14 pages (0 guides) + sitemap.xml + 6 noindex sign-in pages written"`.
There was **no** `"prerender: guides not added (...)"` line — that line only prints on a non-OK HTTP status or a thrown fetch error, so its absence proves the fetch never errored; the code took the empty-`api` early return.

(b) `REACT_APP_BACKEND_URL` during the production frontend build:
- In `frontend/.env` the committed value is `https://jee-mock-tests-9--2smdd7gg.preview.emergentagent.com`. It matches the build's sed rewrite (`s|https://[^/]*preview[^/]*\.emergentagent\.com[a-z]*|${BACKEND_URL}|g`), so in `.env` it becomes `${BACKEND_URL}` = **https://jeelive.ai** (confirmed: the runtime `REACT_APP_BACKEND_URL` secret `matches_expected` for `https://jeelive.ai`).
- BUT prerender.js reads `process.env`, where the variable is **unset** — so the effective value prerender saw was empty.

(c) Build outbound network: The build has outbound internet (yarn install runs over the network). From an identical-network eph sandbox, `GET https://jeelive.ai/api/guides?full=1` and `GET https://campus-search-debug.emergent.host/api/guides?full=1` both return **200 with 50 items, all 50 passing the prerender filter** (`SLUG.test(slug) && h1 && title && Array.isArray(blocks) && blocks.length`). Network and endpoint are fine — but moot, because prerender never issues the fetch.

(d) Node version in the production build: **v20.20.2** (template frontend-build image; the eph sandbox mirrors the template build version). `fetch` is global (Node ≥18), so that is not a factor.

(e) Dot-directory serving under the production (Cloudflare) static server:
- This run's source has **no** `frontend/public/.well-known/` (assetlinks.json is in preview only, not in this build) — confirmed absent.
- Pipeline: CRA copies `public/**` (including dot-directories) into `build/`; `build-frontend-artifacts.sh` runs `s5cmd sync .` of the whole `build/` dir to R2, which includes dot-directories. So once published, `build/.well-known/assetlinks.json` would be uploaded to R2.
- Live test now: `GET https://campus-search-debug.emergent.host/.well-known/assetlinks.json` → **200 serving the SPA `index.html` shell** (not a real file), because no such R2 object exists yet. The Cloudflare worker routes unknown dot-paths to the SPA fallback (it does not 404 them).
- Caveat: I could NOT directly verify the worker serves a REAL dot-file as a file, because none exists in prod yet. Expected behavior: an R2 object match precedes the SPA fallback, so after publish it should serve the JSON. **Verify after the next deploy.**

### Timing note (rules out "data wasn't there yet")
Build completed 2026-12-06T17:14:32Z (epoch ≈ 1,796,577,272). Newest guide `published_at` = 1,796,488,882 (≈ Dec 5 ~16:41 UTC). All 50 guides were published ~24h **before** the build. Data presence/timing is not the cause.

### Suggested fix (NOT applied — read-only)
App source (E1 / Code), smallest change: make the prerender process load the backend URL. Any one of:
- Add `require('dotenv').config();` at the top of `frontend/scripts/prerender.js` (dotenv is already a dependency, used by craco.config.js), OR
- Change the build script to pass it through, e.g. `"build": "craco build && node -r dotenv/config scripts/prerender.js"`, OR read `frontend/.env` explicitly in prerender.js.
Then redeploy so the build regenerates `sitemap.xml` and `build/guides/<slug>.html`.
(Platform-manifest alternative, if preferred: have `build-frontend-artifacts.sh`/`Dockerfile.cloudbuild` `export REACT_APP_BACKEND_URL=${BACKEND_URL}` before `yarn build` — the existing `ENV FRONTEND_ENV=...` line looks like a bug that intended exactly this. This is an Emergent template change, not the app's repo.)

---

## QUESTION 2 — production data counts (DB `jlive-ceo-inspect-test_database`, read-only, counts only)

**tejas_sets** (exam == "JEE Main", test_kind == "pyq")
- Sets: **30**
- Total questions across them: **2250**. Every one of the 30 sets has `verification.key_verification.count = 75`, and a sampled set's embedded `questions` array length was exactly 75 → 30 × 75 = 2250. (Note: mongo tool has no aggregation; this is sum of embedded `questions` arrays / key counts, verified consistent on a sample.)

**tejas_yaad_cards** — collection does **NOT exist** in production (absent from all 116 collections; `count` returned `collection_not_found`). Therefore:
- Total: **0**
- With `locations[].section == "PYQ"`: **0**
- Of those, non-empty `figure.text`: **0**
- Of those, `read.state == "done"`: **0**
The feature's code is present (`backend/tejas/yaad_cards.py`, `yaad_read.py`, `yaad_sync.py`; fields confirmed: `locations[].section`, `figure.{text,figure,options}`, `read.state`), but the "Matched → Yaad" sync (4-Dec feature) has never been run/populated in this prod DB. If counts were expected, the owner must run the Yaad sync in production.

**tejas_matched_reals** ("Matched store reals")
- Total: **2250**
- Non-empty `read.stem`: **61**
- Non-empty `read.stem` AND non-empty `read.solution`: **61**
(Only 61 of 2250 have the `read` subdocument populated.)

**tejas_ai_solutions**
- Total: **0** (collection exists, empty)
- `state == "ready"`: **0**

---

## Evidence sources
- `get_build_logs` (run 05bb85f6): prerender summary line, build SUCCEEDED 17:14:32Z.
- Skill reference manifests: `build-frontend-artifacts.sh`, `Dockerfile.cloudbuild` (no override staged — platform defaults in use).
- eph sandbox on run 05bb85f6: read `prerender.js`, `package.json`, `.env`, `craco.config.js`; node version; live fetch of `/api/guides?full=1`; env-gate reproduction.
- `mongo_query` (read-only) for all counts; `list_secrets` (equals) to pin `REACT_APP_BACKEND_URL == https://jeelive.ai`.
- `preview_health_check` on `/.well-known/assetlinks.json`.
