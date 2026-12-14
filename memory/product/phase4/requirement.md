# Phase 4 · Walk harness, before-pictures, speed baseline · G0 closed (G0, part 4 of 4)

Phase version: phase-4
Context: `../overview.md`; pockets: `../plan/G00_G01.md` › Phase 4; fixed A / Y / Z: `../plan/README.md`. Phase 3 delivered: ledger 596/596 A6 rows (167 PASS, 63 FAIL = 32 stale / 29 needs content / 2 environment, 353 SKIP of which 173 browser walks + 80 bridges wait for this phase, 13 OBSOLETE), `NEEDS_CONTENT.md` (37 suites), `FIX_LIST.md` leads C1–C3 and L1–L5 (Score 200 / Matched opening owner PDFs in the API process, outside the sealed worker), runner scripts with a 180 s no-output cap.

## Overall goal
Make the browser-walk harness work in this pod, take the "before" pictures of every screen the guide shows (this copy, before any NeetLive change), measure the speed baseline that every later phase's pocket Y guards, root-cause every lead, and close G0. Application code may change **only** for a lead proven to be a defect that blocks G0, as a MACHINE change with a red-then-green test. Everything else is recorded and scheduled.

Decisions already taken (orchestrator):
- L1–L5 (PDFs opened outside the sealed worker) are a safety and capacity issue but do not block G0. Root-cause them now, write the exact fix plan, and schedule the fix in Phase 39 (sealed big-book work) as MACHINE changes. Don't fix them in this phase.
- C1 (login limiter 503 under a race) and C2–C3: root-cause now; fix only if they block G0, otherwise schedule (C1 → Phase 43 sign-in).
- Walk / bridge suites (253 SKIP rows): run each one the harness can run once; update their ledger rows. JeeLive-content walks → "needs content".
- Speed numbers are measured on the preview (dev server). Label them "preview baseline", never production capacity.

## Functional requirements
- REQ-45 [always] `tests/signin_bridge.py` and `tests/runners/signin_ui.sh` shall run in this pod against an isolated bridge database with TEST owner and TEST students, with AI blocked.
- REQ-46 [always] The harness shall walk at 340 px, 390 px and 1440 px, in light and dark mode.
- REQ-47 [always] Before-pictures shall exist for every screen in guide chapters 03 (Super Admin §1–15, Matched 12 tabs) and 04 (way in, Home, hub, sections, instructions, get-ready, player, result, analysis, series, practice products, Rank, Mission, My Tests, Profile), taken from this copy before any brand or exam change.
- REQ-48 [always] `/app/memory/neetlive/before_pictures/index.csv` shall map screen → width → mode → file path → bytes.
- REQ-49 [always] `/app/memory/neetlive/SPEED_BASELINE.md` shall hold measured p50 / p95 for health, catalogue, attempt start, answer save, submit, result (50 trials each on the bridge), first load at 390 px (3 trials), and JS bundle size per chunk, each with its method.
- REQ-50 [always] Every FIX_LIST lead (C1–C3, L1–L5) shall have a root cause with file:line, a decision (fixed now / scheduled to phase N), and for scheduled ones the exact fix plan.
- REQ-51 [unwanted] If a lead is a defect that blocks G0, then the builder shall fix it as a MACHINE change with a test that fails before and passes after.
- REQ-52 [always] Every walk / bridge ledger row shall be run once or re-classed with a reason; the ledger totals shall be re-computed.
- REQ-53 [always] Console-error count, accessibility baseline (tap targets < 44 px, controls without labels) and sideways-scroll at 340 px shall be recorded per walked screen.
- REQ-54 [always] Any change under `backend/tejas/`, `backend/server.py` or `frontend/src/` shall be limited to REQ-51 fixes and listed in the CHANGELOG as MACHINE.
- REQ-55 [always] The G0 gate record shall be closed in `NEETLIVE_GATES.md` with the 07_GATES.md template, its proof list complete.

## Quality requirements
Q-7, Q-9, Q-11, Q-13 apply unchanged.
```
Q-14 Tag: Speed.BaselineMeasured
     Scale: REQ-49 measurements present with method and trials
     Meter: read SPEED_BASELINE.md
     Must: 100 % of listed measurements
     Plan: 100 %
```
```
Q-15 Tag: Parity.BeforePictures
     Scale: guide screens (03 + 04) without a before-picture at 390 px and 1440 px
     Meter: script: guide screen list vs index.csv
     Must: 0 (screens that need content: shown in their empty state and marked)
     Plan: 0
```
```
Q-16 Tag: Speed.StartP95
     Scale: ms p95 attempt start on the preview bridge (75-question JeeLive paper; NEET's 180 comes later)
     Meter: 50 trials, recorded in SPEED_BASELINE.md
     Must: record only (baseline)
     Plan: record only
```
