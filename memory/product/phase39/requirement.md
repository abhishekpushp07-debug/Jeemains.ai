# Phase 39 · Big books, robust uploads, sealed PDF paths (G4 "Content in", full depth)

Phase version: phase-39
Context: `../overview.md` (see "Lean re-plan"); pockets: `../plan/G04.md` › Phase 39 (B–X) plus side pockets S1–S2; fixed A / Y / Z: `../plan/README.md`.

What Phase 38 delivered:
- Picture badlo, including the Live switch under a new hash-named URL (0 old links, old link 404).
- The Library: filters, restore, ZIPs, and delete only for never-Live papers, with scores kept.
- The 2027 lock, also on restore.
- The storage delete path, scoped to `neetlive/`. Emergent has no delete API, so leftovers are recorded.
- Independent tests: iterations 397 and 398, 0 issues. Routes are 495 / 538.

This phase is full depth because owner data and student responsiveness are at risk.

## Overall goal
Big NEET books (up to 100 MB and 3,800 pages, TEST) upload and read robustly:
- 6 MB sha-checked parts, with resume after a dropped part and a mismatched part re-sent
- two owner tabs at once
- stuck steps let go and retried
- durable jobs that survive a backend restart
- a 15-minute cron that repairs gaps
- worker memory and time ceilings
- storage waits that carry on
- one paper's files never split across stores

The owner sees progress, plain-word failure reasons, stuck uploads on the Machine screen and a failed-work list. Students stay responsive during a big read (p95 measured), and the job queue puts students first.

Side pockets:
- **S1 · The five PDF-opening paths:** every PDF-opening path outside the reader runs in the same sealed worker (no network, files, secrets or new processes, asserted), or is proven to only touch owner-uploaded files in a sealed way. List each path, its fix and its test in `LEDGER_P39.csv`.
- **S2 · Inner "jeelive" storage folder:** NEW writes go to a NeetLive-named inner folder (e.g. `neetlive/books/…`). Existing objects stay readable at their old keys, because stored references are read back exactly as written. No copy or move of old objects, since there's no delete API and real content doesn't exist yet. The five readers that look things up by prefix accept both prefixes. Prove it with a test: a new book writes the new prefix, and an old-prefix TEST object is still readable.

Decisions:
- **Measure honestly:** the 3,800-page TEST read time, pictures per hour, the student p95 during a big read, and the worker memory peak. Record them as capacity notes for Phase 91.
- **Upload limits:** document them in `memory/neetlive/UPLOAD_LIMITS.md`.
- **Memory:** split into **39a** (B–K, S1) and **39b** (L–X, S2, guards, independent test), each with a clean save point.
- Same rules as before: re-run every guard, routes ≥ 495 / 538 with none removed, speed ≤ +5% (interleaved), TEST data only, isolated databases, Hinglish labels unchanged. Fix date-bound tests with fixed clocks whenever met.

## Functional requirements
- REQ-341 [event] When the owner uploads a 100 MB TEST book, it shall go up in 6 MB sha-checked parts. A dropped part shall resume, a mismatched part shall be re-sent, and two tabs at once shall both complete correctly.
- REQ-342 [always] A stuck step shall be let go and retried. A durable job shall survive a backend restart. The 15-minute cron shall repair gaps.
- REQ-343 [always] Sealed workers shall respect their memory and per-page time ceilings, and storage waits shall carry on. One paper's files shall never be split across stores.
- REQ-344 [always] Super Admin shall show progress, plain-word failure reasons, stuck uploads on the Machine screen and a failed-work list.
- REQ-345 [always] During a big read, student requests shall stay responsive (p95 measured), with the queue putting students first.
- REQ-346 [always] Every PDF-opening path shall be sealed (asserted), with the ledger closed.
- REQ-347 [always] New book writes shall use the NeetLive-named inner folder, and old-prefix objects shall stay readable.
- REQ-348 [always] Measurements, upload limits and capacity notes shall be recorded. Guards green. Routes ≥ 495 / 538. Speed ≤ +5%.

## Journeys
- id: JRN-315
  steps: As owner, upload a 100 MB TEST book; drop one part mid-way; corrupt one part's sha.
  expected: The upload resumes from the dropped part, and the corrupted part is re-sent. The book completes intact (its sha matches).
- id: JRN-316
  steps: Upload two TEST books from two owner tabs at once.
  expected: Both complete with no mixing.
- id: JRN-317
  steps: Force a stuck step; restart the backend mid-job; wait for (or trigger) the 15-minute repair cron.
  expected: The step is let go and retried, the job resumes after the restart, and the cron repairs the gap.
- id: JRN-318
  steps: Read a 3,800-page TEST book while a TEST student takes the fixture paper.
  expected: The read completes within the ceilings, with time, pictures per hour and memory peak recorded. The student's p95 is recorded and responsive (the threshold is stated in the gate note).
- id: JRN-319
  steps: Open the Super Admin progress view, the Machine screen and the failed-work list at laptop and 390 px; force one failure.
  expected: Progress shows. The failure appears with a plain-word reason. A stuck upload shows. No sideways scroll, no page errors.
- id: JRN-320
  steps: From each of the five PDF-opening paths, try network, file and secret access.
  expected: All refused, asserted.
- id: JRN-321
  steps: Upload a new TEST book and check its storage keys; read an old-prefix TEST object.
  expected: The new keys use the NeetLive inner folder, and the old object is still readable.
- id: JRN-322
  steps: Check the ledger, upload limits and capacity notes; run every guard; count routes; run the interleaved speed comparison.
  expected: Present. Green. Routes ≥ 495 / 538. Speed ≤ +5%.
