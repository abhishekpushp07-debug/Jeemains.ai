# Phase 140 Step 2: Match tuning v3 (rules 3.0.0 / tuning tv7)

Preview only. Nothing published. NEET portal still OFF (integrity118 `portal_neet: false`).

## Constants changed (client `frontend/src/match/engine/{engine,v2}.ts` = server `backend/features/match/engine/{core,v2}.py`)
| What | tv6 (2.0.0) | tv7 (3.0.0) |
|---|---|---|
| Round time | 29 + L s | 300 s at every level and in every mode |
| Time-out | −1 life, +15 s | unchanged |
| Ice per move (`TUNING[n].ice.every`) | every 2 moves | every 5 moves |
| Ice thaw by band (L1-30 / 31-70 / 71-100) | 26 / 31 / 48 | 10 / 12 / 19 (ICE_SCALE still applied) |
| Opening ice `openMin` / `openThaw` | 14 / 10 | 6 / 4 |
| Trap frost | 3 moves | 1 move (`TV7_FROST`) |
| Trap penalty, TIME_BONUS_PER_S = 2, hint cost, splash, combo | unchanged | unchanged |
| `RULES_V2` / `TUNING_V2` | 2.0.0 / 6 | 3.0.0 / 7 |

`TUNING[7]` = `TUNING[6]` with only `ice` changed (test asserts every other band key is equal). Deck budget is unchanged.
`RULES_TUNING = {"2.0.0": 6, "3.0.0": 7}`: a config is valid only with its own tuning and time limit.

## Old rounds
- New rounds (solo, multi-chapter, revise, duel, room, cup, Cup Night) are made as 3.0.0.
- Replays of a finished 2.0.0 round keep 2.0.0 / tv6 / 29 + L s (same deck and seed).
- An open 2.0.0 round, or a duel started before the switch, finishes under its stored config.
- `round_no` (deck rotation) counts both timed versions, so rotation carries on and does not restart.
- Requests may still send `rules_version: "2.0.0"`: it still means "a timed round", and the round is made as 3.0.0.

## Goldens (made on purpose)
- `golden_rules_v2.json` unchanged: 86/86 replay exactly in TS and Python under tv6.
- New `golden_rules_v3.json`: 94 vectors, 9 categories, 94/94 TS == Python. Random parity check: 480/480 (3.0.0).

Golden diff, old to new (median per category):
| cat | v2 score | v2 bonus | v3 score | v3 bonus | limit v2 → v3 |
|---|---|---|---|---|---|
| clear_1star | 114.5 | 12 | 119 | 12 | 34-49 → 300 |
| clear_2star | 96 | 15 | 323.5 | 221 | 34 → 300 |
| clear_3star | 189 | 59 | 613 | 537 | 34-74 → 300 |
| fail_lives | 32 | 0 | 24 | 0 | |
| hint_ok | 17 | 0 | 619.5 | 551 | |
| timeout | 27 | 0 | 45.5 | 0 | |
| trap | 0 (n=2) | 0 | 607 (n=8) | 431 | |
| undo_ok | 53.5 | 0 | 611.5 | 513 | |
| undo_refused | — | — | 678 (n=2) | 502 | |

## Score mix (route sim, 100 rounds per row, ~1.5 s per swipe)
| L | rules | clear | 3-star | pair pts | time bonus | bonus share | elapsed s | ice spawns |
|---|---|---|---|---|---|---|---|---|
| 1 | 2.0.0 | 0.79 | 0.14 | 90 | 14 | 14 % | 26.8 | 17 |
| 1 | 3.0.0 | 1.00 | 0.93 | 90 | 576 | 87 % | 11.7 | 1 |
| 30 | 2.0.0 | 0.86 | 0.63 | 117 | 68 | 35 % | 24.9 | 14 |
| 30 | 3.0.0 | 0.97 | 0.96 | 117 | 572 | 82 % | 13.8 | 1 |
| 70 | 2.0.0 | 0.60 | 0.60 | 204 | 128 | 39 % | 34.1 | 23 |
| 70 | 3.0.0 | 0.88 | 0.95 | 204 | 484 | 69 % | 58.2 | 7 |
| 100 | 2.0.0 | 0.56 | 0.61 | 330 | 174 | 35 % | 46.0 | 26 |
| 100 | 3.0.0 | 0.91 | 0.88 | 320 | 454 | 59 % | 72.4 | 8 |

Pair points stay the same. The time bonus now makes up most of the score (59-87 %, was 14-39 %). Bot probe on the dense fixture:
a 2.6-6 s/swipe player with 60 % mistakes cleared 30/30 rounds. Only a ~9 s/swipe, 80 % mistake player still loses on lives.

