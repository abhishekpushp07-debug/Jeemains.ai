# Phase 39 capacity notes (for Phase 91) — TEST data, NEET bridge on the preview pod, disposable DB

Measured 2026-12-10 21:55 UTC by `scripts/neetlive/p39_big_read.py` (raw numbers: `BIG_READ_P39.json`).
All numbers are for this one preview pod (shared CPU, in-process mock picture store). Production must be re-measured in Phase 91.

## The 3,800-page read (JRN-318, pockets O/Q)
- TEST book: 3,800 pages, 79.5 MB (the 40-page TEST NEET mock book repeated; fonts subset). Upload: 13 × 6 MB parts, all 200, 0.6 s.
- Read: all 3,800 pages read in **63 s** (≈ 215,000 pages an hour). State after: Attention Needed (the repeated mock is held as a duplicate — expected for this TEST book).
- Ceilings held: no worker hit its CPU (35 s / batch) or memory (1 GB) limit; no step hang recorded.

## Pictures an hour (pocket P)
- A clean 180-question TEST mock published Live: **1,260 pictures in 11.9 s** (≈ 380,000 pictures an hour on this pod).
- Note: the preview bridge writes pictures to the in-process store; with real Supabase/Emergent the network upload is the limit (not measured here) — plan Phase 91 on a real-storage figure, not this one.

## Memory peak
- App process (bridge, all routes + inline jobs): **440 MB** RSS peak (the first, read-only run peaked at 457 MB).
- One sealed PDF worker: **163 MB** RSS peak; at most 4 sealed workers alive at once (≈ 650 MB).
- Plan: ≥ 1.5 GB per backend instance for one big read plus normal traffic.

## Student p95 during the big read (pocket Q; threshold stated: p95 ≤ 250 ms per request, result ≤ 1 s)
| request | idle p95 | during 3,800-page read p95 | during picture cutting p95 |
|---|---|---|---|
| catalogue | 11.1 ms | 18.6 ms | 21.9 ms |
| start | 17.4 ms | 28.1 ms | 42.6 ms |
| save | 7.8 ms | 12.8 ms | 11.4 ms |
| submit | 9.7 ms | 10.7 ms | 16.7 ms |
| result ready | 300 ms | 318 ms | 313 ms |
All well inside the threshold: students stay responsive.

## Queue fairness (pocket R)
- Book reading has exactly one lane (`runtime.LANE_LIMITS['book_step']`, max 1); grading has 2–8 lanes of its own; student requests are never queued behind book work.
- The 15-minute maintenance drains queued grades (`jobs.drain_grades`) before any book step; measured result-ready p95 moved only 300 → 318 ms during the big read.

## For Phase 91
- Re-measure on the production pod with real storage: pictures an hour (network bound), memory with 2 owners uploading at once.
- 100 MB per book stays the limit (`UPLOAD_LIMITS.md`); a 3,800-page book fits at ~80 MB when fonts are subset.
