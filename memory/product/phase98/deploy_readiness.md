# Match JEE: deploy readiness (read-only analysis, 22 Dec 2026)

**Bottom line: not ready yet.** Turning the flag on is not enough.
- **Match content:** the production database would have no Match content.
- **Wit Cards:** the production database holds only the 40 Wit Cards from the content bundle. The preview has 13,403 live ones.
- **Flag:** there is no safe path today to set the portal flag in production.

All three gaps can be fixed at $0 with one small backend pocket and two secrets (see the plan). Nothing in this analysis changed code, data or services.

## (a) Production database: its own, not the preview's
- **Preview:** `backend/.env` has `MONGO_URL="mongodb://localhost:27017"` and `DB_NAME="test_database"`. That Mongo lives inside the preview pod.
- **Production:** the deployed app gets the platform's managed MongoDB. MONGO_URL and DB_NAME are *system* secrets, filled by the platform.
- **Evidence:**
  - `features/colleges/mode.py` (phase 43c) tells preview and production apart by exactly this: a localhost Mongo host means preview, anything else means production.
  - The content bootstrap exists because production starts from an empty database.
- **Consequence:** nothing written on the preview — Match sets, packs, chapters, portal flag, Wit Cards made by the lanes — reaches production unless it travels with the code.

## (b) How content reaches production today
There is exactly one path. On every backend start, the lifespan runs `features/content/bootstrap.py`. It reads `backend/data/bundle/` (checked in with the code), verifies sha256 against `manifest.json`, and **inserts missing documents only**. It never updates or deletes, and it skips a collection whose count is already at least the manifest's. Content cards are the one exception: `resync` re-applies them by their `wc.synced` / `wc.removed` mark.

| Content | In the bundle (manifest) | Preview now | Production gets |
|---|---|---|---|
| content_cards (RF questions) | 38,577 (17 Dec) | 38,577 | all ✓ |
| story_rings (Stories) | 42 | 42 | all ✓ |
| colleges | own release bundle (`data/colleges/release`, `college_release.start()`) | — | ✓ |
| **witcards (Wit Cards / Chapter Stories)** | **40** (built 11 Dec) | **14,727 (13,403 live)** | **40** ✗ |
| **match_v1_chapters / match_v1_packs / match_v1_sets** | **not in the bundle** | 75 / 714 (75 current) / 4,442 (4,360 published) | **nothing** ✗ |

- **How Wit Cards and Stories got there:**
  - Stories: `features/stories/importer.py` writes `story_rings` into the bundle, then bootstrap inserts them.
  - Wit Cards: the 40 seed cards went in through `content_build/export_bundle` (keys content_cards, witcards, content_tables, content_meta).
  - The lane-made Wit Cards (Phase 6x–9x) were never exported, so the bundle hasn't been rebuilt for witcards since 11 Dec.
  - There is no sync job or production push, and no code anywhere calls a production host.
- **Match JEE content on the preview** (chapters with set_count > 0): Physics 29 (1,008 sets), Chemistry 21 (2,127), Mathematics **25** (1,225). Your note said Maths 22; 25 chapters are dealable, the smallest being 3D geometry with 20 sets. NEET has 0 Match chapters.
- **Without a fix, production with the flag on would show:**
  - The catalog with no Match chapters: set_count 0 → "Coming soon", or empty decks.
  - Every "Open card" as "Card unavailable".
  - Chapter Stories with 40 cards.
- **Sizes:**
  - Current packs (75): 10.9 MB raw / 1.5 MB gzip.
  - All sets: 11.0 MB / 1.5 MB.
  - Chapters: under 0.1 MB.
  - witcards: 83.6 MB raw / **18.5 MB gzip**.
  - The old 639 superseded packs (82 MB) are not needed in a fresh production database.

## (c) Turning the JEE flag on in production
- **What the CLI touches:** `python -m features.match.portal set JEE on --by …` uses `sync_db()`, which takes MONGO_URL/DB_NAME from the process environment or `backend/.env`. From our shell that is **the preview database only**. We have no shell inside the production pod, so the CLI cannot reach production.
- **Why the bundle won't do:** a flag document shipped in the bundle is a bad fit. Bootstrap is insert-only, so a later "off" in the bundle would never apply, and the rollback would fail.
- **Proposed safe path, with no HTTP write endpoint ($0, about 10 lines in `portal.py`):**
  - Add a deploy-time setting `MATCH_PORTAL` (e.g. `JEE`), set **only** in the Deployment Secrets live slot, never in `backend/.env` (new .env keys are copied to production).
  - `portal_flags()`: when MATCH_PORTAL is present in the environment it is authoritative (exams listed = on, others off; empty = all off). When it is absent, the DB flag applies as today, so the preview keeps its CLI.
  - NEET can't be turned on by it unless it is listed explicitly. The rule "NEET off until W18" stays in code: NEET is ignored without `MATCH_PORTAL_ALLOW_NEET=1`.
  - On startup, log a `match_flags_log` row `{by: "env MATCH_PORTAL", on: […]}` whenever the effective flags change, so the audit trail exists.
