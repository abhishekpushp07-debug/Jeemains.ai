# Phase 101 journeys · load rehearsal

- id: JRN-516
  steps: Run the load tool by its one command for 1,000 students, full flow.
  expected: The JSON + MD report has p50 / p95 / p99 per path and CPU / memory / DB ops per student. 0 lost answers, 0 score differences.
- id: JRN-517
  steps: Run 5,000 students (or the pod ceiling, recorded), full flow, then storm-only.
  expected: 0 lost, 0 score differences. The ceiling and its bottleneck are named.
- id: JRN-518
  steps: Run a rehearsal with a worker kill, cache down and slow DB injected.
  expected: 0 lost, 0 score differences. Calm states only.
- id: JRN-519
  steps: Board reads at 10k / min before vs after the fix; the board correctness suites.
  expected: p95 ≤ before (plan ≤ 200 ms), with the ops counted. board_live_iso96 and board_basis_iso54 green, and response bodies identical.
- id: JRN-520
  steps: Paper-open reads at 1,000 students before vs after.
  expected: ≤ before (plan ≤ 1.1).
- id: JRN-521
  steps: Session checks with the multi-process generator.
  expected: The measured rate per second on 4 workers is recorded.
- id: JRN-522
  steps: Investigate the capacity_busy 503 on the schedule read and the start drift.
  expected: A root cause found and fixed, or a written reason with evidence.
- id: JRN-523
  steps: Live day dashboard vs load-tool counts; Witcircle stand-in puller during the rehearsal; crawler traffic on public pages.
  expected: Counts within 5%. The puller copy has 0 mismatches. Students are unaffected.
- id: JRN-524
  steps: Read CAPACITY_10M final and the owner capacity statement.
  expected: Every number is labelled. The pod ceiling is stated. 10M is not claimed as demonstrated. The gap list names what must be bought.
- id: JRN-525
  steps: Full journey, guards, all Phase 93–100 suites, speed, build.
  expected: Green except the inherited suites. Speed ≤ +5%.
