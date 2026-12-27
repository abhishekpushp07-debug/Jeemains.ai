# Phase 119: L13 Full launch regression

Version: phase-119 (27 Dec 2026). Root runs it with the independent tester on preview commit 40aade58, the Deploy candidate.

## Goal
Every student-facing feature works on JEE and NEET, light and dark, on phone width (412×915) with spot-checks at tablet width, using the exact build and data that will be deployed. Nothing is changed during the run.

## Scope (journeys from earlier phases that must still hold)
- **Home and Explore:**
  - the ⭐ Formula, 🎯 Dream (target art + short college name) and ∞ Match bubbles (P104/P108);
  - the tiles;
  - Soon items (English, LR, NEET Match) (P109).
- **Wit Cards:** subjects, Formula row, Important deck, chapters (P104, P110 content).
- **Rapid Fire:** solo round, verified-first (P114/P115), daily (`/api/rf/daily` fix).
- **Match:** glass tabs, chapter pick ≤ 5, a round to results (≤ 400 ms), guide once, sounds off by default, resting note (P104, P113).
- **Rank:** JEE tools (JoSAA/CSAB/COMEDK/WBJEE/BITSAT); NEET Rank with MCC + the state picker (MH and BR ON, others "Not published" + link) (P111/P112).
- **Colleges:** names only, list/search/page/Compare/shortlist, 0 image requests (P108).
- **Account:** guest → PIN, forgot-PIN (same answer for any number), the PIN-changed banner on a signed-in device, delete blocked 7 days after a reset, delete account, public privacy/terms/delete pages, version + support in Me (P109/P117/P118).
- **States:** error/empty/offline states with Retry (P109).
- **Safety:** dev/lab routes, security headers, rate limits (P107/P117).

## Functional requirements
- REQ-11901 [always] The system shall pass every journey listed in phase119/journeys.md on the Deploy candidate with no code or data change during the run.
- REQ-11902 [always] The run shall not execute the builder's own pytest suites (in particular `tests/test_phase34a_stories.py`, which re-imports a sample ring into the live DB).