## Boards + Cups period
- `features/match/period.py`: period `3.0.0` starts once, at the first read or write (`match_periods`, `$setOnInsert`, on the dclock).
- League week rows and All India XP rows go to `<uid>:<week>@3` / `<uid>:<exam>@3` with `period: "3.0.0"`. Old rows are never written or read again, so they stay frozen.
- A league week that ended before the period start keeps its old final and its old claim ref. From the start week on, finals and refs carry `@3`.
- All India ranks only this period's XP (cache key includes the period).
- New cups carry `period`. `/cups/open` lists only this period's lobbies. Cups and duels already running finish under their own configs.
- `/boards/league`, `/boards/all-india`, `/cups/open` and `/cups/night` return `period {rules_version, start_ts, start_label}`.
- The UI shows it in the existing caption style: "… · season from 31 Dec 2026" on League and All India, and "Cups season from …" on the Cups card.

## Checks
- `tests/test_phase140.py` (10): constants, time limits, config validation both versions, goldens v2 + v3, time-out mechanic, and over HTTP: solo + multi, replay-of-2.0.0 keeps tv6 and its open round finishes, duel = 3.0.0 + board rows in `@3`, old rows frozen and unread, cup tagged.
- Tests updated on purpose for 3.0.0: phase91 (period.py allowed to use dclock), phase95 (log cap 4687 at 300 s), phase96 (300 s), phase97/97c (`@3` rows), phase98 (a slower, sloppier bot to get an unfinished set), phase113, v2_rounds.
- Backend suite: 404 passed, 7 skipped (match + 11x-14x phases).
- Client: `match-test.mjs` ALL PASS; `--rules-v2` checks both golden sets; worklet check passed (492 files); level137 764/764; tsc clean.
- integrity118: portal_neet false. bundlecheck118: ALL EQUAL.

## Dev: play a round
1. Open the preview (Expo Go QR or web), then Match tab, pick a JEE chapter, then Play. The HUD TIME badge starts at 300s at every level (3 digits, as L71-100 already showed).
2. API: `POST /api/match/v1/sessions {"chapter_id": "jee-phy-11-laws-of-motion", "level": 30, "rules_version": "3.0.0"}` with `X-Guest-Id: tscheck-<you>` gives `config.tuning 7, time_limit_s 300`.
3. Duel: Match, then Duel, then Quick match (a practice rival joins after 20 s). Cups: Match, then Cups, then "Cup of 4". The caption shows "Cups season from …".
4. Boards: Match, then Boards. League and All India show "season from …".

## REQ-14010/14011: time bonus cap (owner decision, in place inside 3.0.0 / tv7)
- 3.0.0 round end: `time_bonus = min(2 x leftover s, pair_points)`, and 0 if pair_points <= 0. pair_points = the sum of `session.completed[].points`, the points for completed sets (splash x combo x level). Trap −20 and hint −10 are not counted.
- Mirrored in `v2.ts` / `v2.py`. A tv7 Round also carries `pairPoints` and `timeBonusCapped`. 2.0.0 rounds have neither and stay uncapped (86/86 unchanged).
- Result screen, same label style: "Time bonus +90 (max = pair points)" when the cap bit, else the old "Time bonus +N (Ns left)".
- The 300 s clock and the 40 % wall are unchanged (REQ-14011).
- tv7 data already in preview: 2 finished + 7 open sessions and 2 duels, all test guests. Their logs still replay (no rule check fails). The stored results of the 2 finished ones keep their uncapped score; nothing re-scores finished rounds. The open ones finish with the cap.

golden_rules_v3.json re-recorded on purpose: the same 94 logs and categories. 72 round hashes changed (every cleared round now has `pairPoints`); the cap bit in 53. TS == Python 94/94. Stars are the same in all 94.
| cat | v3 score before → after cap | bonus after |
|---|---|---|
| clear_1star | 119 → 119 | 12 |
| clear_2star | 323.5 → 219 | 109.5 |
| clear_3star | 613 → 187 | 96 |
| hint_ok | 619.5 → 182 | 96 |
| trap | 607 → 337 | 176 |
| undo_ok | 611.5 → 192 | 96 |
| undo_refused | 678 → 352 | 176 |
| fail_lives / timeout | unchanged (24 / 45.5) | 0 |

Score mix after the cap (route sim, 100 rounds per row):
| L | pair | bonus | bonus share | clear | 3-star | cap bit |
|---|---|---|---|---|---|---|
| 1 | 90 | 90 | 50 % | 1.00 | 0.93 | 96 % |
| 30 | 117 | 117 | 50 % | 0.97 | 0.96 | 97 % |
| 70 | 204 | 204 | 50 % | 0.88 | 0.95 | 100 % |
| 100 | 320 | 300 | 50 % | 0.91 | 0.88 | 81 % |
(2.0.0 for reference: bonus share 14 / 35 / 39 / 35 %.) For nearly every cleared round, score = 2 x pair points.
