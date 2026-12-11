# Phase 14 report — rewards, Weak Topic Sprint, Revision, Practice Rival, celebrations

Date: 2026-12-10. No Universal Key; no old-app hosts (guard: 0 hits). Home unchanged. Kit (src/kit/) reused throughout.

## Built
- **Rewards** (`features/rewards/service.py`, the old app's formulas): XP (correct×10, +25 at ≥80% with ≥10 answered,
  +50 perfect, +60 win / +10 bot loss), coins (correct×2, bot ×1, +50 win, +30 perfect), level √(xp/100)+1, the 5 diamonds
  at 3/5/10/15/20 in a row (red, blue, emerald, gold, kohinoor; Solo and Rival rounds), IST-day streak with the freeze
  rule (a freeze covers one missed day; none can be bought yet), the 9 badges. Pays once: only the call that closes a round
  pays, and `rf_awards (uid, ref)` is unique — parallel resends and offline sync return the same reward. All-skip rounds
  pay nothing ("Answer at least one card…"). Guest → account merge plug-in `rewards` (once, via the registry).
- **Reward panel** in the space kept above the score (+XP, +coins, streak, level bar, diamonds, new badges + toast) and
  the **level-up modal** (old → new level), shown after the cheer squad closes.
- **Weak Topic Sprint** (up to 8 weak subtopics, own still-missed cards first, no diamonds), **Revision cards** page
  (chapters with still-missed cards, most missed first), **Practice Rival** (bot pace 4.0–6.5 s, accuracy 55–80 %, seeded
  runs + the rubber band holding it 1–3 behind once the student has 5+ correct; the live bar and the server use the same
  generator; leaving = a loss, no diamonds). Rival and weak rounds show in Battles.
- **Celebrations** (`src/rapid/Celebrate.tsx`): Phoenix flight with sparks on each diamond (pointer-events none, never blocks
  the next card), combo meter "x{n} streak!", next-diamond chip, soft cheer, the **cheer squad** — the old app's 8-count
  mechanism on our own new stylised illustration (classic long-sleeve cheer uniforms, pleated skirts, pom-poms; no real
  people). It plays on "What a run!", VICTORY, level-up and perfect rounds; a tap closes it. Reduce Motion / Smooth Mode:
  still pose, closes itself. Sound switch in the arena (off = silent everywhere, read at app start).
- **Content fix** (REQ-280): a formula that contains the correct option's text stays hidden until the card is answered.
  Automatic check over the whole served bank: **2781 of 19500 cards** affected (Laws of Motion: 11 of its 30-card sample deal).
- **Housekeeping**: the Expo tunnel preview is back — the `mobile` program expected `/app/mobile`; added a symlink
  `/app/mobile → /app/frontend` and the deps-ready flag; tunnel answers 200. OpenAPI lists the new `/api/rf/profile`,
  `/api/rf/weak`, `/api/rf/revision` (+ `mode` / `forfeit` fields).

## Tests
- Backend: `tests/test_phase14.py` 7 passed (+ tester's `test_phase14_merge.py`); all suites 106 passed, 1 superseded skip.
- Testing agent iteration 16: all journeys pass; 1 medium (sound off ignored on a cold-opened sprint) + minors (rival
  score counted unreached cards; weak/revision header) — fixed after. Level-up waits for the exit sheet and the cheer squad.

## Quality numbers
| Q | Measured | Must / Plan | Verdict |
|---|---|---|---|
| Q-70 payout mismatches vs the formula | 0 (7 scripted rounds incl. perfect, mixed, all-skip) | 0 / 0 | met |
| Q-71 duplicate payouts (5 parallel resends) | 0 | 0 / 0 | met |
| Q-72 wrong IST streak / freeze cases (±1 min around midnight IST) | 0 of 9 | 0 / 0 | met |
| Q-73 frames > 50 ms while the squad plays, CPU 4× | 0, 0, 0, 0, 0 (5 runs) | ≤ 3 / 0 | Plan met |
| Q-74 squad modest, elegant | screenshots both themes (shots/) | pass | owner to judge |
| Q-75 Finish → reward numbers | median 182 ms (10 tries) | 1500 / 600 | Plan met |
| Q-76 cut / overlap (result, reward, level-up, weak, rival, squad; 390 + 340, both themes) | 0 (tester + DOM check) | 0 / 0 | met |

## Screenshots (`shots/`)
cheer squad light + dark, level-up light + dark, reward panel light + dark, rival match dark 390 + light 340, Phoenix flight, combo meter.

## Deviations
- The "soft crowd cheer" is the owner's own win sting played low (no crowd-cheer file exists in the old assets; nothing was generated).
- Smooth Mode has no switch in Me (it turns on by itself on slow phones); Reduce Motion follows the OS setting.
- The preview tunnel needs `/tmp/.frontend_deps_ready`; if the container restarts, `touch` it and `supervisorctl start mobile`.

## Review fixes (owner review iteration 9 → retest iteration 17: all pass)
1. Level-up (REQ-253): "LEVEL UP!" / "You reached Level N" / "Tap to continue"; closes by itself after 2.6 s (measured 2.7 s). Order: result → cheer squad → level-up → (guest) Save your progress, never on top of each other.
2. Reward panel (REQ-251/252): tiles XP / COINS CREDITED / DAY STREAK, "X XP to Level N+1", "Current balance {coins} Coins", DIAMONDS WON with ×n per colour, "Longest Phoenix streak: N", the no-diamond line, and the "Sprint complete" title. Fits at 340 and 390 in both themes.
3. The save prompt waits for the squad, the level-up and (offline) the confirmed reward.
4. Offline (REQ-256): "Rewards are not confirmed yet. Reopen this result to check." The result retries every 8 s and swaps in the confirmed reward once synced (paid once). Reopening from Battles shows it too.
5. Mute (REQ-277), measured: Sound off + cold-opened session + combo, diamonds, cheer and level-up → 0 audio plays. Sound on → 21. Sounds stay silent until the saved switch is read.
Also: the badge toast shows only when the badge is first earned, not on a reopened result; the Sound switch has a 44 pt target and aria-checked.
