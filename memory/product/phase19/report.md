# Phase 19 report: All India Rapid (the daily run) and Misfires (Dec 2026)

## Built
- Backend `features/daily/`:
  - `daily.py`:
    - The deck: one fixed 45-card deck per exam per IST day. JEE is 15 Physics / 15 Chemistry / 15 Maths and NEET is 15 Physics / 15 Chemistry / 15 Biology, from 15 chapters per subject, in turn.
    - Never dealt: diagram cards, retired cards, repeated prompts and cards from earlier days. QA decks are marked `qa` and never use up cards meant for real days.
    - Play: one try a day, server-timed (20 s a card + 2.5 s grace, with a 3 s countdown). Cards are masked until answered. Early answers are ignored, out-of-order answers are refused, and replays are safe. Leaving or finishing early marks the rest skipped. Coming back resumes the run.
    - Payout: once, through the Phase 14 award with ref `daily:{exam}:{day}`. Wrong and timed-out cards go to Revision cards (a finished-session record).
    - Board: live, cached for 2 s, sorted by correct, then time, then finish. It shows the top 100 plus your own place beyond 100, with a separate test board.
    - Misfires: unreached cards stay sealed.
  - `clock.py` + `qa_clock.py`: the QA-only clock, off by default. Nothing in the app writes the override.
- App:
  - Arena: the All India card with 5 vector looks (Space Race, World Cup, Lion Clash, Cavalry Race, Bullseye). They are drawn in code, so there are no images to download, and the chosen look is kept on the phone. The daily popup shows once a day per session.
  - `/rapid/daily`: intro, 3-2-1, the 45 cards with reveal, Skip, the leave sheet, the result and Phase 14 reward panel, the board, Misfires (one row of subject chips, sealed note) and the 4:5 share card. Branding is Wit Cards only; the share image goes through `react-native-view-shot` + `expo-sharing`, with a WhatsApp "Message only" option.
  - `/rapid/daily-styles`: the look picker.

## Measured
| Q | Result | Must / Plan |
|---|---|---|
| Q-110 Fairness | Over 10 QA days × 2 exams: 0 different decks for the same day, 0 repeated cards across days, 0 leaks before answering (no answer/explain/id in the card), and 0 leaks through Misfires (43 sealed when leaving at card 2). Today's real JEE and NEET decks also meet the rules (checked by the tester) | 0 / 0 ✓ |
| Q-111 One try | 8 parallel starts made 1 run. 5 parallel replays of the same answer counted once. 5 parallel finishes paid once (1 award). A second start shows "done" | 0 / 0 ✓ |
| Q-112 Board correctness | 2,000 synthetic test-board runs: 0 wrong rows in the top 100 and 0 wrong ranks for 60 sampled places, all compared with a reference sort. A real player's board shows 0 test rows | 0 / 0 ✓ |
| Q-113 Board speed | 500 test-board players start and finish within 60 s while 30 clients poll: board p95 12.3 ms, status p95 51.6 ms | 400 / 200 ✓ |
| Q-114 Midnight | A run started at 23:59:30 still answers and finishes on its own day after 00:00. At 00:00 the new day shows a fresh, non-overlapping deck, the countdown restarts (> 86,000 s) and the yesterday champion line updates | 0 / 0 ✓ |
| Q-115 Layout | Automated DOM check: 0 cut or off-screen text on the All India card (5 looks), popup, intro, countdown, play/reveal, leave sheet, result, board, Misfires and share card at 390×844 and 340×720 in both themes (60 shots) | 0 / 0 ✓ |

Tests: `tests/test_phase19.py` 4 passed, plus the tester's `tests/test_phase19_spot_t1.py` 4 passed. Phase 15, 16 and 18 regressions pass. No-old-app guard: 0 hits. Testing agent: iteration 31 found 1 high-priority timing bug and 4 minor issues, all fixed. Iteration 32 passed. Its optional note (a QA clock set to today's date could mark the real deck `qa`) is fixed too: a deck is QA only when its day isn't the real date. The card on screen when Finish is tapped now shows in Misfires; the rest stay sealed.
