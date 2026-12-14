# Phase 2 journeys · Isolated suite baseline I

Cumulative with `../phase1/journeys.md` (all JRN-1..17 stay valid). Seed: none; suites build their own isolated data.

- id: JRN-18
  steps: Compare the in-scope rows of appendix A6 with /app/memory/neetlive/suite_ledger.csv.
  expected: Every in-scope suite has exactly one ledger row with all columns filled (path, module, pass, fail, status, class, reason, log path).

- id: JRN-19
  steps: Read the ledger's FAIL rows.
  expected: Each has a class (defect / needs content / harness / environment), one plain reason line and an existing log file.

- id: JRN-20
  steps: Read /app/memory/neetlive/FIX_LIST.md.
  expected: Each ledger row of class "defect" appears with file:line and its root cause; no fix applied (code unchanged).

- id: JRN-21
  steps: Count students, attempts and sessions on DB_NAME; compare with the counts recorded at Phase 2 start.
  expected: Equal (2 TEST students from Phase 1, both marked Test account; no new rows).

- id: JRN-22
  steps: Run git diff --name-only for backend/tejas, backend/server.py, frontend/src.
  expected: Empty output.

- id: JRN-23
  steps: List MongoDB databases after the phase.
  expected: No tejas_isolated_* database is left behind except the ones listed with a reason in /root/p2/kept_test_dbs.txt.

- id: JRN-24
  steps: Read the lock log for the phase.
  expected: Suites ran one at a time (no two suite windows overlap in the log's start/end times).

- id: JRN-25
  steps: Re-run three ledger PASS suites picked at random (scoring, answers, a misfire suite) through the lock.
  expected: Each passes again with the same counts as the ledger.

- id: JRN-26
  steps: Grep the suite logs and the backend outbound log of the phase window for jeelive hosts and for paid AI calls.
  expected: 0 JeeLive host hits; 0 real AI calls (stubs only).

- id: JRN-27
  steps: Open the G0 entry of /app/memory/NEETLIVE_GATES.md.
  expected: A Phase 2 block with totals (suites run, PASS, FAIL by class) and a proof line for each pocket A–Z.

- id: JRN-28
  steps: Open the preview site root and /super-admin (owner) after the phase.
  expected: Both still render as in Phase 1 (JRN-6, JRN-7); /api/health 200.