- **Rollback is the same path:** set MATCH_PORTAL to empty in Deployment → Secrets and redeploy. It takes effect in minutes, with no data loss.

## (d) DEV_ROUTES and MATCH_DUEL_BOT_WAIT_S cannot exist in production
- **What reads them:**
  - `DEV_ROUTES` is read only by `features/match/duels/api.py` (_gate, bot wait), `duels/cups.py:216` (Cup Night JEE), `rewards.py:67` and `learning.py` (the gate).
  - `MATCH_DUEL_BOT_WAIT_S` is read only in `duels/api.py:49`, and only when DEV_ROUTES == "1".
- **Where they are set:**
  - DEV_ROUTES is set in exactly one place: the preview container's `/etc/supervisor/conf.d/supervisord.conf`, as `[program:backend] environment=APP_URL="https://75d6899d-….preview.emergentagent.com",INTEGRATION_PROXY_URL=…,DEV_ROUTES="1"`.
  - That file is container-local. `git ls-files` contains no supervisor conf, so it is not part of the code that deploys.
  - MATCH_DUEL_BOT_WAIT_S is set nowhere (not in supervisor, either .env, or secrets).
- **Not in secrets or .env:** neither key is in `backend/.env`. The secrets list (checked with secrets_list) shows no DEV_ROUTES and no MATCH_* key.
- **The guard can't run in production:**
  - The only code that writes DEV_ROUTES is `watchdog.preview_dev_routes_guard()`. It is called only from the watchdog loop (`features/witcards/engine/watchdog.py:170`).
  - That loop runs only as the supervisor program `wc_postgate` in `/etc/supervisor/conf.d/witcards_lanes.conf` (preview container only, not in the repo).
  - Even there it edits a line only if that line contains `preview.emergentagent.com`.
  - The backend app never imports or starts the watchdog. The lifespan starts only bootstrap, home seed, indexes, the RF cups loop, the colleges release and the backup loop.

## (e) EXPO_PUBLIC_DEV_ROUTES in the production build
- **It will be set:** it is in `frontend/.env` and in the Secrets live slot as `EXPO_PUBLIC_DEV_ROUTES` (shared), so the production build inlines "1".
- **It has no effect:**
  - Every use is ANDed with `__DEV__`, which is false in a production build:
    - `app/design-lab.tsx:7` — `DEV_ROUTES = __DEV__ && …`. DuelBoard, PlayScreen (`__matchAuto`) and the gate (`gate.tsx:15`) all import this constant.
    - `portal.ts:74` — the `match.portal.dev` override: `__DEV__ && … === "1"`.
    - `app/match-lab.tsx` — requires the lab only under `__DEV__` (statically folded out).
    - `app/match/lab-traps.tsx` — `!__DEV__ || !DEV_ROUTES` → null.
  - `findTrap` lives in `src/match/engine/dev.ts` and is imported only by `engine/test/rules_v1.ts`. No runtime import, so it isn't bundled.
- **Recommendation:** set the live slot of EXPO_PUBLIC_DEV_ROUTES to "0" anyway. It costs nothing and is defence in depth.

## (f) Anything else that would break or leak
- **Cup Night loops:**
  - The Match Cup Night loop (`duels/cups.py`, router startup, `MATCH_CUP_LOOP` default "1") will run in production, every 3 s, about 1 ms per tick.
  - It draws a JEE Match Cup Night only when `night_open("JEE")`, i.e. the JEE portal flag is on (no DEV_ROUTES in production). With JEE on, production gets a Match Cup Night daily at 21:00 IST (doors 20:30) — intended in 97c. Confirm the owner wants it from day one.
  - RF's Cup Night is untouched.
  - No QA clock rows (`rf_qa`) exist in production, so it runs on the real clock.
