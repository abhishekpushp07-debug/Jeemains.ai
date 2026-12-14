# Phase 101 · Measured load rehearsal + bottleneck fixes (G11 closed)

Phase version: phase-101
Context: `../plan/FINAL_12_PHASES.md` › Phase 101 (pockets A–Y); `CAPACITY_10M.md` with its named Phase 101 items. Phases 93–100 are closed (independent iterations 18–26). The pod limits load generation (a single generator reached ≈528 session checks / s in Phase 97).

Named carry-over bottlenecks to measure, then fix in small pockets if they hold:
1. Board-read latency under 10k / min (p50 ≈ 245 ms, p95 ≈ 600–700 ms, mostly queueing), and the 10-op board read (goal ≤ 2).
2. Paper-open reads 3.01 at 1,000 students (1.0 at 200).
3. Status-poll cost at scale (`/api/live/status` every 15 s; edge caching is platform-side).
4. The unexplained calm 503 `capacity_busy` on the schedule read in the Phase 100 rehearsal run 1.
5. 5,000 session checks / s not yet proven (needs a multi-process load generator).
6. Start path drift (+3.4% to +4.5% across Phases 96–99 without start changes). Find whether it's real.

## Overall goal
1. **A re-runnable load tool** with a realistic NEET live-day shape: starts, batch saves at the real answer spacing, submits with a last-minute storm, boards, status polls and public pages. It has a device mix (slow 4G share, reloads, offline blips) and a multi-process generator.
2. **Rehearsals on the largest disposable environment this pod allows** (recorded), each also run under chaos (worker kill, cache down, slow DB):
   - 1,000 students, full flow
   - 5,000 students, or the pod ceiling, full flow
   - storm-only
3. **Zero lost answers and score identity** over every rehearsal.
4. **Measurements:** p50 / p95 / p99 for every path, and CPU / memory / DB ops per student at load.
5. **Bottlenecks:** name the one at the ceiling, and fix items 1–6 in small pockets where safe, then re-run.
6. **Extrapolation to 10M** with stated assumptions, labelled estimate.
7. **Gap list:** what needs the owner's infrastructure.
8. **Under load:** check the Live day numbers against the tool, with the Witcircle puller running and public pages under crawler-style traffic.
9. **Close out:** an honest owner capacity statement, CAPACITY_10M final, and G11 closed.
10. **Small doc carry-overs:** a handover note on the JS / Python signer edge cases (`~`, `*`, non-BMP names), and INFRA_PLAN 1.2 → 9 / 9.

Standard rules (FINAL_12_PHASES.md header). Every fix keeps responses byte-identical and correctness proven (board_live_iso96, board_basis_iso54, answer_batch_iso94, grade_sweep_iso95, chaos_iso94).

## Functional requirements
- REQ-585 [always] The load tool shall be re-runnable by one command and write a JSON + Markdown report.
- REQ-586 [always] Every rehearsal shall report answers lost and score differences, which must both be 0.
- REQ-587 [always] CAPACITY_10M.md final shall label every number measured or estimate and state plainly the measured ceiling of this pod and that 10M is not yet demonstrated.
- REQ-588 [always] Fixes for the named bottlenecks shall not change any response body or score.
- REQ-589 [always] The owner capacity statement shall be in plain words: what was measured, what is estimated, and what must be bought to go further.

## Quality requirements
```
Q-62 Tag: Reliability.AnswerLoss
     Scale: answers lost across all rehearsals incl. chaos
     Meter: load tool device-vs-server compare
     Must: 0
     Plan: 0
Q-63 Tag: Correctness.Score
     Scale: score differences vs offline grading of the same answer streams
     Meter: load tool
     Must: 0
     Plan: 0
Q-64 Tag: Performance.Board
     Scale: board read p95 at 10k reads/min, 4 workers
     Meter: load tool
     Must: ≤ before (≈600–700 ms)
     Plan: ≤ 200 ms
Q-65 Tag: Performance.PaperOpen
     Scale: DB reads per paper open at 1,000 students
     Meter: profiler
     Must: ≤ 3.01
     Plan: ≤ 1.1
Q-66 Tag: Performance.SessionChecks
     Scale: session checks / s on 4 workers with multi-process generator
     Meter: load tool
     Must: recorded
     Plan: ≥ 4,000 (estimate)
Q-67 Tag: Honesty.Capacity
     Scale: unlabelled numbers in CAPACITY_10M final
     Meter: grep + review
     Must: 0
     Plan: 0
```
