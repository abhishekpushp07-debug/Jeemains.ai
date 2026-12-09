# Phase 2 · Isolated suite baseline I: exam core (G0, part 2 of 4)

Phase version: phase-2
Context: `../overview.md`; pockets: `../plan/G00_G01.md` › Phase 2; fixed pockets A / Y / Z: `../plan/README.md`. What Phase 1 delivered: `/app/memory/NEETLIVE_GATES.md` › G0 (522 routes under contract, lock at `scripts/neetlive/solo.sh` → `/root/p2/solo.sh`, smoke suite chapter_time244 13/13, A2 = 215 modules, A6 = 596 suites).

## Overall goal
Run every exam-core isolated suite of appendix A6 exactly once, alone, through the lock, on throw-away `tejas_isolated_*` databases, and record each result with its reason in a ledger. This is the baseline every later phase is compared with. **No application code changes.** Environment problems (a missing package, a missing system tool, a path) are fixed. Code defects are only recorded, with their root cause; they get fixed in Phase 4.

Exam-core scope (A6 rows whose module is one of): auth, staff_credentials, phone, rate_limits, account_delete, names, me_prefs, rank_details, route_contracts, request_contracts, http_limits, runtime, json limits, attempts, live_window, packs, answers, timeline, scoring, immutable ledger, corrections, jobs, maintenance cron, media, pictures, analysis_build, analysis, analysis_rules, analysis_api, class_stats, cohorts, analysis_pdf, mock_solutions, manual_solutions, one_solution, ai_solutions, misfire, misfire_mock, question_reports, reviews, my_tests, library; plus the root legacy tests `backend/test_*.py`, `backend/backend_test*.py`, `/app/backend_test.py`, `/app/test_*.py`.

Known from Phase 1: `pip install -r requirements.txt` fails on the pinned litellm link (already installed at the right version). Don't "fix" requirements.txt in this phase; record it.

## Functional requirements
- REQ-25 [always] Every exam-core suite in scope shall be run exactly once in this phase, through the lock.
- REQ-26 [always] Each suite run shall use its own `tejas_isolated_*` database, never `DB_NAME`.
- REQ-27 [state] While one suite holds the lock, the system shall make any other suite wait.
- REQ-28 [always] The ledger `/app/memory/neetlive/suite_ledger.csv` shall hold one row per suite in scope: suite path, module, pass count, fail count, status (PASS / FAIL / SKIP / OBSOLETE), class (defect / needs content / harness / environment), reason, log path.
- REQ-29 [unwanted] If a suite fails, then the ledger shall name its root cause class with one plain reason line and a log path.
- REQ-30 [unwanted] If a failure is caused by the environment, then the builder shall fix the environment and re-run that suite once.
- REQ-31 [unwanted] If a failure is a code defect, then the builder shall leave the code unchanged and add it to `/app/memory/neetlive/FIX_LIST.md` with file:line and the root cause.
- REQ-32 [always] Phase 2 shall change no file under `backend/tejas/`, `backend/server.py` or `frontend/src/`.
- REQ-33 [always] The real database's counts (students, attempts, sessions) shall be the same after the phase as before it.
- REQ-34 [always] No suite shall make a request to any JeeLive host or spend AI money (AI stubbed).
- REQ-35 [event] When a root legacy test needs a live server or real data, the system shall mark it OBSOLETE or SKIP with that reason rather than point it at real data.
- REQ-36 [always] The G0 entry in `NEETLIVE_GATES.md` shall get a Phase 2 block with the totals (suites run, PASS, FAIL by class) and pockets A–Z proof lines.

## Quality requirements
```
Q-7  Tag: Safety.RealDataUntouched
     Scale: change in students / attempts / sessions counts on DB_NAME
     Meter: read-only counts before and after the phase
     Must: 0
     Plan: 0
```
```
Q-8  Tag: Coverage.ExamCore
     Scale: % of in-scope A6 suites with a ledger row
     Meter: script comparing A6 rows to ledger rows
     Must: 100
     Plan: 100
```
```
Q-9  Tag: Trust.Honesty
     Scale: ledger FAIL rows without a class + reason + log path
     Meter: script over the ledger
     Must: 0
     Plan: 0
```
```
Q-10 Tag: Safety.NoCodeChange
     Scale: files changed under backend/tejas, backend/server.py, frontend/src since Phase 1
     Meter: git diff --name-only
     Must: 0
     Plan: 0
```
```
Q-11 Tag: Hygiene.TestDatabases
     Scale: tejas_isolated_* databases left behind by suites that are meant to drop theirs
     Meter: listDatabases after the phase
     Must: 0 unexplained (newer harnesses that keep their DB are listed in /root/p2/kept_test_dbs.txt)
     Plan: 0 unexplained
```
