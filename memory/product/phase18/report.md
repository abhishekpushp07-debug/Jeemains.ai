# Phase 18 report: Knockout Cups, Cup Night, the crown, Cheer Squad levels (Dec 2026)

## Built
- Backend `features/cups/`: `cups.py` (Open/Friends cups 4/8/16, 40 s / 300 s lobbies, rivals or byes, 15-card matches seated together, +10 s between rounds, tie-break non-forfeiter → human over rival → faster time, prize table paid once per `cup:{id}` + 60 s sweep, 6-letter watch code ≤100, Trophy Cabinet), `night.py` (Cup Night 8:00 pm IST, doors 7:00 pm, 15-min guard, 7:55 pm in-app reminder, 8 pm draw into cups ≤16 by the server tick, JEE "PCM Mixed" / NEET "PCB Mixed", night bonus diamonds), `squads.py` (4 levels at 1/3/8/15 wins or diamonds, one conditional write per buy, lazily-served art `/api/rf/art/squad{2-4}_{up,down}.webp`, ~30 KB each), `clock.py` + `qa_clock.py` (QA-only clock; off by default, nothing in the app writes it).
- Crown `{won, real}` on profiles, match seats, results, watch views, friends lists, cups; `cup_champion` badge.
- App: `/rapid/cup` hub, `/rapid/cup/[cid]` (lobby, bracket, my match, result, crown celebration once then cheer squad), `/rapid/cup/night`, `/rapid/squads`, arena Cup Night banner + KNOCKOUT CUP tile, Trophy tab Trophy Cabinet card (rest stays "Jald aa raha hai"), in-app night reminder, crown marks, squad-aware CheerSquad ("LEVEL n · TITLE", beams/confetti per level).

## Measured
| Q | Result | Must / Plan |
|---|---|---|
| Q-100 Cup.Correctness | 0 wrong advancers / byes / stuck rounds / double or missing payouts. 19 cups per run of `tests/test_phase18.py`: 12 open cups (4/8/16, alone and 2-5 humans, ties by time, a forfeit), 3 friends cups (final-only, a bye, expired), 1 hub cup, 1 cabinet cup, and 2 Cup Night cups (JEE + NEET). Run 4 times, plus the tester's retest files | 0 / 0 ✓ |
| Q-101 CupNight.Schedule | Draw 2.8 s after 8:00 pm with no app polling. Doors / started / guard copy checked | 0 / 0 ✓ |
| Q-102 Diamonds.Spend | 5 parallel buys: 1 charged, 4 refused, balance exact. Short-diamond message checked | 0 / 0 ✓ |
| Q-103 Cup.Speed | Lobby end → first card: 6.08 / 6.09 / 6.09 / 6.09 / 6.09 s (max 6.1 s) | 15 / 8 ✓ |
| Q-104 Celebration.Taste | Owner judgement. Shots `squad_level{1-4}_{dark,light}_390.jpg` and `crown_first_*`: stylised, fully clothed, knee-length skirts over leggings, richer at each level | for owner |
| Q-105 Layout | 0 cut / off-screen text (automated DOM check) on hub, lobby, bracket (16), Cup Night, crown, cabinet, squads, banner at 390×844 and 340×720 in both themes. The bracket scrolls sideways by design | 0 / 0 ✓ |

Tests: `tests/test_phase18.py` 6 passed, `tests/test_phase18_public.py` + `tests/test_phase18_retest.py` 9 passed (tester). The Phase 14–16 suites pass. No-old-app guard: 0 hits. Testing agent: iteration 29 found 8 small issues, all fixed. Iteration 30 passed, no new bugs.
