# Phase 97 (Match W8): Rewards + Multiplayer 2

Version: phase-97. Builds on phase 96: live 1v1 duels, practice rival, shared friends and blocks, and server replay per seat.

Reuses the Rapid Fire (RF) systems mapped on 22 Dec 2026:
- `rewards/service.py` award, streak and reward_hold
- `trophy/trophy.py` boards and the weekly league
- `duels/rooms.py` and `duels/gangs.py`
- `cups/*` (cups, Cup Night clock)

The product, personas and Match rules are in [overview](../overview.md). This phase covers what Match gives back (XP, coins, diamonds) and group play (rooms, Gang War, Cups, Cup Night, Friends League, All India board).

## Goal
- Students earn the app's own XP, coins and diamonds from Match. Payment is made only for games the server has verified by replay, and farming must not pay.
- Students can play Match with up to 4 friends in a room, as a gang against a gang, in cups and on Cup Night.
- Students can climb a Match Friends League and a Match All India board.
- Rapid Fire's numbers, boards and behaviour stay exactly as they are.

## Decisions (CTO, 22 Dec 2026)
- **One wallet, separate boards.**
  - Match pays into the shared profile in `rf_profiles`: xp, coins, diamonds and level. A student has one app wallet. (interpreted)
  - Match has its own boards: Match weekly stats and Match All India XP, by exam.
  - Match never writes RF's `exam_stats.*` or `rf_week_stats`, so RF boards and league are unchanged.
  - The daily streak is not touched in W8.
- **New code only.** `features/match/rewards.py` contains `award_match` with its own payout table. It reuses the `rf_awards` idempotency (ref `match:<kind>:<id>`), `reward_hold`, `level_of` and the IST day/week helpers by import.
  - No RF function changes behaviour.
  - Parallel Match modules are built for rooms, gang war, cups and Cup Night on `match_*` collections.
  - Gangs themselves are shared: the same `rf_gangs` membership, codes and names.
  - Match gang-war W/L is kept in a Match record, so the RF gang record is unchanged.
- **Verified only.** Only a settled, server-replayed round or duel pays. A client summary never pays.
  - No back-pay for rounds played before this phase.
- **Payout table.** These are starting values. The builder calibrates them so the median Match XP per minute of play is within ±15% of the median Rapid Fire XP per minute, documents the calibration and keeps the shape:
  - Solo round:
    - Verified attempt ≥ 20 s: 5 XP.
    - Clear: 20 XP + 10 XP per star, and coins of 2 per star.
    - Repeat clears of the same level on the same IST day pay 0 after the 2nd.
  - Live duel, human against human: 20 XP played, plus 60 XP and 50 coins for a win.
  - Practice-rival duel: 10 XP played, plus 20 XP and 10 coins for a win.
  - Room of 3–5 players: 20 XP played. Place 1 gets +60 XP and 40 coins, place 2 gets +30 XP and 15 coins, which applies only when there are 4 or more humans.
  - Gang war: members of the winning side get +40 XP and 30 coins each; everyone seated gets 20 XP for playing.
  - Cups and Cup Night: the RF cup coin and gem formulas apply as they are, through the Match cup payout.
- **Diamonds (Match phoenix).**
  - Consecutive verified cleared rounds (solo or duel) hit milestones of 3/5/10/15/20, which pay red/blue/emerald/gold/kohinoor.
  - A failed round resets the run.
  - A forfeit pays no diamonds.
- **Anti-farming (RF has none; Match has it from day 1).**
  - The daily Match XP cap is 1,500 XP per IST day (estimate). Coins are capped at 600 a day.
  - Payment for the same human opponent stops after 5 paid duels a day.
  - Practice-rival duels pay for at most 10 a day.
  - Any paid game needs a verified elapsed time of ≥ 20 s and ≥ 6 board-changing moves. Anything less pays 0.
  - Rooms and gang wars pay only when at least 2 humans played to the end.
  - The RF `reward_hold` after a PIN reset applies to Match too.
  - Every zero payout records its reason, for example "daily cap", so the result screen can say why.
- **Rooms.**
  - A host invites up to 4 friends (5 seats). Empty seats can be filled by practice rivals if the host chooses.
  - Everyone plays one identical RoundConfig, the same as duels.
  - The ranking uses the duel winner rule: cleared > score > stars > time.
  - There is a live strip for each player.
- **Gang War.**
  - On demand. A gang challenges another gang (RF pattern: up to 5 seats a side).
  - The side score is the mean verified score of its seated members. A non-finisher counts as their checkpoint, or 0.
  - Ties: more members cleared, then a tie.
- **Cups.**
  - 4/8/16 brackets of Match duels, using the RF cup flow, break times and practice-rival fill.
  - Ties use the duel winner rule, then "did not leave", then "real player over rival".
- **Cup Night (Match).**
  - Every day at 21:00 IST, doors open from 20:30. This avoids clashing with RF Cup Night at 20:00. (interpreted)
  - Per exam. JEE only while the NEET portal is off.
  - A 5-minute reminder, groups of up to 16 and one seat a night.
