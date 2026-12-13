# Phase 94 · Answer saves at scale

Phase version: phase-94
Context: `../plan/FINAL_12_PHASES.md` › Phase 94 (pockets A–Y); `/app/memory/neetlive/CAPACITY_10M.md` (save row: measured writes per save, ≈337k writes/s needed at 10M peak). Phase 93 is closed (independent iteration_18, 12/12): split pack via `X-NL-Pack: 1` with NeetLive `split_pack`, start limit 10 / min, warm start 2 reads. The player and answer correctness are the most sensitive area of the platform.

## Overall goal
Make answer saving cheap at scale and loss-proof under every failure, with no change to what a student sees or to grading:
- coalesce saves on the device
- idempotent, ordered server writes with no read-before-write
- a durable local queue that survives refresh, tab close and offline
- back-pressure with retry
- the last-minute save + submit race always keeps the final answers
- auto-submit sends queued answers first
- chaos proofs (worker kill, 30% packet drop, primary step-down where possible) showing 0 lost answers
- an owner answer-loss audit tool for a TEST attempt
- the before / after numbers and the ADR

Contract rule: the existing save request / response stays accepted unchanged (JeeLive, the Witcircle app, old clients). New behaviour is additive, behind NeetLive's profile, and switched by a client header, the same pattern as Phase 93.

Standard rules (FINAL_12_PHASES.md header).

## Functional requirements
- REQ-496 [always] The system shall accept the existing save request and return the existing response shape for clients that do not opt in.
- REQ-497 [event] When a student changes answers within a short window, the device shall send them as one batch (interpreted window: ≤ 2 s or on question change / submit / page hide).
- REQ-498 [unwanted] If the same batch is received twice, then the server shall apply it once (idempotency key per batch).
- REQ-499 [unwanted] If an older batch arrives after a newer one for the same question, then the server shall keep the newer answer (per-question sequence).
- REQ-500 [always] A save shall be written with a single update, without reading the attempt first (beyond the session / attempt-owner check already cached).
- REQ-501 [always] Unsent answers shall be kept in durable device storage until the server acknowledges them, surviving refresh and tab close.
- REQ-502 [state] While the device is offline, the player shall keep accepting answers and send them when the network returns.
- REQ-503 [unwanted] If the server answers 429 / 503 with Retry-After, then the device shall retry after that time with jitter and never drop an answer.
- REQ-504 [event] When a student submits, the device shall send every queued answer before (or with) the submit, and the server shall grade on the final answers.
- REQ-505 [event] When the timer ends, auto-submit shall flush the queued answers first.
- REQ-506 [unwanted] If the device is gone when the window closes, then the server shall grade the answers it has (unchanged rule).
- REQ-507 [always] The save-state indicator shall keep its existing words and testids.
- REQ-508 [always] An owner-only audit tool shall compare a TEST attempt's device log with the server copy and list any difference.
- REQ-509 [unwanted] If a save is for an attempt that is submitted or closed, then the server shall refuse it with the existing behaviour.

## Quality requirements
```
Q-33 Tag: Reliability.AnswerLoss
     Scale: answers lost (device final state vs graded server state)
     Meter: chaos suite — worker kill, 30% drop, offline 60 s, refresh mid-save, step-down where available; 200 students × 180 answers
     Must: 0
     Plan: 0
Q-34 Tag: Performance.SaveWrites
     Scale: DB writes per student per paper (180 answers, realistic changes)
     Meter: profiler on disposable DB
     Must: ≤ before
     Plan: −60% (estimate)
Q-35 Tag: Performance.SaveLatency
     Scale: p95 ms per save request, 200 students, 4 workers
     Meter: rush tool
     Must: ≤ before
     Plan: −30%
Q-36 Tag: Correctness.Grading
     Scale: score differences vs before for identical answer streams
     Meter: 1,000 TEST attempts replayed old vs new
     Must: 0
     Plan: 0
Q-37 Tag: Device.LowEnd
     Scale: player input-to-visual-ack ms at 390 px, CPU 4×, slow 4G
     Meter: trace, 5 runs
     Must: ≤ before
     Plan: ≤ before
```
