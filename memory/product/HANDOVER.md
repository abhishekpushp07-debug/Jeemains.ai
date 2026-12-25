# HANDOVER: read this first. Wit Cards, as of 24 Dec 2026, 07:10 UTC (fork point)

This file supersedes `HANDOFF.md` (14 Dec) for current state. HANDOFF.md stays as history: colleges pipeline, the lanes rules, and Phases 43–94.
Read order for a new orchestrator:
1. This file. Start with §0 and §12, the fork-day plan.
2. `overview.md`, which is the master scope with the 32-phase Match plan and the owner orders of 22–23 Dec.
3. The `phase104/`, `phase105/`, `phase102/` and `phase103/` docs.
4. `/app/memory/test_credentials.md`.

---

## 0. TL;DR, where things stand (verified 24 Dec 07:06 UTC)
| Item | State |
|---|---|
| **Production** https://rapid-rank.emergent.host | Last deploy 23 Dec (morning): W10 content QA, the 22 Dec Home (v2 art), and the backup-lock fix. `/api/match/v1/catalog` portal = **JEE true, NEET false**. Health is 200 and the release is **mr-9bc7473ce2ae**. No signed-in production smoke has been done. |
| **Preview, NOT deployed yet** | **Phase 103/103b:** Home art v4, ~10% droplets, fold and tablet layouts. **Phase 102 parts 1+2:** speed and stability. Committed in git `eeae042e`. No code change has happened since. Preview portal = **JEE false, NEET false**. Preview `/api/openapi.json` returns 200. |
| **Phase 104 Formula + Dream icon + preview portal ON** | **NOT STARTED.** The specs are ready: `phase104/requirement.md` (REQ-10401…10411) and `journeys.md`. The kickoff brief is in §12.2. |
| **Phase 105 S2, "butter smooth everywhere"** | **NOT STARTED.** The specs are ready: `phase105/requirement.md` and `journeys.md`. It is the owner's overnight order and has top priority after 104. |
| **What went wrong overnight (23→24 Dec)** | **No work happened.** The `mobile_dev` instance died after Phase 102 part 2 but kept holding the instance name ("held by a live instance"). `cancel_subagent` never delivered its notice, so the new builder couldn't be dispatched, and root ended its turn waiting. **Lesson:** never end a turn waiting on a stuck instance. Re-dispatch immediately, or use `e1_expo_frontend_dev` (synchronous) as the fallback builder. |
| **Independent test of 102/103** | **NOT RUN.** Only the builder's own report exists (`/app/test_reports/iteration_83.json`, "17/17", malformed JSON). |
| **Disk** | `/app` has **592 MB free**. The content lanes are `paused-disk` (pause below 400 MB, resume above 800 MB). Phase 105 pocket 10 is safe disk hygiene. |

The container restarted at 19:31 UTC (all supervisor programs had about 30 s uptime at 19:32). Backend and frontend were healthy after it, and preview `/api/openapi.json` returned 200.

---

## 1. What the app is
**Wit Cards** is a JEE/NEET study app. It started as a lean rebuild of the owner's JEELIVE features, and is now a full platform:
- **Home:** six owner-art glass tiles, the Stories row, and the Rank cards. The bottom bar has Home, Rank, the Phoenix **Quiz** (Rapid Fire), Battles and Mission.
- **Wit Cards:** per-subject syllabus, Class 11/12, chapters and cards with diagram, trick and insight. Stars, an Important deck and aliases.
- **Stories:** rings per subject/class; JEE 6 rings plus Dream College, NEET has rings too.
- **Rapid Fire (RF):** solo, duels, friends, gangs, Gang Wars, cups, Cup Night 20:00 IST, store, trophies and leagues.
- **Rank:** cut-off, Rank World, target marks and seat finder.
- **Colleges:** about 200 engineering and medical colleges, with list, search, detail, photos, Dream College and NIRF rail.
- **Match:** a 5×5 directional-slide educational matching game. It has solo, duels, rooms, Gang Wars, cups, Cup Night 21:00 IST, Friends League, All-India board and learning depth. **JEE is live in production. NEET, English and LR come later.**

Stack:
- **Expo SDK 58 / RN 0.88 / expo-router app in `/app/frontend`.** `/app/mobile` is a symlink to it.
- **FastAPI + MongoDB in `/app/backend`.** Every route is under `/api`.
- The JEELIVE reference in `/app/jeelive_reference/` is read-only. Never serve, import or delete it.

