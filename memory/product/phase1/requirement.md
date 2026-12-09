# Phase 1 · Boot and safety baseline (G0, part 1 of 4)

Phase version: phase-1
Gate: G0 "The copy boots" (`/app/docs/neetlive/07_GATES.md`). Product context: `/app/memory/product/overview.md`.

## Overall goal
Prove the JeeLive copy is whole and safe before anything is changed: it installs, starts and answers on NeetLive's own empty database, it cannot reach any JeeLive address, and the project memory that every later phase writes into exists. **No application code changes in this phase.** Allowed changes: installing dependencies, three preview `.env` lines (blanking JeeLive addresses), memory files, a test-lock script outside the app code, regenerated appendix files.

Working method: `overview.md` › "Working method" (lean context always on, the pocket contract in `plan/README.md`). Known at the start (read-only check by the orchestrator, 9 Dec): backend FATAL on `ModuleNotFoundError: fitz` (requirements not installed), frontend `craco: not found` (node modules not installed); preview `.env` has `JEELIVE_APP_API=https://jeelive-mobile.emergent.host/api`, `JEELIVE_SITE_URL=https://jeelive.ai`, `RAPID_FIRE_RETURN_URLS=<jeelive-mobile>/api/arena/website-signin`; `app_connect.py:25` reads `os.environ["JEELIVE_APP_API"]` (so the name must stay present, value empty); `/api/openapi.json` is owner-only by design (`server.py:309`), keep it so.

## The 26 pockets
Each pocket is independent: it touches only what it names, and its proof is written in the G0 entry of `memory/NEETLIVE_GATES.md`.

| Pocket | Name | Touches only |
|---|---|---|
| A | Read the guide + `memory/skills/HERE.md`; reading note | `memory/neetlive/P01_READING.md` |
| B | Safety pre-cut: blank `JEELIVE_APP_API`, `JEELIVE_SITE_URL`, `RAPID_FIRE_RETURN_URLS` in preview `backend/.env`, one line at a time | 3 lines of `backend/.env` |
| C | Backend dependencies (`requirements.txt`) and system packages (`.emergent/system_deps.txt`) installed | pod packages |
| D | Frontend dependencies installed; frontend RUNNING | `frontend/node_modules` |
| E | Backend starts clean; route-contract check passes; counts recorded | none (read logs) |
| F | Own empty database proven (name, collection counts, 0 students, 0 attempts) | none (read only) |
| G | What first start seeded recorded (exams still JEE Main/BITSAT/COMEDK, switches) | none (read only) |
| H | `GET /api/health` answers | none |
| I | `/api/openapi.json` answers for the owner session | none |
| J | Landing `/` opens signed out | none |
| K | Staff sign-in `/owner-login` works; `/app/memory/test_credentials.md` written | memory file |
| L | Super Admin `/super-admin` opens with its tab row and empty content | none |
| M | TEST student sign-up (made-up number) → Home; recorded, then removed or marked Test account | test data only |
| N | Crons: `crons.yml` targets this project's own `{{BASE_URL}}`; maintenance cron refuses without secret, accepts with it | none |
| O | Event collector: with no `JLIVE_TRACKING_SECRET_KEY`, no event leaves the server | none |
| P | Storage: with no `SUPABASE_*`, files go to this project's Emergent storage; no write to bucket `jeelive-jeelive-ai` | none |
| Q | Cache: with no `UPSTASH_*`, the shared cache uses the MongoDB fallback | none |
| R | Rank/Dream/Mission with blank app address answer "try again" (503) and never sign the student out | none |
| S | Test lock recreated (`/root/p2/solo.sh` equivalent) | script outside `/app/frontend` and `/app/backend/tejas` |
| T | One smoke isolated suite run through the lock (proves the harness, not the baseline) | isolated DB only |
| U | `docs/neetlive/tools/make_inventory.py` re-run; A1–A6 baseline counts recorded | `docs/neetlive/appendix/*` |
| V | `memory/NEETLIVE_GATES.md` created, G0 entry opened (template from 07_GATES.md) | memory file |
| W | NeetLive block on top of `memory/CHANGELOG.md` with MACHINE/LOCAL marks and "Taken from JeeLive up to 2026-12-09 (commit 7788ed84)" | memory file |
| X | `memory/neetlive/PENDING_OWNER.md` and `memory/neetlive/DECISIONS.md` written | memory files |
| Y | Network-recorded browser walk (landing, sign-in, Home, Super Admin): zero requests to any JeeLive host | none |
| Z | Phase record: `git diff --stat` shows only the allowed changes; NeetLive status block on top of `memory/PRD.md` | memory files |

