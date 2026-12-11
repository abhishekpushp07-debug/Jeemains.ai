# Phase 16 report: watching live matches + Gangs & Gang Wars

## Built
- Backend:
  - `features/duels/gangs.py`: gangs, our own blocklist (English plus Hindi/Hinglish in Latin letters), Gang Wars, W/L/T recorded once.
  - `duels.py`: team mode with best-N scoring, `GET /rf/duels/live`, `GET /rf/duels/{id}/watch` (circle only, 100-watcher cap, no cards).
  - `rooms.py`: Gang War rooms, up to 5 a side.
  - `seed_gangs.py`: two TEST gangs, update-only.
- Frontend:
  - `src/duel/LiveStrip.tsx`, `app/rapid/watch.tsx` (duo / list / team).
  - `app/rapid/gang/new.tsx`, `app/rapid/gang/[gid].tsx`, `app/rapid/join-gang.tsx`.
  - `src/duel/MyGangs.tsx`, `src/duel/gangs.tsx`, and 8 generated emblem images in `assets/emblems/`.
  - Team-mode copy in the room, the banner and the result. The Gang tab page is titled "Gang & Friends".

## Measured (tests/measure_phase16.py)
| Q | Result | Must / Plan |
|---|---|---|
| Q-90 privacy | 0 leaks in 19 probes | 0 / 0 |
| Q-91 watch freshness | answer → watcher median 1.13 s at 1.5 s polling | 3 / 1.5 s |
| Q-92 Gang War correctness | 0 failures in 15 wars (3v5, 1v1, 2v2; answer / tie-by-time / forfeit); best-N, W/L/T moved exactly once, each player paid once | 0 / 0 |
| Q-93 gang rules | 0 breaches (21st member, 201st, 11th gang, 3 leader-only probes) | 0 / 0 |
| Q-94 load | 100 watchers polling every 1.5 s for 60 s (4000 requests): p50 44 ms, p95 46 ms; the 101st gets 409 | 500 / 150 ms |
| Q-95 layout | testing agent: 0 issues at 390 and 340, light and dark | 0 / 0 |

## Deviations and notes
- Tab label stays "Gang" (one-word tab rule); the page title is "Gang & Friends".
- The name check blocks a word that starts with a blocked term, and short terms only as whole words. "Kshitij", "Therapists" and "Scunthorpe" pass; "M.C. Squad" and "Mdrchod" are blocked.
- "Live now" hides matches where no human has answered for 90 s. Players are not counted as watchers.
- The dark-theme GlossyCTA (kit) looks muted; it is unchanged from the accepted Phase 13 kit.

Tests: test_phase16.py (4) and test_phase16_review.py (10, testing agent). Testing iteration 24 fixed a cold-open watch bug (the effect now reruns when the token arrives). Screenshots: shots/ (22).

## Owner test iteration 14 fixes (Dec 2026)
- Gang-name filter: masks (* _ - . # % ?), look-alikes (@ $ ! 0 1 3 4 5 7 8 9), v→u, ph→f, ck→k, repeated letters; masked letters match as wildcards. Clean names still pass. Tests in tests/test_phase16.py.
- CHALLENGE GANG opens the chapter picker right there (arena picks, else ALL subjects); errors show inline in the Gang War card.
- Duel: last-card skip shows "Waiting for {name} to finish…" at once; the reveal never jumps to the next card.
- e1_tests/acc_helpers.free_phone(): 6000002000–6000009999.
