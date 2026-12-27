# Phase 107 · L1 Launch safety net — evidence (26 Dec 2026)

Students see no change. Every pocket is additive and can be reverted on its own.

| REQ | Pocket | Where | Proof |
|---|---|---|---|
| 10701 | Backup + restore drill | `mongodump --gzip` → `/tmp/backups/test_database-20261226T1555.archive.gz` (1.15 GB). Drill: a separate throwaway mongod on `/tmp/drilldb:27019`, then `mongorestore` and a count compare (`scripts/p107_restore_check.py` holds the same compare for the in-place variant) | **105/105 collections, 781,825 docs, 0 mismatches** (live-churn logs such as perf/sessions/auth_limits are excluded from the strict compare). See the note below. |
| 10702 | Parity table | `phase107/parity.md` | features, flags, env key **names**, release, portal |
| 10703 | Dev/lab routes locked | `/design-lab`, `/match-lab`, `/face-lab`: `__DEV__` gate, false in every production build. `/perf-lab`: DEV_ROUTES **and** a preview/localhost backend (new). `/api/perf/v1/sessions`: 404 in production (P106) | prod build → `<Redirect href="/">` |
| 10704/05 | Owner speed read | `GET /api/perf/v1/owner/sessions` and `/owner/errors`, header `X-Owner-Token` = env `OWNER_ADMIN_TOKEN` (hmac compare). Otherwise **404**. Rows have no session id, and the device is reduced to model/os/cores/mem/width | `tests/test_phase107.py` |
| 10704 | Owner speed page | `/owner-speed` (no link anywhere). The token is held in memory only. It shows per-surface median Speed Score, sessions S1–S8, and the error digest | UI smoke PASS |
| 10706/07 | Beacon CORS + rate limit | `text/plain` simple request (P106 part 3). CORS `*` covers the production web origin, and native needs no CORS. New: **20 batches/session/10 min, 3000/10 min per process**, extra batches dropped silently (still 204) | 25 posts → ≤20 stored |
| 10708 | `/api/health/deep` | db ping plus counts/timings of colleges, content_cards, college_stories, perf_beacons, and the mode | `ok: true, mode: preview, 2.4 ms` |
| 10709 | Smoke scripts | `scripts/p107_smoke_api.py <base>` (8 checks), `scripts/p107_smoke_ui.mjs <app-url>` (7 routes, blank/uncaught check) | API **SMOKE OK** (public preview URL), UI **SMOKE OK** (home 3.9 s cold, others ≤1.6 s) |
| 10710/11 | Crash counts + digest | `recordCrash()` in `src/perf/meter.ts`, called from `Stability.report()`. It sends error **name** + screen + surface + build only (no message, no stack, no id), rides the next beacon, and is stored as daily counters in `perf_crashes` | `/owner/errors` shows counts |
| — | Rollback runbook | `phase107/rollback.md` | |
| — | Owner Deploy checklist (Hinglish) | `phase107/deploy_checklist.md` | |

## Incident found while drilling (fixed in the same pocket)
- The first drill restored into the **live** mongod. `/app` is a 9.8 GB volume and also holds mongod's data, so it filled to 100%. mongod restarted, and the mobile service lost its `/tmp/.frontend_deps_ready` marker (preview gave 502).
- Fix: the scratch database was dropped, the archive moved to `/tmp` (root fs, 117 GB free), the marker was restored after checking node_modules, and mobile was restarted. Live counts were re-verified equal to the backup. The runbook now says **never restore a full copy into the live mongod**.
- `/tmp/backups` does not survive a container rebuild. A durable off-box copy needs the owner's storage. *Pocket blocked → noted*.

## Suites
- Match (incl. goldens phase 91/98), Phase 102–107, Stories: **231 passed, 1 failed**. The failure is the known order flake `test_rf_bank_parts_and_pool_byte_identical`, which passes alone. Excluded: legacy `test_phase34a…every_ring` (expects 10 slides; rings have 40, pre-existing since P102) and `test_phase74_storage` (hits live object storage, hangs).
- `/api/openapi.json` 200. JEE portal ON / NEET OFF unchanged.

## Owner token
- Preview value is in `/app/memory/test_credentials.md`. On first Publish it copies to Deployment → Secrets (`OWNER_ADMIN_TOKEN`), where the owner can rotate it.

## Independent test (iteration_93): 18/18 backend checks; every requested mobile-web flow worked
Fixed after the test:
- Owner rows now keep `memory_gb` and `width` (the key names were wrong).
- `by_surface.sessions` is now the true distinct-session count; `listed` is the latest 200 that were scored.
Known and accepted:
- The beacon rate limit lives in process memory, so it is per worker and resets on restart. It only guards against floods.
- Design nits are logged for P109+: the Dream label truncates long short names; the search placeholder contrast; Top-card whitespace; the Compare "x" hit area.
