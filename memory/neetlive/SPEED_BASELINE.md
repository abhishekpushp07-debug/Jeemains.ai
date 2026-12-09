# SPEED_BASELINE — preview baseline (Phase 4, 9 Dec 2026)

**Label: PREVIEW BASELINE of the unchanged JeeLive copy. This is not a production number and not a capacity claim.** It is the "before" for every later speed check (REQ-49). Same method later = comparable.

## Method
- API: one fresh `tests/signin_bridge.py` bridge (disposable `tejas_isolated_book170_*` DB, TEST owner + TEST students, the 30-question iteration-195 fixture paper; AI dead-stubbed), called straight on `127.0.0.1:<bridge port>` with httpx, one TEST student session (cookie sent by hand), Origin = preview URL. 50 trials per API, serial, one after another, run alone through `/root/p2/solo.sh`. Script: `/app/scripts/neetlive/speed_api.py` via `/app/scripts/neetlive/bridge_run.sh`. Raw: `/root/p2/speed_api.json`.
- Each trial of start/save/submit/result is one whole attempt: start (new start_key) → save 1 answer (revision 1) → submit → read result until graded.
- Page: preview URL, signed-out landing `/`, 390×844, fresh browser context per trial (empty cache), Chromium headless, `networkidle`; 3 trials. Script: `/app/scripts/neetlive/speed_page.py`.
- Bundle: `yarn build` (GENERATE_SOURCEMAP=false, BUILD_PATH=/root/p2/fe_build, outside the repo; the postbuild prerender step failed because it looks for frontend/build — nothing in the repo changed); raw size + gzip -9 size per file.

## API (ms, bridge in this pod, 50 trials each)
| API | route | p50 | p95 | max | codes |
|---|---|---|---|---|---|
| health | GET /api/health | 1.1 | 1.3 | 1.8 | 200×50 |
| catalogue | GET /api/exam-navigation/jee-main/catalogue | 5.5 | 6.1 | 24.8 | 200×50 |
| start | POST /api/sets/{id}/start | 15.2 | 16.9 | 19.1 | 200×50 |
| save answer | PUT /api/attempts/{id}/answers/{qid} | 10.2 | 11.2 | 13.1 | 200×50 |
| submit | POST /api/attempts/{id}/submit | 12.5 | 14.3 | 22.9 | 202×50 (grading queued, by design) |
| result | GET /api/attempts/{id}/results (graded read) | 13.0 | 13.5 | 14.5 | 200×50 (+50 earlier reads answered 202 "grading") |

## Page load (signed-out landing, 390 px, preview, cold)
- trials 1456 / 1361 / 726 ms, median **1361 ms**. 0 console errors.
- Preview serves the dev bundle: `/static/js/bundle.js` = 4,250,472 bytes (unminified dev build; not a production size).

## Production bundle (yarn build, 97 files)
- JS total 4,128,081 B raw / 1,287,373 B gzip; CSS total 871,637 B raw / 172,580 B gzip.
- main.js 417,516 B (131,392 gzip); main.css 549,781 B (98,054 gzip).
- Largest chunks (KB raw/gzip): 5972 577/148 · 4006 460/126 · 6876 439/178 · 2519 271/77 · 6277 266/74 · 3528 106/29.

## Limits of this baseline
- One pod, one user, serial calls, 30-question paper (a NEET paper is 180 questions; re-measure the 180-question path when NEET content exists). No load, no concurrency; the 10,000,000 target is only ever claimed from measured load tests later (DECISIONS.md).
