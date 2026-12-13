# Phase 96 · Leaderboard and rank at scale

Phase version: phase-96
Context: `../plan/FINAL_12_PHASES.md` › Phase 96 (pockets A–Y); `CAPACITY_10M.md` leaderboard row (measured 95.9 ms CPU, 16 reads + 7 writes per call; it occasionally gave 503 at 50 in flight; ≈3,200 cores at 10M). Phase 95 is closed (independent iterations 20–21): idempotent submit, the grading sweeper, summary-first result, regrade progress. Leaderboard rules from G5 (`board_basis_iso54.py`, 17/17): latest key version is the grading basis, ties, every student visible, Compare consistent, staff / test accounts excluded, series board after release only.

## Overall goal
Replace per-request board computation with a precomputed, incrementally updated board per paper + key version, served from a snapshot cache, with identical places, ties, Compare and class stats:
- the viewer's own place computed cheaply
- a background rebuild on key-version change
- paging for big papers
- public-safe fields only
- an owner consistency checker (snapshot vs truth)
- loads of 10,000 reads / min, plus boards read during a submit storm
- cache down → slower but correct
- the Witcircle `rank` feed unchanged

Contract rule: board / Compare / class-stats responses keep the same fields and values. Opt-in only where a response shape must change (none expected).

Standard rules (FINAL_12_PHASES.md header). Small extra pocket: the 422 on `/question-tags/...?soft=1` seen in the p95_calm logs. Find out why and make it quiet or correct without changing any contract.

## Functional requirements
- REQ-524 [always] Board, Compare and class-stats responses shall return the same fields and the same values as the current per-request computation for the same data.
- REQ-525 [event] When an attempt is graded (or regraded), the system shall update that paper's board for the attempt's key version without recomputing the whole board.
- REQ-526 [event] When the owner corrects a key, the system shall build the new version's board in the background and switch to it when complete; until then, the existing board shows.
- REQ-527 [always] Ties, place numbering, distinct-student rules and staff / test exclusion shall follow the G5 rules exactly.
- REQ-528 [always] A viewer's own place shall be computed without loading the whole board (count of better scores + tie rule).
- REQ-529 [always] Series-day boards shall stay sealed until the day's release (unchanged).
- REQ-530 [always] Board responses shall contain no phone, PIN or session; names follow the existing display rule.
- REQ-531 [always] Large boards shall be paged with the existing UI words.
- REQ-532 [unwanted] If the snapshot cache is unavailable, then boards shall be served correctly from MongoDB.
- REQ-533 [always] An owner-only checker shall compare a paper's snapshot with a fresh full computation and list any difference.
- REQ-534 [always] The Witcircle `rank` feed shall remain byte-compatible.

## Quality requirements
```
Q-43 Tag: Correctness.Board
     Scale: differences (place, tie, score, membership, Compare, class stats) snapshot vs full computation
     Meter: board_basis_iso54 + new snapshot suite over 1,000-attempt TEST papers incl. regrade + ties + staff
     Must: 0
     Plan: 0
Q-44 Tag: Performance.BoardCPU
     Scale: ms CPU per board read (warm)
     Meter: capacity tool, 4 workers
     Must: ≤ 95.9 ms
     Plan: ≤ 5 ms
Q-45 Tag: Performance.BoardDB
     Scale: DB ops per board read (warm)
     Meter: profiler
     Must: ≤ 23
     Plan: ≤ 2
Q-46 Tag: Reliability.Board503
     Scale: 503s during 10,000 board reads / min + submit storm
     Meter: load tool
     Must: 0
     Plan: 0
```