- **Watchdogs and paid lanes:**
  - They run only as preview supervisor programs (`witcards_lanes.conf`).
  - Each lane also refuses without `WC_CONTENT_LANES_PREVIEW=1` (`supervised.require_preview`) and without a live watchdog parent.
  - Match factory v2 goes through `factory.py` → `require_preview`.
  - Nothing in the backend app spends or starts a lane, so production can neither spend nor write content.
- **Backups:**
  - `backup74.start_loop()` runs in production and needs `WITCARDS_ENV=production` in the Secrets. Without it, production backs up to `backups/unknown-env/`. This is deploy checklist item 5 and is still not in the secrets list.
  - It uses the shared SUPABASE secrets, which are present.
- **Disk:**
  - On the preview, /app has 563 MB free (95% used, mostly the 708 MB .git). The lanes pause at 400 MB.
  - Adding about 22 MB of bundle (witcards 18.5 + Match 3) is fine. Production's disk is the platform image.
- **Env keys:** no new backend `.env` keys since the Match work started, and no Match key in `.env`. Secrets live: EMERGENT_LLM_KEY, SUPABASE_URL/SERVICE_ROLE_KEY, OPENVERSE_*, GITHUB_CONNECTION_ID, APP_SHARE_URL (test/live separate), EXPO_PUBLIC_DEV_ROUTES and EXPO_PUBLIC_SHARE_URL. Missing for production: WITCARDS_ENV and the proposed MATCH_PORTAL.
- **New collections in production:**
  - Growth from student play is small: match_sessions about 1 KB per round, match_learning_refs about 1–2 KB per finish, match_fact_stats one row per (player, fact).
  - Indexes are created at startup (learning) or lazily (portal, duels).
  - About 3 MB of seeded content (above).
- **Rewards:** once JEE is on, Match pays XP and coins into the shared `rf_profiles`, within the 3,600 XP / 850 coin daily caps (97a). That is intended. RF boards and streaks are untouched.
- **NEET:** it stays off. No NEET Match chapters exist; Cup Night and duels refuse NEET.

## Step-by-step deploy plan (proposed; steps 1–3 need your approval)
1. **Backend pocket ($0):**
   - (i) `features/match/release.py`: `export` the 75 chapters, current packs and published + retired sets to `data/match/release/` (sorted, gzip mtime 0, sha256 manifest). Its `start()` runs at backend start, in the background, like the colleges release:
     - Packs are insert-only by content_hash.
     - Sets are replaced by set_id when the bundle's copy differs.
     - A chapter row is moved to the bundle's content_hash only after its pack exists.
     - It is idempotent and never touches player data.
   - (ii) `features/match/portal.py`: the MATCH_PORTAL env seam from (c).
   - (iii) Wit Cards — *outside Match; needs your OK*:
     - Rebuild `data/bundle` with `content_build.export_bundle` so witcards carries all 14,727 cards.
     - Extend `bootstrap.resync` to witcards by its `hash` field, so the 40 old copies and future hides or aliases reach production.
2. **Preview dry run:**
   - Load both bundles into a scratch database (`<DB>_scratch_release`).
   - Compare counts and hashes with the preview, check that Open card resolves 100% of card-sourced sets, then drop the scratch database.
   - Run the Match + RF suites and the deployment_agent health check.
3. **Secrets (Deployment → Secrets, live slot only):** `MATCH_PORTAL=JEE`, `WITCARDS_ENV=production`, `EXPO_PUBLIC_DEV_ROUTES=0`.
4. **Publish.**
5. **Verify on production:**
   - `/api/health/content` shows witcards inserted and files_ok true.
   - `GET /api/match/v1/catalog` shows portal `{JEE: true, NEET: false}` and the JEE chapter counts 29 / 21 / 25.
   - A guest plays one solo round. The finish is verified, a reward is shown, Open card works.
   - Quick Match pairs with a practice rival after 20 s.
   - `/cups/night` answers 200 for JEE and 404 for NEET.
   - Duel routes answer 404 for a NEET chapter.
6. **Watch the first 24 h:** backend errors, the match_payouts rate against the caps, Cup Night at 21:00.

## Rollback plan
- **Flag off, same path:** Deployment → Secrets → `MATCH_PORTAL=` (empty), then redeploy.
  - The app shows "Coming soon" for Match, and Match routes, rewards and Cup Night stop (all are gated by the flag).
  - Students' Match history stays. Rapid Fire is unaffected.
- **Code rollback:** the platform's Rollback to the previous checkpoint, then redeploy. Bundles are insert-only, so the seeded content stays and is harmless.
