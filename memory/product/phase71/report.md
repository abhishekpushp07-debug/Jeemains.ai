# Phase 71 report — speed, security, launch hygiene ($0, no AI)

Independent checks: iteration_79 (2 holes found) → fixed → iteration_80 (33/33 backend, 5/5 UI, no critical).

## Audit (Phase 41 + later vs REQ-7101..7110) and what was built
| REQ | Before | Built in Phase 71 |
|---|---|---|
| 7101 PIN lockout | partial: 5 wrong / 15 min per phone, per-IP 30 | repeat locks double 15→30→60→120… min, cap 24 h, strikes fade after 24 h (limits.py) |
| 7102 guest abuse | missing | ≤5 NEW guests / IP / 24 h; over the cap → 429 (never another person's guest); index guests{ip,created_at} |
| 7103 server scoring | done (server key, one close, unserved ids dropped) | — |
| 7104 RF integrity | partial | <500 ms answers not counted; server wall-clock check; unserved/forged ids flag; flagged = 0 XP/coins/diamonds/rank. Offline rounds: no diamonds, ≤3 paid/player/IST day, ≤6 paid/network/day, only registered guests/accounts paid, played_at future/>7 d unpaid |
| 7105 input limits | partial (pydantic) | bodies >1 MB → 413 (Content-Length) |
| 7106 legal + delete | partial: privacy summary + delete flow | Terms page; full Privacy; public /api/legal/{terms,privacy,delete-account}.html; links in Me, sign-in, Privacy. Text = DRAFT |
| 7107 night reminder | missing | Me → Night reminder (signed-in only), local expo-notifications, default 9:30 pm, 4 times, full permission flow + Open settings; off on sign-out/delete |
| 7108 dev routes | missing | /design-lab: production never; preview only with EXPO_PUBLIC_DEV_ROUTES=1 |
| 7109 speed | partial | measured, within targets — no change needed |
| 7110 | constraint | looks/testIDs unchanged (regression passed) |

Also: client_ip() fixed (it returned the load balancer IP for everyone → every per-IP limit was global).

## Measurements
- Q-7101 p95 (100 sequential, preview URL): home 158–216 ms range across home / chapter cards / RF start / rank (target ≤400) ✔
- Q-7102 Lighthouse mobile perf, median of 3: production web export 75 (≥70 ✔); Metro dev bundle 61 (dev-only overhead)
- Q-7103 largest chapter (195 cards) 130.4 KB gzip (≤250) ✔
- Q-7104 guests 5 created / 3 refused; PIN 5 checks per window then lock, doubling verified ✔
- Q-7105 forged online round 0 counted, 0 XP; forged offline: unregistered 0 paid, registered ≤3/day, never diamonds

Meters: backend/e1_tests/p71_meter.py, p71_abuse.py (clean up after themselves; scratch in /tmp/witcards).