---

## 2. Environments, agents and tools
- **Preview:**
  - `https://witcards-jee--7dwx0gi8.preview.emergentagent.com`, env_slug `witcards-jee--7dwx0gi8`.
  - The Expo preview is at `https://witcards-jee--7dwx0gi8.expo.preview.emergentagent.com`. The web build is served on the main preview URL, and that is what testers use.
- **Production:**
  - `https://rapid-rank.emergent.host`, on its own managed MongoDB.
  - There is **no** shell or DB access, only public HTTP checks.
  - Every fix is made in preview, and then the **owner** presses Deploy.
  - Production `/api/openapi.json` returns 404, which is fine; preview must keep it at 200.
- **For any owner-reported bug, first ask "preview or production?".**
- **Pod:** 16 cores and 62 GB RAM (the owner upgraded it on 23 Dec). Production is assumed small (0.25 vCPU, 1 GiB), so **always measure throttled**: frontend at 6× CPU + Fast 4G (frames at 4×), backend at 0.25 CPU via taskset + a duty cycle (method in `phase98/slowcpu_r1*.json`).
- **Agents:**
  - **Builder:** `mobile_dev`, Expo. It writes all app code. The orchestrator writes only `/app/memory/product/**`.
  - **Expo specialist:** `e1_expo_frontend_dev`.
  - **Independent tester:** `e2e_tester`. Reports go to `/app/e1_test_reports/iteration_N.json`; the latest numbers in use are 120–125, and `iteration_100.json` was reused for W10. Always read the `phase` field, not just the file name.
  - **Builder's own tester:** reports go to `/app/test_reports/iteration_8x.json`.
  - `support_agent` handles platform, billing and deploy-workflow questions; relay its answer verbatim.
- **Owner uploads:** always run `xtools__set_asset_visibility` (artifact_id, `public`) and use the returned public URL. **Never** put signed private links in code, and never copy owner files into app folders.

---

## 3. Owner and standing rules (binding)
- **Owner:** non-technical, writes Hinglish. He wants **short, plain answers** and no jargon.
- **Authority, 23 Dec:** "You are the CEO. Take all the decisions yourself. Do not stop for anything. Do not stop to inform me." Ask him only for things only he can do: Deploy, accounts or keys, his phone checks, art.
- **Diamond rules (overview.md):**
  - Small, perfect, isolated pockets.
  - Never delete data or code.
  - Tests never drop Mongo data; they use fixed TEST records.
  - Quality first, expense second.
  - Don't rush: test every phase.
  - **Never crash, always fast, smooth on small Android phones.**
- **Top operational priority:** a "butter smooth" Play Store app, with no lag and no crash. Never promise "zero crashes"; real-device checks are required.
- **Art:**
  - Use the owner's exact art, cropped only. Never redraw, recolour or stretch it, and add no text overlays on it.
  - Owner taste: elegant, glassy, "less colour, more glass".
  - The owner shows screenshots before he approves.
- **Content:**
  - No invented facts.
  - Source Wit Cards are never edited by Match.
  - AI only where budgeted; each paid run needs an explicit budget.
- **No** payments, no OTP/SMS, and no runtime AI for students.

---

