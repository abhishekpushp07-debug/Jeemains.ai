# Phase 3 journeys · Isolated suite baseline II

Cumulative with phases 1–2 (JRN-1..28 stay valid).

- id: JRN-29
  steps: Compare appendix A6 with the ledger.
  expected: 596 ledger rows, one per A6 suite, no duplicates, every column filled.

- id: JRN-30
  steps: Read the ledger's FAIL rows added in Phase 3.
  expected: Each has a class, one plain reason line and an existing log file.

- id: JRN-31
  steps: Read /app/memory/neetlive/NEEDS_CONTENT.md.
  expected: Every "needs content" ledger row is listed with the content kind it needs and the NeetLive phase that brings NEET content of that kind.

- id: JRN-32
  steps: Read FIX_LIST.md.
  expected: Each Phase 3 "defect" row appears with file:line and root cause; sandbox-bypass leads (if any) are listed; no code changed.

- id: JRN-33
  steps: Grep the Phase 3 suite logs and backend outbound log for jeelive hosts and for real AI calls.
  expected: 0 JeeLive host hits; 0 real AI calls.

- id: JRN-34
  steps: Run git diff --name-only for backend/tejas, backend/server.py, frontend/src; run git status for test_reports/.
  expected: Empty code diff; no tracked evidence file left modified.

- id: JRN-35
  steps: Count students, attempts on DB_NAME; list tejas_isolated_* databases.
  expected: Students 2, attempts 0 (as at phase start); leftover isolated DBs only those in /root/p2/kept_test_dbs.txt.

- id: JRN-36
  steps: Re-run three random Phase 3 PASS suites (one book_*, one series_*, one matched_*) through the lock.
  expected: Same counts as the ledger.

- id: JRN-37
  steps: Open the G0 entry.
  expected: A Phase 3 block with totals over 596 rows and proof lines for pockets A–Z.

- id: JRN-38
  steps: Open the site root and /super-admin after the phase.
  expected: Render as in Phase 1; /api/health 200; 0 JeeLive requests.
