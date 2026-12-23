# Phase 102 - performance baseline (before any Phase 102 change)

Build: `expo export -p web` of the commit before Phase 102 (`/tmp/p102_base`), served locally, preview backend.
Throttle: Chromium CDP, **6x CPU + Fast 4G** (1.6 Mbps down / 150 ms RTT), fresh profile per run, 3 runs, medians.
Harness: `phase102/p102_perf.mjs` (raw runs: `perf_base_runs.log`). Scroll: `phase99/l2_scrollfps.mjs` (4x CPU, 6 runs).
Backend: `phase102/p102_load.py` - a second uvicorn on the preview data, pinned to one core + 25 % SIGSTOP/SIGCONT
duty cycle (= 0.25 CPU, pattern of `phase98/slowcpu_r1`), 100 virtual students, 1-3 s think time, 90 s (`load_before.json`).

## Frontend (ms, medians)
| Flow | Baseline |
|---|---|
| Home cold TTI (tiles interactive) | 5517 |
| Home art fully painted (all tiles + bubbles) | 16068 |
| Physics subject open (fresh profile) | 1390 |
| Colleges list open (in sequence) | 2660 (isolated probe: ~2500) |
| College detail open | not measurable (harness selector; fixed later, after 938) |
| Rank open | 3321 |
| NEET Home TTI | 5538 |
| Botany subject open | 3983 |
| Cold-load bytes | JS 951 KB, **images 3.80 MB**, API 54 KB, other 413 KB; **219 requests**, 5.22 MB total |
| Home scroll (4x CPU) | 56.2-56.7 fps median, 3-4 long frames (>50 ms), worst 117 ms |

## Backend (0.25 CPU, 100 students)
| | Baseline |
|---|---|
| Throughput | 17.7 req/s (server saturated) |
| p50 / p95 / max | 2842 / 5582 / 14275 ms |
| Unexpected errors | 45 (Gang War board read timeouts) |
| Colleges index p50 | ~4.5 s |

## Causes found
1. **Image weight**: the owner art is 1600x1600 PNG/JPEG (~300-600 KB each); Home pulls 9 tiles + bubbles + backgrounds = 3.8 MB, the main reason Home art took 16 s on Fast 4G.
2. **Stories formula prefetch**: ~240 small image requests at 600 ms racing the Home art.
3. **Colleges index rebuilt per request**: 5 Mongo scans + 115 KB JSON serialization on every call; gzip at Starlette's default **level 9** on every response (the CPU hog at 0.25 CPU).
4. **Gang War board**: on cache expiry every concurrent request re-ran the aggregate (thundering herd) -> timeouts.
5. **Route code**: on web each route chunk is fetched only on tap (~400-500 ms of the Colleges open).
6. Remaining (not fixed): ~1.0-1.6 s of main-thread work right after a tap on a refocused Home (React re-render, minified - needs a dev profile build); JS bundle parse dominates the 5.4 s cold TTI.
7. Colleges release refusal (`templates/medical_copy.json`): `python -m features.colleges.release check` now reports every sha256 matching and health `already applied` - no data change needed.