## 4. Order of work (owner orders of 23 Dec, including the overnight order; supersedes 22 Dec)
1. ✅ Phase 103/103b Home art v4 + droplets (preview only, not deployed).
2. ✅ S1 / phase102, parts 1+2 (preview only, not deployed).
3. ▶ **Phase 104: Formula section + Dream College 3D target icon + JEE Match portal ON in preview** (NOT STARTED; see §12.2).
4. ▶ **The independent e2e test of 102+103+104 with the portal ON** (§9 brief, plus the 104 rows in §12.3). Fix failures, at most two loops.
5. ▶ **Phase 105 / S2, "butter smooth everywhere"** (NOT STARTED; the owner's top priority). It absorbs Phase 102 part 3 (§6.4).
6. The owner presses **Deploy**. Then root checks production `/api/match/v1/catalog` (portal JEE true / NEET false), `/api/health/content`, and the `/api/art/v1` cache headers.
7. W11 / phase100: Match polish (specs written).
8. W12 / phase101: JEE PERFECT. It needs a budget decision of about $13 for the audit. The owner gave "full authority" on 23 Dec, but record the decision before spending.
9. NEET Match (W13–W18), then English and LR **last** (W19–W27), then W28–W32.

Owner's standing overnight order (23 Dec): "do not stop … do not stop to inform me … do not stop to ask me … you take all the decisions … if blocked in a pocket move to the next pocket, if blocked in a phase move to the next phase." Ask only for Deploy, accounts or keys, phone checks and art.

---

## 5. Phase 103 / 103b: the Home redesign (preview only)
Docs: `phase103/requirement.md`, `journeys.md`, `evidence.md`, and the shots in `phase103/shots/` (`p103_*`, `p103b_*`, 47+ files).

**Owner feedback that drove it:**
- "Design bekar". On a fold or tablet the tiles looked "stuck" on a white screen.
- The background should be lighter, with droplets at the sides.
- Then: "words too big, hurts the eyes" (hence v4 with small words).
- Then: "keep only 15% of the droplets".

**What's built:**
- **Single art map:** `frontend/src/witcards/subjectArt.ts`.
- **Tiles (v4, all 9):** Physics, Chemistry, Maths, English, LR and College; NEET adds Botany, Zoology and Profile.
  - Each is cropped to its glass slab (shared crop 900×1018 of 1600, cell aspect 0.884) with a corner radius of 0.105×width and a very soft shadow.
  - Rim bounds per file are in the subjectArt.ts header comment.
  - A future swap is one line: the URL plus `slab(x, y)`.
- **Tile order:**
  - JEE: Physics, Chemistry, Maths, English, LR, College.
  - NEET: Botany, Zoology, Physics, Chemistry, College, Profile.
  - English and LR are "Soon", with the badge in the slab corner.
- **There is no Biology tile.** `/subject/biology` survives only as an internal chooser. The `biology` entries in subjectArt.ts are old 22 Dec art kept for that route.
- **Bubbles (v3):**
  - JEE: Dream/College, Physics, Chemistry, Maths, English, LR.
  - NEET: Dream, Physics, Chemistry, Botany, Zoology.
  - Each is a circle crop that keeps the sphere and its pill. Botany's sprig is cut, as allowed. Zoology's label sits under the sphere and is kept.
- **Background:**
  - Four generated images: light/dark × tall/wide, at `static.prod-images.emergentagent.com/jobs/85b19c14-…/images/` (see `HomeBackdrop.tsx`).
  - About 12–18 droplets each (down from 140–200), at the sides and corners only, with a clean centre.
  - The image swaps on rotate or fold with no flash.
  - The greeting's white wash was removed.
- **Layout:**
  - Below 600 px wide: a 2×3 grid.
  - Fold-open and tablet portrait: 3×2.
  - Landscape at 1100 px or wider: one row of 6.
  - The content column is centred and the background fills edge to edge.
- **Art URLs:** prefix `https://customer-assets-lqy194kg.emergentagent.net/job_witcards-jee--7dwx0gi8/artifacts/`.
  - **Tiles v4:**
    - Physics `b74c7f3c5f700157_IMG-20261223-WA0312.webp`
    - Chemistry `75ad986fae89d747_…WA0313`
    - Maths `790486d87f456903_…WA0314`
    - LR `c5b2ad973485a898_…WA0315`
    - English `c22c9608fd06139e_…WA0317`
    - College `f9fcdcc09885fc66_…WA0318`
    - Profile `7f331bd54d8e98bd_…WA0319`
    - Zoology `40ea710ab9a9ddd0_…WA0320`
    - Botany `d6f2a44891f68413_…WA0321`
  - **Bubbles:**
    - Physics `b2594f05809bf812_…WA0215`
    - Chemistry `9316ad15bcca8008_…WA0214`
    - Maths `dc2205407f871779_…WA0246`
    - English `69cf0f59cc853be1_…WA0247`
    - LR `492e42230abe32f1_…WA0248`
    - College/Dream `f43fbaeee2419544_…WA0252`
    - Botany `6889fa0af1c13610_…WA0253`
    - Zoology `85aae5a637c46e36_…WA0250`
  - **Retired, not used:**
    - v3 tiles WA0218–0221, WA0238, WA0239, WA0241, WA0258, WA0259, WA0264.
    - The pink College WA0221.
    - The generated Profile tile.
    - The 22 Dec art (except `biology`).
- **Checks:** contrast is 6.84:1 in light (greeting ≥ 7.09) and 5.54:1 in dark.
- **Open:** the Botany (green) and Zoology (blue) printed labels are only about 2.1–2.4:1. That needs **owner art** with darker ink; no overlay is allowed. The owner has not been asked yet; offer it gently.
- **Open:** with the Match portal on (as in production), Match's "New" badge covers the bubble pill on the Physics, Chemistry and Maths rings. This is a **W11 item**.

---

## 6. Phase 102 (S1): whole-app speed and stability (preview only)
Docs: `phase102/requirement.md` (updated 23 Dec with owner symptoms and baseline facts), `journeys.md` (JRN-10201…10211), `perf_baseline.md`, `perf_after.md` (**the main record**), `play_readiness.md`, `open_issues.md`, and the raw logs `perf_*_runs.log`, `tap_final.log`, `soak.json`.
Owner symptom (23 Dec): "बहुत ज्यादा slow है". That covers Home load, Home scroll, all of Colleges, and opening anything.

### 6.1 Results (throttled; see perf_after.md for every number)
| Q | Before | After | Status |
|---|---|---|---|
| Home art fully painted | 16.1 s | 8.8 s | better |
| First-load images / requests | 3.8 MB / 219 | 0.43 MB / 83 | met |
| Tap after returning to Home, until the pressed frame paints | 176 ms (1–1.6 s main-thread wait) | 61 ms | met |
| Colleges usable after the tap | 2.2 s | 1.35 s (2.76 s if tapped during Home's return transition) | met / partly |
| College detail | – | 0.84 s | met |
| Q-10205 cold start, all six tiles | 8.16 s | 4.82 s in-page (5.09 s on the harness) | Must ≤ 5 met in-page, Plan ≤ 3 missed (web) |
| Q-10202 API p95, 100 students at 0.25 CPU | 5.58 s | 0.10 s steady | met |
| Q-10203 errors under load | 45 | 0 | met |
| Q-10204 max loop lag | 705 ms | 217 ms steady; **406–418 ms in the first 20 s after a server start** | Must met steady |
| Q-10207 Colleges fling blanks > 100 ms | 6–15 / 8 flings | 6–9 / 8, longest 233 ms | **missed** |
| Q-10208 Match dropped frames / 30 swipes | 7 | 3 | met |
| Q-10209 heap growth, 30-min soak | – | +14.4 %, flat, 0 errors | met |
| Home scroll | 56.7 fps, 3 long frames | 55.5 fps, 0 long frames | met |
| Play readiness | – | 0 blockers, 2 warnings, 6 manual | see play_readiness.md |

### 6.2 What changed (code map; all in commit eeae042e)
**Backend:**
- `features/art/router.py`: `/api/art/v1/{ca}/{w}/{file}`.
  - Makes lazy webp derivatives of the owner art, cached in memory and in Mongo `art_derivs`.
  - Single-flight. If a cold build takes over 3 s or fails, it answers with a 307 to the original URL.
  - Header `public, max-age=31536000, immutable`. The preview ingress rewrites it to no-store; **check production after the deploy**.
- `features/telemetry/` (+ `__main__.py`):
  - `POST /api/telemetry/client-error` (rate-limited, bounded), a slow-request log (over 1 s, and 5xx), and a loop-lag probe.
  - The stall sampler runs only with env `WITCARDS_STALL_SAMPLER=1`, for rehearsals.
  - Owner CLI: `python -m features.telemetry`.
- `core/gzip_mw.py`: bodies over 4 KB are gzipped in a thread; media is not gzipped. `core/pregzip.py` adds pre-gzipped bodies. In `server.py`, GZip level 9 → 5, `gc.freeze()` runs at 20 s, 1 min and 3 min, and the middleware is wired up.
- `features/colleges/router.py`: 60 s index/detail cache with single-flight, serialization and gzip off the loop, ETag/304, and the alias regex rebuild in a thread.
- Other per-feature changes:
  - `features/content/router.py`: pre-gzipped syllabus.
  - `features/rank/x_seats.py`: per-exam mid_rank table.
  - `features/match/store.py`: catalog cache keyed by name, size and mtime.
  - `features/rapid/router.py`: one pool rebuild per exam, in a thread.
  - `features/trophy/trophy.py`: Gang War board single-flight plus `$project` before `$unwind`.
- `features/stories/router.py`: slide counts in Mongo. `stories/svg.py`: bounded storage timeouts. The formula cache lives in Mongo **`story_svg_cache`**, NOT `story_svgs`, which is the importer's registry. An earlier mistake wrote 237 rows to `story_svgs`; they were removed.
- `features/stories/importer.py` + `data/bundle/manifest.json`: restored `"resync": "hash"` on `story_rings`. A Phase 103 re-export had dropped it, which would stop story updates reaching production. The importer now preserves the existing fields.
- Tests: `tests/test_phase102_speed.py`, `test_phase102_p2.py`, `test_phase102_part2_t1.py`, `test_phase102_retest_t1.py`, and the tool `tools_phase102_slowlog.py`.

**Frontend:**
- `src/boot/Stability.tsx` + `app/_layout.tsx`: a per-route ErrorBoundary with Retry, an offline banner, and client error reporting.
- `src/kit/afterPaint.ts`: navigation-only taps on Home tiles, rings, Dream and the profile button navigate after the press frame paints.
- `src/colleges/CollegesHome.tsx` + `parts.tsx`: the NIRF Top rail is a horizontal FlatList (3 cards first), fixed at height 230 so it stays pixel-identical. Before this, all 99 cards mounted at once and caused about 720 layout reads.
- `src/explore/ExploreGrid.tsx`: web-only idle prefetch of the Colleges and subject route code.
- `src/witcards/subjectArt.ts` `small()`, `SubjectArt.tsx`, `src/home/HomeBackdrop.tsx`: use the derivatives, with the originals as fallback.
- `src/stories/api.ts`, `StoriesRow.tsx`: prefetch only the first 3 slides per ring. `ringsKnown()` fixes a false "Soon" flash on NEET rings during slow loads.
- `src/stories/SlideCard.tsx`: a formula image retries once after 1.5 s, then falls back to text.
- Deferred at launch: the ChallengeBanner and Cup Night reminder (+2.5 s), the RF arena bar (lazy, preloaded at 4 s), `expo-notifications` (loaded on first use), and RF fonts (+2.5 s). Home tiles 5–6 mount two frames after first paint.
- `src/background/Backdrop.tsx`: on web, the orbs use a CSS animation; native is unchanged.

### 6.3 Regression at the end of part 2
- Match + goldens: 139 passed (86/86 goldens).
- RF suites: 17 passed, 1 skipped.
- Phase 102 tests: 49 passed.
- Pixel compare: Home light 1 px, Home dark 13 px, Colleges 0 px.
- Known legacy failure: `test_phase34a_stories::…both_svg_looks` expects 10 slides per ring, but rings have 40. It predates this phase.

### 6.4 Remaining work, Phase 102 part 3 (next builder brief)
1. **Q-10207:** FlashList (cell recycling), or fixed row heights + `getItemLayout`, for the Colleges list, pixel-identical. Then measure the Wit Cards chapter list, Rank lists and RF/Match boards.
2. **The 2.76 s Colleges open when tapped during Home's return transition:** let a queued push pre-empt or skip the remaining transition work, or document why that isn't safe.
3. **Post-start loop lag of 406–418 ms:** stagger the cold-cache warmups and move them to threads. Never block startup (the R1 lesson; see §8).
4. **Web cold start ≤ 3 s** is not reachable without preloading the route chunks (they need hashed names in index.html) or editing **`metro.config.js`, which is protected**. Inline requires are off by Expo default. The native Play build uses Hermes bytecode, so the web costs don't apply there. This is an owner-level decision only if needed.
5. Then the **independent e2e test** (§9), then the owner deploys, then a post-deploy check of the production `Cache-Control` on `/api/art/v1/...`.

---

## 7. Match (32-phase plan): status
- **Done:** W1–W9 (phases 90–98). That covers the engine, rules 2.0.0 (TS/Python parity, golden vectors 86/86), solo, resume, duels, practice rival, rewards and economy, rooms, Gang Wars, cups, Cup Night, leagues, boards and learning depth.
- **W10 / 99:** JEE content QA. This is a **documented deviation**: only **44.2%** of sets were audited (1,926 of 4,360) against the ≥ 70% target, which was NOT met.
  - 971 active conflict pairs are suppressed at runtime.
  - 89 sets were retired.
  - The final spend was $13.85 of $14.
  - **2,426 published sets are queued for W12**, plus 43 tile rewrites.
  - About $13 more is needed to finish the audit, and **no budget is authorised yet**.
  - The independent W10 report had 6 passes but `retest_needed: true`. Its notes: the seed guest `tscheck-p98t-rev1` needs 3 due sets, and the bubble DOM counts are timing-dependent.
- **W11 / phase100:** specs exist and work is **not started**. It covers:
  - smoothness on cheap phones, with reduced effects where needed
  - optional sound and haptics that respect silent mode
  - moving the New/Soon/level badges off the art labels, including the "New" badge over the pills
  - a first-time 3-step guide under 30 s
  - large text, accessibility and contrast
  - **no** change to rules, engine or content
- **W12 / phase101 JEE PERFECT:** finish the audit (with a budget decision first), coverage repair (EM Waves, Dual Nature, 3D/statistics/probability/sets/relations), a full regression and the owner's real-phone pass.
- **Release mechanics:**
  - `features/match/release.py` and `data/match_release/portal.json` (JEE true, NEET false; NEET stays forced off without `allow_neet`).
  - Packs are insert-only, and there is a ledger `match_release_state`.
  - Rollback: set the flags to false and redeploy, or use the platform Rollback.
- **Key rules to never break:**
  - Server-authoritative replay.
  - Colour is never a hint.
  - Rewards are deduplicated via the RF `rf_awards` refs. Daily caps are 3,600 XP and 850 coins per IST day.
  - Match writes only XP, coins and diamonds to `rf_profiles`; it never touches RF stats.
  - The social graph is read only from RF.

---

## 8. Ops, safety and gotchas
- **Content lanes (paid AI content generation):**
  - The programs are `wc_jeefill`, `wc_jeefillm`, `wc_math96`, `wc_bio96a`, `wc_bio96b`, `wc_depthbio`, `wc_neetplus`, `wc_matchfac`, `wc_vrepass` and `wc_postgate`.
  - They run under supervisor (`/etc/supervisor/conf.d/witcards_lanes.conf`, `autostart=true`) and **come back after any restart**.
  - They are currently `paused-disk` at 584 MB free, and **will resume by themselves once `/app` is above 800 MB free**.
  - To hold a lane: write `/app/backend/data/lane_hold/<lane>`, then wait for "HELD at checkpoint (exit 76)" in `data/witcards_watchdog.log`.
  - Editing `conf.d` is a LIVE action. Never reload supervisor under live lanes.
  - Full rules are in HANDOFF.md, "Content lanes".
- **Disk guard:** paid work pauses below 400 MB and resumes above 800 MB on `/app`; `/tmp` doesn't count. `.git` is 764 MB. The Expo dotslash cache is in `/tmp/dotslash-cache`, restored by the watchdog.
- **Preview-only dev seams:**
  - `DEV_ROUTES=1` in the backend supervisor env, restored every 5 min by `preview_dev_routes_guard` in the watchdog. It is preview APP_URL only and is not shipped.
  - `EXPO_PUBLIC_DEV_ROUTES` is ANDed with `__DEV__` everywhere, so it is off in store builds.
  - QA day clock: `python -m features.daily.qa_clock +1d` / `off`. It also affects RF in preview; **always turn it off afterwards**.
- **Startup rule (the R1 incident):**
  - A production 520 was caused by CPU-bound bundle parsing on the event loop.
  - All startup work must be background, threaded, batched (50 docs / 128 KB, 30 ms sleep), resumable, with a 20 s grace.
  - Rehearse at 0.25 CPU before any deploy that touches startup.
- **Content bundle:** `data/bundle/*.jsonl.gz` + `manifest.json`. Production resyncs by hash (replace or insert, never delete); preview is insert-only.
  - Watch the stories manifest `"resync": "hash"` field (see §6.2).
- **Secrets:** never in chat and never committed. `.env`, `.env.*` and `*.env` stay gitignored. Use the secrets tools only.
- **Deploy checklist:** `deploy_checklist.md`. It covers:
  - X-Real-IP
  - legal text that is still **DRAFT** (entity, grievance officer, contact, DPDP parental consent)
  - `WITCARDS_ENV=production` in the deployment Secrets
  - Mongo log rotation
- **Remaining deploy-health warnings:**
  - optional Supabase backup (its live test can hang)
  - unused requirements
  - the `.env` gitignore notes (false positives)
  - legal DRAFT
- **Old known issues:**
  - The legacy suite has about 44 non-Match failures (stale PIN/auth, rate state, changed texts/counts). They are logged in `phase102/open_issues.md`.
  - Full-src ESLint has 21 pre-existing errors.
  - The old RF test `test_cups_correctness_many` is flaky.
- **138 Match sets** come from questions and have no source Wit Card. They link to "Open chapter"; never auto-link them by word matching.

---

## 9. Independent test brief for Phase 102+103 (ready to send to `e2e_tester`)
- mode `generate`, preview_url `https://witcards-jee--7dwx0gi8.preview.emergentagent.com`, env_slug `witcards-jee--7dwx0gi8`, phase `102`, requirement_doc `phase102/requirement.md`, journeys_doc `phase102/journeys.md`, form_factor `mobile`. Also point it at `phase103/journeys.md`.
- **Acceptance matrix (8 rows maximum):**
  1. Home (JEE and NEET, light and dark) shows the v4 tiles and v3 bubbles, with no white squares; layout 2×3 at 412×915, 3×2 at 673×841 and 800×1280, 1×6 at 1280×800.
  2. Every Home tile and bubble opens its screen. English and LR are Soon, with the badge off the label.
  3. Colleges list, search, detail and Dream work, and the list opens ≤ 2.5 s at 6× CPU.
  4. Physics and Botany subjects open in a fresh profile, with no offline card.
  5. Injected API failure or stall: Retry is shown, there is no white screen, and nothing spins past 8 s.
  6. `/api/art/v1/...` returns webp, and a bad file falls back to the original URL.
  7. Stories formula images render, or fall back to text, and are never broken.
  8. A Match solo round and an RF solo round still play end to end.
- **seed_facts:** guests are enough (see test_credentials.md). The QA clock is off.
- **spec_deviations:**
  - The web cold-start Plan of ≤ 3 s is missed (4.8 s).
  - The Q-10207 fling blanks are still open.
  - The Botany and Zoology label contrast comes from the owner's art.
  - The "New" Match badge covering the pill is W11.

---

## 10. Owner-only items (ask only when needed, in plain Hinglish)
- **Deploy:** after the Phase 102/103 test passes. Then the owner plays one Match round and opens Colleges on his phone.
- **Darker-ink Botany and Zoology tiles:** optional.
- **Budget:** about $13 to finish the JEE content audit (W12).
- **Legal pages:** finalise the Privacy and Terms details.
- **Play Console:** Data safety, content rating, App access ("no login needed"), the closed-testing gate if it applies (12 testers × 14 days), target API 36 and 16 KB checks on the `.aab`, the pre-launch report.
- **Real Android phone run:** the APK checklist (JRN-10208 / Q-10211).

---

## 11. Ideas parked (not approved)
- "Share my Dream college" card (builder suggestion, 23 Dec).

---

## 12. Fork-day plan (do this first in the new session)

### 12.1 Start a FRESH builder
- In the forked session, start `mobile_dev` (background: true) with the §12.2 brief. A fresh builder has no memory, so the brief has to carry all the context.
- If the name is "held by a live instance", don't wait. Retry once, and if that fails, use `e1_expo_frontend_dev` (synchronous) with the same brief.
- Never end a turn waiting on a stuck instance (the 23→24 Dec lesson, §0).

### 12.2 Phase 104 kickoff brief (send as-is, adjusting only if the code moved)
> **SUPERSEDED on 24 Dec (forked session):** phase104/requirement.md + journeys.md were revised (⭐ Formula first, the rotating ∞ Match bubble replacing the three JEE portal rings on Home, glass subject tabs in Match setup, generated Formula/Match art). The brief actually sent is the one in the 24 Dec session; the spec files are the source of truth.
>
> You are the builder for an EXISTING app, Wit Cards: Expo SDK 58 / RN 0.88 / expo-router in /app/frontend, and FastAPI + Mongo in /app/backend (all routes under /api). Preview: https://witcards-jee--7dwx0gi8.preview.emergentagent.com. Production is touched only by the owner's Deploy.
>
> Context:
> - Read /app/memory/product/HANDOVER.md §0–§8 and /app/memory/test_credentials.md.
> - Hard rules: small safe pockets; never delete data or code; tests never drop Mongo data; no student-visible change unless asked; goldens stay 86/86; no startup loop blocking; preview /api/openapi.json stays reachable; owner art is used exactly.
>
> Task, PHASE 104: read phase104/requirement.md (REQ-10401…10411) and journeys.md (JRN-10401…10407).
> 1. **Subject screen** (src/witcards/SubjectScreen.tsx): add a "Formula" heading and a ring row ABOVE ImportantTab (about line 103).
>    - Class 11 then Class 12 rings, with the subject's BubbleFace art, the StoryRing gradient and seen state. A tap goes to /stories/[id].
>    - NEET Biology follows the Botany/Zoology switch. No row for English or LR. Hide the row if loading fails.
>    - Load it after first paint.
> 2. **Home StoriesRow:** after DreamRing, add a coloured-star bubble "Formula" (Icon "star", filled, gold→pink gradient on the glass face, no new download).
>    - It opens a NEW app/formula.tsx listing all of the exam's rings grouped by subject, with seen state.
>    - Fix slot.n / lead. Use MatchPortals as the pattern.
> 3. **Ring ids:** use exactly what GET /api/stories/rings?exam= returns (live ids look like jee-phy-11, while the built-ins in homeConfig.ts look like jee-physics-11).
> 4. **Dream College empty state:** add a new bubble id `dream` using https://static.prod-images.emergentagent.com/jobs/85b19c14-2fc7-42c1-ba50-6c9a06467db9/images/3a1d35d9a6b8f94fc17d4d10eac415de7aea4bc83803342ca8bbc68cd89195c7.jpeg
>    - Keep the alternate as a one-line swap: …/2ea6bb79219903e08027613bd15396d8fdeb02544312d49123c28702854da469.jpeg
>    - Circle-crop it, keeping the sphere and pill. A chosen college still shows its photo.
>    - Don't change the `college` bubble or the Colleges tile.
>    - If /api/art/v1 only allows customer-assets, allow this exact job path or fall back to the original. It must never show broken.
> 5. Don't change any of these: the Match portals, Dream behaviour, the NEET Home rings, Important, story data, seen state or the story API. Home stays pixel-identical apart from the new 2nd slot.
> 6. Then turn the **JEE Match portal ON in PREVIEW** via the real catalog flag (the preview release/portal CLI in features/match/release.py, NOT the dev override). NEET stays OFF, and production portal.json stays unchanged.
>    - Verify /api/match/v1/catalog shows JEE true / NEET false.
>    - Verify the Home row reads Dream, Formula, the Phy/Chem/Maths portals, then English/LR Soon.
>    - Verify a portal tap goes to /match and a solo round plays.
>    - Verify Formula opens JEE 6/6 and NEET 8/8.
> 7. **Tests:**
>    - Every ring is reachable from the Formula screen and the subject screens.
>    - Subject open time is within 50 ms of before (phase102 harness, 6× CPU / Fast 4G).
>    - Goldens and the Match/Stories/RF suites pass.
>    - Shots in phase104/shots/ (412×915, light and dark).
> 8. Write phase104/evidence.md, including the portal command and how to revert it. Report back concisely.

### 12.3 Independent test after 104
- Use the §9 brief, and add these rows from phase104/journeys.md:
  - JRN-10401…10405 with the **portal ON**: the Formula rows, the Formula star and screen, Dream's new icon, and all rings opening.
- spec_deviations, as in §9.

### 12.4 Phase 105 kickoff (after the test passes or is fixed)
- Send phase105/requirement.md and journeys.md. Pockets 1–10 run in order: the audit harness first, then fixes driven by the worst offenders.
- Measure production as the owner uses it, and preview after every pocket.
- Same hard rules. The builder reports only at the end of the phase, or when blocked on owner-only work.
- Then the independent test of 105, and then ask the owner to press Deploy.

### 12.5 Owner-facing status at fork time
- Nothing from Phases 102, 103 or 104 is in production yet; it needs a Deploy after testing. Production runs the 23 Dec morning build, with JEE Match on.
- Botany and Zoology tile labels have low contrast. That is the owner's art, and darker-ink versions are optional.
