# Phase 118: L12 Scale and reliability for launch day (+ PIN-reset safety)

Version: phase-118 (27 Dec 2026). Plan: launch_plan.md P118.

## Goal
Production survives launch day:
- 10,000 concurrent students simulated;
- monitors and alerts live;
- daily backups in production;
- graceful degradation when something breaks.

The PIN-reset risk is reduced without changing the owner's simple "number + new PIN" flow.

## Facts (27 Dec)
- **Backend:** FastAPI + MongoDB.
- **Production:** https://rapid-rank.emergent.host, with its own managed MongoDB.
- **Speed meter:** owner read at `/owner-speed`.
- **PIN reset (owner decision, Phase 71 REQ-204..208):** number + new PIN, with no OTP. Anyone who knows a number can reset its PIN (3 a day a number, 10 a network) or lock the owner out. A 24 h reward hold exists.
- **Edge CORS:** the preview's edge adds `access-control-allow-origin: *` to every answer.

## Functional requirements
- REQ-11801 [always] The system shall pass a staged load test (1k → 5k → 10k virtual students), using a realistic mix of Home, Wit Cards, RF rounds, Match rounds, duels (WS), Colleges, Rank and beacons, run against a production-like local stack (not the shared preview ingress).
- REQ-11802 [always] The system shall have every hot query index-backed (slow-query log at 0 over 100 ms in the test), and add the missing indexes without changing data.
- REQ-11803 [always] The system shall size the DB pool, worker count, timeouts and backpressure so that overload gives fast 503s with Retry-After, never hangs.
- REQ-11804 [unwanted] If Mongo or the content release is unavailable, then the system shall serve cached reads (Home, Wit Cards, Colleges), put Match into resting, and show the app's error cards. It must never crash.
- REQ-11805 [always] The system shall provide an uptime monitor script/config for `/api/health/deep`, plus an error-rate alert, that the owner can turn on (documented; no paid service required).
- REQ-11806 [always] The system shall take a daily backup in production to Emergent Object Storage, with 7-day retention, plus a documented scratch-restore drill.
- REQ-11807 [always] The system shall pass a 2 h soak with flat memory and 0 errors.
- REQ-11808 [event] When a PIN is reset by "Forgot PIN", the system shall:
  - (a) keep the student's already-signed-in devices signed in, and on their next open show "Your PIN was changed. If this wasn't you, set a new PIN here" (an authenticated PIN change, not limited by the reset quota);
  - (b) block account deletion for 7 days after a reset;
  - (c) keep the 24 h reward hold (interpreted: protects students without changing the owner's flow).
- REQ-11809 [always] The system shall document whether the production edge adds `access-control-allow-origin: *`, and the exact check for the owner after Deploy.
- REQ-11810 [always] The system shall store the store-screenshot kit (/app/store-screenshots/v1) in Emergent Object Storage as well.
- REQ-11811 [always] The system shall leave the look, behaviour, data, goldens (86/86) and Speed Score unchanged, apart from REQ-11808.

## Quality requirements
```
Q-11801  Tag: Scale.10k
         Scale: p95 ms and error % at 10k virtual students
         Meter: load tool (k6/locust) against a production-like local stack, niced
         Must: p95 ≤ 300 ms, errors ≤ 0.1 %
         Plan: p95 ≤ 150 ms, 0 errors
Q-11802  Tag: Soak.2h
         Scale: memory growth and errors over 2 h
         Meter: soak
         Must: < 10 % memory growth, 0 errors
         Plan: flat, 0
```