- **Match Friends League.**
  - Weekly, Monday 00:00 to Sunday 23:59 IST, with the friend circle frozen at the week boundary.
  - Ranked by weekly Match XP, then wins. It needs at least 3 active players.
  - Last week's top 3 claim 150/100/50 coins once.
- **Match All India board.** Cumulative Match XP per exam: top 100 plus your own rank. Test players are kept off it.
- **Visibility.** Everything stays behind the Phase 95 portal flag, or dev. Nothing pays on the live app until the flag is on.

## Functional requirements
- REQ-9701 [event] When a solo Match round is settled as verified, the system shall pay XP and coins per the payout table into the student's shared profile.
- REQ-9702 [unwanted] If a round is unverified, shorter than 20 s or has fewer than 6 board-changing moves, then the system shall pay 0 and record reason "too short" or "not verified".
- REQ-9703 [event] When a live duel settles, the system shall pay each human seat once, per the duel or practice-rival rows of the table.
- REQ-9704 [unwanted] If a payout would exceed the daily Match XP or coin cap, then the system shall pay up to the cap and record reason "daily cap".
- REQ-9705 [unwanted] If a student has already been paid for 5 duels today against the same human, then the system shall pay 0 for further duels against them and record reason "same rival limit".
- REQ-9706 [unwanted] If a student has already been paid for 10 practice-rival duels today, then the system shall pay 0 for further ones and record reason "practice limit".
- REQ-9707 [always] The system shall pay any game reference at most once per student, even when settle runs more than once.
- REQ-9708 [event] When a student's run of consecutive verified clears reaches 3, 5, 10, 15 or 20, the system shall pay the matching diamond: red, blue, emerald, gold or kohinoor.
- REQ-9709 [always] The result screen shall show what was paid ("+40 XP · +4 coins") or the zero reason.
- REQ-9710 [event] When a host creates a Match room and invites up to 4 friends, the system shall seat everyone who joins on one identical round once the host taps Start.
- REQ-9711 [unwanted] If an invited friend is blocked by the host or by a seated player, or is not a friend, then the system shall refuse the invite with "Can't invite this player".
- REQ-9712 [event] When a room round settles, the system shall rank the players by cleared > score > stars > time and pay places per the table.
- REQ-9713 [event] When a gang challenges another gang to a Match Gang War, the system shall seat up to 5 members a side on one identical round.
- REQ-9714 [event] When a Gang War settles, the system shall decide the winning side by mean verified score and record it in the Match gang record only.
- REQ-9715 [event] When a student joins a Match cup of 4, 8 or 16, the system shall run its bracket of Match duels to a champion, filling empty seats with practice rivals.
- REQ-9716 [unwanted] If a cup player leaves mid-cup, then the system shall advance their opponent.
- REQ-9717 [event] When it is 20:30 IST, the system shall open the doors for that night's Match Cup Night (21:00 IST) for JEE.
- REQ-9718 [event] When Cup Night starts, the system shall draw the seated students into groups of up to 16 and start round 1 within 30 s.
- REQ-9719 [unwanted] If NEET's portal flag is off, then the system shall not run a NEET Match Cup Night.
- REQ-9720 [always] The Match Friends League shall rank the student's friends by this week's Match XP, then wins.
- REQ-9721 [event] When a new week starts, the system shall let last week's Match league top 3 claim 150, 100 and 50 coins once each.
- REQ-9722 [always] The Match All India board shall list the top 100 students by Match XP for the chosen exam, plus the viewer's own rank.
- REQ-9723 [always] Rapid Fire payouts, the RF All India board, the RF Friends League, the RF gang W/L, RF cups, RF Cup Night and the streak shall behave exactly as before.
- REQ-9724 [always] Match rewards shall stay off until the Phase 95 portal flag is on for that exam, or the environment is dev.
- REQ-9725 [always] The OpenAPI spec shall document every new route under a `match-v1-*` tag.

## Quality
```
Q-9701 Tag: Money.Once        Scale: double payouts per game ref         Meter: tester replays settle 20× concurrently on 10 games          Must: 0   Plan: 0
Q-9702 Tag: Money.Farming     Scale: XP gained beyond caps in a day      Meter: scripted farm of 100 short/bot/same-rival games              Must: 0   Plan: 0
Q-9703 Tag: Fairness.Economy  Scale: Match XP/min ÷ RF XP/min (median)   Meter: builder sim + tester spot-check                              Must: 0.75–1.25  Plan: 0.85–1.15
Q-9704 Tag: Regression.RF     Scale: changed RF numbers/boards/flows     Meter: RF suites + before/after board snapshot diff                Must: 0   Plan: 0
Q-9705 Tag: Live.Latency      Scale: s from a swipe to rivals' strips, room of 5   Meter: 3 browsers + 2 rivals, ≥ 12 samples            Must: ≤ 1.5 p95   Plan: ≤ 0.6
Q-9706 Tag: Clarity           Scale: result screens showing a payout or a zero reason   Meter: tester, every game type                 Must: 100%   Plan: 100%
Q-9707 Tag: CupNight.Timing   Scale: s from 21:00 IST to round 1 start   Meter: QA clock offset, 3 nights                                    Must: ≤ 60   Plan: ≤ 30
```