## Functional requirements
- REQ-1 [always] The system shall run on this project's own database (`DB_NAME` set by the platform), never on any JeeLive database.
- REQ-2 [always] The preview configuration shall hold an empty value for `JEELIVE_APP_API`. (interpreted: safety pre-cut before G1)
- REQ-3 [always] The preview configuration shall hold an empty value for `JEELIVE_SITE_URL`. (interpreted)
- REQ-4 [always] The preview configuration shall hold an empty value for `RAPID_FIRE_RETURN_URLS`. (interpreted)
- REQ-5 [event] When the backend starts, the system shall log a clean start with every route covered by a contract.
- REQ-6 [unwanted] If a route has no contract, then the system shall refuse to start (existing JeeLive behaviour, unchanged).
- REQ-7 [event] When `GET /api/health` is called, the system shall answer HTTP 200.
- REQ-8 [event] When the owner session calls `GET /api/openapi.json`, the system shall return the API contract.
- REQ-9 [unwanted] If `GET /api/openapi.json` is called without an owner session, then the system shall refuse it (existing behaviour).
- REQ-10 [event] When a signed-out visitor opens `/`, the system shall show the landing page.
- REQ-11 [event] When staff sign in at `/owner-login` with the preview staff login, the system shall open `/super-admin`.
- REQ-12 [unwanted] If the staff password is wrong, then the system shall refuse the sign-in with its existing message.
- REQ-13 [event] When the owner opens `/super-admin`, the system shall show the tab row (Library, Students, Team, Student Choice, High chance, Solution button, Matched, Score 200, Level aur Tags, Final check, Guides) and the storage badge.
- REQ-14 [event] When a TEST student signs up with a made-up phone and 4-digit PIN, the system shall open Home.
- REQ-15 [unwanted] If the cron maintenance endpoint is called without `WEBHOOK_CRON_SECRET`, then the system shall refuse it.
- REQ-16 [always] The system shall send no event to the JLive collector while `JLIVE_TRACKING_SECRET_KEY` is empty.
- REQ-17 [always] The system shall store files only in this project's own storage.
- REQ-18 [state] While `UPSTASH_REDIS_REST_URL` is empty, the system shall serve the shared cache from the MongoDB fallback.
- REQ-19 [state] While the app-server address is empty, the system shall answer Rank, Dream and Mission calls with 503 "try again".
- REQ-20 [unwanted] If the app server is unreachable, then the system shall keep the student signed in.
- REQ-21 [always] The system shall make no network request to jeelive.ai, jeelive-mobile.emergent.host, tribeapp.pro or the bucket jeelive-jeelive-ai from any screen walked in this phase.
- REQ-22 [always] Phase 1 shall change no file under `backend/tejas/`, `backend/server.py` or `frontend/src/`.
- REQ-23 [always] Isolated suites shall run one at a time through the recreated lock.
- REQ-24 [always] The project memory shall hold `NEETLIVE_GATES.md`, the NeetLive changelog block, `PENDING_OWNER.md`, `DECISIONS.md` and `test_credentials.md` at phase end.

## Quality requirements
```
Q-1  Tag: Safety.JeeLiveIsolation
     Scale: requests to any JeeLive host during the walk
     Meter: browser walk with network log (landing, sign-in, Home, Super Admin) + backend outbound log, 1 run
     Must: 0
     Plan: 0
```
```
Q-2  Tag: Safety.NoCodeChange
     Scale: files changed under backend/tejas, backend/server.py, frontend/src
     Meter: git diff --stat against commit 7788ed84
     Must: 0
     Plan: 0
```
```
Q-3  Tag: Data.Separation
     Scale: students, attempts, audits in the database at phase start
     Meter: read-only count on DB_NAME
     Must: 0
     Plan: 0
```
```
Q-4  Tag: Boot.Time
     Scale: seconds from supervisor start to /api/health 200
     Meter: timed restart, 3 trials
     Must: 90 (estimate)
     Plan: 30
```
```
Q-5  Tag: Pages.FirstLoad
     Scale: ms to landing page visible at 390 px on preview
     Meter: browser walk, 3 trials, median
     Must: 5000 (estimate; dev server)
     Plan: 2500
```
```
Q-6  Tag: Trust.Honesty
     Scale: proofs in the G0 entry without evidence (log line, count, screenshot path)
     Meter: human read of NEETLIVE_GATES.md
     Must: 0
     Plan: 0
```
