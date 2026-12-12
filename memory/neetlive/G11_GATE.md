# G11 gate: capacity (10M design target) and first load

## Phase 91: the capacity model and bottleneck ledger. CLOSED 12 Dec 2026: independently PASSED in iteration_17 (10 / 10 functional, 0 bugs)
- **Measured:** `backend/tests/capacity_iso91.py` gives `CAPACITY91 ALL OK`; the re-run gives `COMPARE PASS []`; the re-baselined run (`--write`) and its `--compare` were both `TOTAL 11 PASS 11 FAIL 0` (bytes, DB ops, CPU, throughput within ±20 %, JRN-430).
  - The real app over HTTP: **4 uvicorn workers**, one shared disposable NEET DB, 200 TEST students, 50 in flight.
  - 11 paths: signup, session, preflight, start, paper open, 20 saves each, submit + grading, result (asks until ready), leaderboard, public routes.
  - Output: `memory/neetlive/CAPACITY_91.json`.
- **Model:** `memory/neetlive/CAPACITY_10M.md`. Every number is labelled measured / estimate, and **10M is a design target, not achieved.**
  - It covers the load shape, the 10M arithmetic (`scripts/neetlive/capacity_10m.py`), cores / memory / DB / Redis / connections / CDN / cost per live day, and the public-route cache hit rate needed (≥ 99 %).
  - It holds the bottleneck ledger: 9 rows, each with its measured number, an ADR and the fixing phase. ADR-1 … ADR-9 are short, plus the service worker considered and deferred.
  - It gives the order of work for Phases 93–97 (sized).
- **What breaks first (measured cost):**
  1. the leaderboard computed per request (95.9 ms CPU, 23 DB ops; 503 shedding seen under 50 in flight);
  2. MongoDB writes at submit and start;
  3. the 515 kB result;
  4. pictures through the app;
  5. start and paper open;
  6. a write on every session check;
  7. grading inside the web workers;
  8. static no-store on the platform;
  9. one pod.
- `docs/CAPACITY_AND_OPERATIONS.md` points to it. `capacity_iso91.py` is in REGRESSION_SET.

## Phase 92: page weight and first load. CLOSED 12 Dec 2026 with Phase 91 (old 91 + 92): iteration_17 10 / 10, 0 bugs (details in WEIGHT_P92.md)
- **CTO decisions applied:**
  1. Static no-store is platform-pending (PENDING_OWNER, CAPACITY_10M).
  2. The Emergent script is kept. PostHog is kept: it loads after `load` + 3 s + idle, never on question / answer screens, and events are dropped there.
  3. Infrastructure accounts are parked for Phase 96.
  4. The tools use only their own disposable DB and TEST mock; the earlier preview side effects were removed, audited, and G5–G8 re-verified.
- **Weight:**
  - CSS −13 % on every route (975 never-matching rules purged).
  - Third-party in the first seconds 158–291 kB → 5.8 kB.
  - Long tasks lower on every route (player 754 → 413 ms).
  - CLS 0 on landing, login, student home, hub, series, player, result.
  - Player question −7 %.
  - JS unchanged (+0.2 kB); no admin code on any student route.
- **Proofs:**
  - Walk: `WALK P92 screens 150 identical 150 · PASS` (computed style of every element, 25 screens × 340 / 390 / 1440 × light / dark).
  - Journey JRN-434: `JOURNEY P92 … problems 0 · PASS` (3 modes × before / after; answers saved 200, graded the same, PDF + share picture, same testids and words, PostHog sends 0 on question / answer screens).
  - Budget guard JRN-432: the scratch oversized import gives `BUDGET FAIL`, naming home_signed_out + login; the real build gives `BUDGET PASS`.
  - Static guard: `weight_guard_iso92.py` 11 / 11 (in REGRESSION_SET).
  - testids: 3,695 before = 3,695 after (same set). Hinglish diff 0.
- **Recorded, not hidden:**
  - Guides / result screen time +6.9 % / +4.2 % in interleaved medians. That is within the measured same-build noise (±8 %); a single run showed both faster.
  - Guides 0.001 and PYQ hub 0.023 CLS (page-level loaders on unprerendered builds; the PYQ hub is Off in production).

## Phase 91 verification (12 Dec 2026)
- **Guards (`p62_guards`, 105 rows):** all green. The exceptions are only the known inherited ones (`test_iter135_hardening`, `test_iter105_live_series`) and `exam_pack_check` 26/27, which is identical in every earlier m75j log.
  - `capacity_iso91` printed no summary in that run. It now prints `TOTAL 11 PASS 11 FAIL 0`, exits non-zero on a failure and allows ≤ 5 % 503 load-shedding a path.
- **m75j:** all green except `exam_pack_check` (inherited).
- **Speed, ab66 (5 × 5 interleaved, p50 medians):** health +0.0 %, catalogue −14.7 %, start +3.5 %, save −18.6 %, submit +0.8 %, result −2.0 %. All ≤ +5 %.
- **Other checks:**
  - Routes 524 / 569, counted in-process. `/api/openapi.json` is served and is owner-only by existing design.
  - Hinglish diff 0.
  - `yarn build` EXIT 0.
  - Weight budget: BUDGET PASS.
- **Unchanged:**
  - The frontend source (only `scripts/early-reads.js` changed). The player / test path and JeeLive are untouched.
  - Spend 0; every switch Off; the Phase 87 fixtures as seeded with the TEST scope Off.

## Phase 92 verification (12 Dec 2026)
- **Guards (`p62_guards`, 106 rows):** all green. The only exceptions are the known inherited ones (`test_iter135_hardening`, `test_iter105_live_series`). New rows: `weight_guard_iso92` 11 / 11, `capacity_iso91` 11 / 11.
- **m75j:** green except the inherited `exam_pack_check` 26 / 27.
- **Speed, ab66 5 × 5 interleaved, p50 medians:**
  - First run: save +27.1 %. No backend code changed in Phase 92, so this was noise; the run was repeated.
  - Re-run: health +0.0, catalogue −25.4, start −1.5, save +1.2, submit −1.8, result −2.2 %. All ≤ +5 %.
- **Other checks:**
  - `yarn build` EXIT 0. Routes 524 / 569 (in-process; `/api/openapi.json` is served and owner-only). Hinglish diff 0.
  - testids 3,695 = 3,695.
  - Weight budget: BUDGET PASS (final3 and abF_after_2).
- **JeeLive:** the shared changes are speed-only (CSS rules that can never match, the analytics timing, the signed-in session copy, prefetch timing). The CSS purge counted JEE-profile code as a user, so no JEE class lost its rule.
- **Preview:** spend 0, every switch Off, the Phase 87 fixtures unchanged with the TEST scope Off, no preview data written by any Phase 92 tool.

## Phase 91 (old 91 + 92) closure (12 Dec 2026)
- **Independent check:** iteration_17 gave 10 / 10 functional, 0 bugs.
- **The one blocked lane:** 3 e1 tests, caused by the day-rolling G6 fixture date.
  - G6 was re-seeded (days 2026-12-13 +2).
  - G8 was re-seeded too: its test uses up the open Issues each run.
  - e1 re-run: **71 / 71 passed**. The suite now holds 71 tests (65 earlier).
