# Phase 4 journeys · Walk harness, before-pictures, speed baseline · G0 closed

Cumulative with phases 1–3 (JRN-1..38 stay valid).

- id: JRN-39
  steps: Run the sign-in bridge and the UI runner once at 390 px.
  expected: The bridge creates an isolated database with a TEST owner and TEST student; the runner signs in and reaches Home; the bridge database is dropped or listed in kept_test_dbs.txt.

- id: JRN-40
  steps: Read before_pictures/index.csv; open five rows at random.
  expected: Rows cover every guide 03/04 screen at 390 px and 1440 px (340 px and dark for the student shell); each file exists and shows that screen.

- id: JRN-41
  steps: Read SPEED_BASELINE.md.
  expected: p50 and p95 for health, catalogue, start, save, submit, result (50 trials each), first load at 390 px (3 trials), bundle sizes per chunk; each with method; all labelled "preview baseline".

- id: JRN-42
  steps: Read FIX_LIST.md.
  expected: C1–C3 and L1–L5 each have root cause (file:line), decision (fixed / scheduled to phase N), and for scheduled ones the fix plan; L1–L5 scheduled to Phase 39.

- id: JRN-43
  steps: Run git diff --name-only for backend/tejas, backend/server.py, frontend/src.
  expected: Empty, or only files of REQ-51 fixes, each listed in CHANGELOG as MACHINE with its test.

- id: JRN-44
  steps: Compare the ledger walk/bridge rows with Phase 3.
  expected: Every former "waits for harness" row is now run (PASS / FAIL with class) or re-classed with a reason; totals recomputed.

- id: JRN-45
  steps: Read the console / accessibility / sideways-scroll baseline file.
  expected: One row per walked screen with console errors, tap targets < 44 px, unlabeled controls, sideways scroll at 340 px.

- id: JRN-46
  steps: Open the G0 gate record.
  expected: Closed with the 07_GATES.md template; proof list covers Phases 1–4.

- id: JRN-47
  steps: Open the site root, sign in as a TEST student to Home, and open /super-admin as owner.
  expected: All render as in Phase 1; /api/health 200; 0 JeeLive requests; students on DB_NAME unchanged except TEST accounts.
