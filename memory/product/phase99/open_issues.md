# Phase 99 open issues

## OI-1: the first Physics open in a fresh browser waits over 60 s for the syllabus, then shows the offline card (smoothness)
- Seen during the L1 screenshots, twice, in a fresh headless Chrome using the web export at 360 px.
  - `/subject/physics` stayed on Loading for more than 60 s.
  - It then showed "Internet nahi mil raha…" (`subject-offline`).
  - The retry straight after passed, and `/api/health` was 200 (0.14 s).
- Likely area: `loadSyllabus("JEE")` in `src/witcards/data` on a cold cache. It might be the request's size or timeout, or a race with the Home prefetches. Not investigated.
- Scheduled by root for S1, right after L2. Not to be fixed in L2.
