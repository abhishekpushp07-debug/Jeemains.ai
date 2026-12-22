# Phase 96a evidence (backend for Match live duels)
- Tests: tests/test_match_phase96.py 9 passed (isolated pytest DB, fixture-guarded); full Match suite 85 passed.
- Bot tuning accepted (root): L1–30 46.2% / L31–70 40.4% / L71–100 38.2% (mistake 0.30 / 0.00 / 0.10; pace 1.2 s at L1 → 2.2 s at L100). bot_tuning.json.
- Rapid Fire suites before 70 passed / 3 failed, after 72 passed / 1 failed. **Pre-existing cups flake:** tests/test_phase18.py cups tests (test_cups_correctness_many etc.) fail depending on run order/time and pass alone; not caused by 96a and not fixed now (root).
- Ops (22 Dec): DEV_ROUTES=1 on the PREVIEW backend via the supervisor program env + watchdog re-add guard. **Preview only; remove before any production check.** Smoke: quick-match 201 with a tscheck- guest (duel deleted after), catalog portal {JEE:false, NEET:false}, Rapid Fire /api/rf/history 200.

## 96b gaps closed (backend, $0)
- GET /api/match/v1/duels/{id}/h2h: caller's settled W/L/T vs the OTHER seat of that duel, resolved server-side (Quick Match pair, code join, invited side). Vs the bot: a separate record (`vs_practice_rival: true`, label "practice rival"). Body: {opponent:{name,bot,label}, vs_practice_rival, wins, losses, ties, played}; 409 no_opponent while waiting; 403 not_your_duel. /h2h?pid= unchanged (human records only). No raw social uids in views, inbox or h2h (inbox shows from_name).
- POST /quick-match `rival: true`: never pairs with a waiting human; creates a kind "rival" duel (outside the quick pairing pool) and the same deterministic bot joins at once. Without the flag: unchanged (20 s). Bot rematches also use kind "rival" now (same at-once join, no longer claimable by a human in the instant before the bot joins).
- COUNTDOWN_LEAD_S = 3: start_at = join time + 3 s (quick claim, code join, bot join). Wall check = now − start_at (negative before start, so any log before start_at is bad_timer); ends_at = start_at + limit + 75 s + 10 s; the bot timeline starts at start_at. **Clients should drop their own 3 s lead** and count down to start_at using server_now.
- Tests: test_match_phase96.py 12 passed (isolated DB); Match suite 88 passed.

## Polish (after iteration_122), $0
- Quick Match pairs on the CLAMPED level (chapter content ceiling applied before the ±10 query); the waiting duel stores the clamped level. E.g. ceiling 70: requests 85 and 90 both become L70 and pair.
- Progress: up to 2 snapshots/s per seat (429 beyond; in-memory per-seat stamp). Each accepted snapshot is fanned out in memory to the other seat and watchers BEFORE the DB write (no DB round trip between receipt and send; one read for auth/seat).
- Server-side receipt -> WS send: in-process test p50 1.2 ms / p95 1.4 ms (n=8); live preview backend, client post -> WS receive incl. HTTP: p50 3.3 ms / p95 40.4 ms (n=12; smoke duel deleted). The 1.5 s p95 seen in 96b was the old 1/s cadence, not the server.
- Tests: test_match_phase96.py 14 passed (isolated DB); Match suite 90 passed.
