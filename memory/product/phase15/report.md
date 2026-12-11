# Phase 15 report: live multiplayer

## Built
- Backend `features/duels/`:
  - `duels.py`: Quick Match, code duels, rival fill-in, WebSocket and heartbeat, payouts with ref `duel:<id>`.
  - `rooms.py`: match rooms, accept/decline banner, Badla.
  - `social.py`: Friend Codes, friends list, block.
- Frontend:
  - `app/rapid/duel.tsx`, `app/rapid/room.tsx`.
  - `src/duel/` (api / useDuel, MatchParts, FriendsPage, ChallengeBanner) and `src/kit/Radar.tsx`.
  - The arena's Gang tab now opens the Friends page; the lobby has QUICK MATCH and PLAY WITH FRIENDS tiles; Battles lists matches.
- The live socket works through the preview ingress (`wss://…/api/rf/duels/{id}/ws`, token in the first frame, a "p" ping every 20 s, reconnect with backoff). Polling every 2.5–3.5 s takes over while the socket is down.
- Seeded test-4, test-5 and test-6 (update-only seeding, listed in test_credentials.md). OpenAPI includes all the new routes.

## Measured
| Q | Result | Must / Plan |
|---|---|---|
| Q-80 fairness | 0 failures in 30 scripted matches (25 one-v-one incl. ties, forfeits, tampering and parallel resends; 5 five-player rooms) | 0 / 0 |
| Q-81 live sync | 48 ms median over public wss (API script, 20 answers); 69–107 ms between 2 browsers; 0.4–2.1 s on polling | 2000 / 600 |
| Q-82 recovery | socket killed 5× mid-match: 0 failures, paid once | 0 / 0 |
| Q-83 start sync | 117 ms apart in 2 browsers | 1000 / 300 |
| Q-84 privacy | 0 leaks (code duel, room, accept, view, rematch, masked cards) | 0 / 0 |
| Q-85 Quick Match wait | tap → first card 9.4–11.2 s (practice rival seated at 5–7 s, then a 3.4 s entry show) | 12 / **8 not met** |
| Q-86 layout | 0 issues at 390 and 340, light and dark | 0 / 0 |

## Deviations
- Q-85 Plan (8 s) is not met. The required 5–7 s wait before a rival (REQ-292) plus the short entry show adds up to about 10 s.
- The rematch button reads "Badla lo · Rematch" after a loss and "Rematch" after a win.
- A player who already finished cannot forfeit: their finished result stands.

## Tests
tests/test_phase15.py (8), tests/test_phase15_public.py (7, testing agent), tests/measure_phase15.py. Testing iterations 22 and 23: all fixes pass. Screenshots: shots/ (20 files).
