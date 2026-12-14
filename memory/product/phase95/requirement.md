# Phase 95 · Submit, grading and results storm

Phase version: phase-95
Context: `../plan/FINAL_12_PHASES.md` › Phase 95 (pockets A–Y); `CAPACITY_10M.md` (≈733k writes/s at the submit peak; result 515 kB per student). Phase 94 is closed (independent iteration_19, 10/10): opt-in batch save, 0 lost answers under chaos, grading identity proven. Leaderboard stays out of scope (Phase 96).

## Overall goal
Make the last-minute submit storm cheap and safe, and the result screen light, with identical scores:
- fast acknowledged submit, with idempotent grading done by a queue and workers
- batch grading for series-day storms
- result summary first (target ≤ 60 kB), detail on demand
- Analysis, PDF and share picture built on demand and cached per attempt + key version
- key-correction regrade as background batches with owner progress
- a calm "result taiyar ho raha hai" state for the seconds grading takes
- server-side auto-submit at window end
- the series release time honoured
- chaos (worker dies mid-grading → resume → identical score)
- a storm of 1,000 submits in 60 s
- My Tests paging

Contract rule: same as Phases 93–94. Additive and opt-in via the NeetLive profile + a client header. Without them, every submit / result response is byte-identical (JeeLive, Witcircle app, old clients, Witcircle `results` feed).

Standard rules (FINAL_12_PHASES.md header).

## Functional requirements
- REQ-510 [always] Without opt-in, submit and result requests and responses shall be byte-identical to before.
- REQ-511 [event] When an opted-in student submits, the server shall accept within one request and return a submit receipt before grading finishes.
- REQ-512 [unwanted] If the same submit is received again, then the server shall return the same receipt and create no second attempt or grade.
- REQ-513 [always] Grading shall be idempotent: grading an attempt twice gives the same stored result.
- REQ-514 [unwanted] If a grading worker stops mid-job, then the job shall resume and produce the identical score.
- REQ-515 [state] While an opted-in attempt is submitted but not yet graded, the result screen shall show a calm "Result taiyar ho raha hai…" state and update when ready (interpreted copy).
- REQ-516 [always] The result summary response shall contain the score, the subject scores and the fields the result screen needs first, in ≤ 60 kB for a 180-question paper.
- REQ-517 [event] When a student opens analysis, PDF or share picture, the system shall build it on demand and cache it per attempt + key version.
- REQ-518 [event] When the owner corrects a key, the system shall regrade affected attempts in background batches and show the owner progress; students see the old result until the new one is ready.
- REQ-519 [event] When an attempt's window closes with the device gone, the server shall auto-submit and grade what it has (unchanged rule).
- REQ-520 [always] A series day's results shall not show before its release time (unchanged).
- REQ-521 [always] PDF builds shall be rate-limited per student (interpreted: 5 / min) with calm copy.
- REQ-522 [always] My Tests shall page its list so it stays fast with many attempts.
- REQ-523 [always] The corrected-key default and the original score one tap away shall be unchanged.

## Quality requirements
```
Q-38 Tag: Correctness.Score
     Scale: score differences old vs new grading
     Meter: 1,000 TEST attempts graded both ways + chaos resume cases
     Must: 0
     Plan: 0
Q-39 Tag: Performance.SubmitAck
     Scale: p95 ms from submit request to receipt during 1,000 submits in 60 s, 4 workers
     Meter: storm tool on disposable DB
     Must: ≤ before
     Plan: ≤ 150 ms (estimate)
Q-40 Tag: Performance.Drain
     Scale: s from last submit to all graded in the storm
     Meter: storm tool
     Must: ≤ 120 s
     Plan: ≤ 30 s
Q-41 Tag: Performance.ResultBytes
     Scale: kB of the first result response (180 q)
     Meter: capacity tool
     Must: ≤ 515
     Plan: ≤ 60
Q-42 Tag: Stability.NoRegression
     Scale: changed result screens (words, testids, numbers) in the journey
     Meter: Phase 92/93/94 journey, 3 modes
     Must: 0
     Plan: 0
```
