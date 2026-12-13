**CLOSED 14 Dec 2026: every pocket A–Y is done; see G11_GATE.md Phase 95. Kept for history only.**

# Phase 95 resume note (13 Dec 2026)
Phase 95 is part-done. This note covers what is built, what is proven, and what is left.

## Built (all NeetLive-only via backend site.json / frontend exam-site.json; JeeLive byte-identical)
- `tejas/grade_sweeper.py` + lifespan hook (`grade_sweep: true`): each process sweeps the grade queue.
  - It takes queued jobs older than 5 s, and running jobs whose lease ran out.
  - It runs them in lane-width batches through the existing `run_job` (atomic claim).
- `jobs.lease_for(kind)`: grade lease `grade_lease: 60` (otherwise 900).
- `GET /api/attempts/{id}/results?view=summary` + `X-NL-Result: 1` (`result_split: true`): score, subjects, receipt, versions; 2.6 kB vs 561 kB full.
- Report PDF limit `pdf_limit: 5` / min / student → 429 "PDF ban raha hai. Ek minute baad phir se try karo." (ledger)
- Regrade progress `regrade_progress: true` → job.progress {done, total, created, skipped} every 25 (corrections.run_regrade)
- Results.js grading line "Result taiyar ho raha hai…" when exam-site.json `result_calm: true` (ledger)
- Tests:
  - `tests/grade_sweep_iso95.py [N]`: flag off; lease; dead-worker resume; ledger frozen once; summary view; PDF limit; submit twice; N-stream identity; no job run twice
  - capacity_iso91 prints `GRADING91` (drain time)

## Proven
- Save +19 % settled: same build, flag OFF vs ON, 10 × 5 → no regression (G11_GATE Phase 95 pocket A)
- iso95 with 40 streams: all pass. The 1,000-stream run (R): 0 score differences (first run). It is re-running in /tmp/p95_final.sh with the final code.

## Left
1. **Q storm:** the first sweeper version raised submit receipt p95 by +10–15 % during a 1,000-submit storm (before 515 / 473 / 608 ms).
   - I added a 5 s settle so fresh jobs are left to their own dispatch.
   - Compare /tmp/storm95_{before,after}_{3,4}.log (grep GRADING91 / submit_and_grade p95). If it is still over, slow the sweeper to every 2 s, or only resume running-expired jobs.
2. **E / F client:** the result screen still loads the full result. Options:
   - (a) poll `view=summary` while grading and fetch the full result once ready;
   - (b) paint the score header from the summary and load the detail after.
   - Needs a field-by-field screen check + walk. Ask the CTO which one.
3. **J:** a test for regrade progress (run_regrade on a TEST set with N attempts → job.progress done == total).
4. **U / V / W:** after /tmp/p95_final.sh:
   - guards (Witcircle 42 / 42, 31 / 31)
   - journey p94g → p95 (JOURNEY_P95.json)
   - device screenshots of the grading line at 340 / 390 / 1440 light + dark (needs a run that holds grading: INLINE_JOBS off in own_backend)
   - e1, ab93 × 2, m75j
5. **X:** CAPACITY_10M submit / result rows (summary 2.6 kB vs 561 kB; drain; receipt p95). **Y:** DECISIONS Phase 95 entry.
