# Phase 96 (Match W7): Multiplayer 1 — live 1v1 Match duels

Version: phase-96. Builds on phase 95 (JEE playable, server flag), rules 2.0.0 (timed rounds, server replay) and the existing Rapid Fire duel stack (`backend/features/duels/duels.py`, `social.py`, `rooms.py`; `frontend/app/rapid/duel.tsx`, `src/duel/*`). Owner request (21 Dec 2026): the full Rapid Fire–style multiplayer for Match, with friends shared automatically (the app already has one global friends list in `rf_friends`).

## Goal
Two students play the same Match round live, each on their own board. Both get the same deck, seed, level and timer. Each sees the other's progress live, and the server decides the winner from verified replays. Friends, friend codes, blocks and the head-to-head record are shared with Rapid Fire.

## Decisions (CTO)
- **Separate module.** The duels live in `backend/features/match/duels/` with their own `match_duels` collection. They reuse the friends, blocks, profiles and auth helpers through imports. **No Rapid Fire file changes behaviour.** Additive hooks are allowed only if they are needed and invisible to Rapid Fire.
- **Same round for both.** Both players get one server-made RoundConfig (rules 2.0.0): the same deck_set_ids, seed and level.
  - Level: for an invite, the lower of the two players' remembered levels for the chosen chapter(s). For Quick Match, the waiting player's level, and joiners are matched within ±10 levels, otherwise a bot.
  - Time limit: 29 + L, with the time-out rule unchanged (−1 life, +15 s).
- **Winner rule.** The server decides from the verified replay of each player's RoundLog, in this order:
  1. cleared beats not cleared;
  2. then higher verified score;
  3. then more stars;
  4. then lower elapsed time;
  5. otherwise a tie.

  A player who never finishes by `ends_at` (limit + 75 s + 10 s grace) is scored from their last verified checkpoint, or 0. Forfeit loses.
- **Integrity.**
  - The server stamps start_at.
  - Each finish must arrive before ends_at.
  - The log's summed time must be ≤ server wall-clock elapsed + 2 s.
  - The server replay is the only score.
  - Live progress messages are display-only and never decide the winner.
- **Live channel.** A WebSocket `/api/match/v1/duels/{id}/ws`, the same pattern as the Rapid Fire duel (first frame token or guest, ping 20 s), with a polling fallback.
  - The client posts a progress snapshot (score, tiles left, lives, moves, time used) at most once per second, or on each merge.
  - The server pushes the masked duel view: the opponent's progress, never their tiles or answers.
- **Bot.** If no human joins Quick Match within 20 s, or the player taps "Play a practice rival", a bot plays the same deck. The bot is the engine's route-greedy sim player:
  - pace 1.2–2.2 s per move, scaled by level;
  - a mistake rate tuned so it wins about 45% against a median student.

  It is deterministic from the duel id and labelled "practice rival". The bot's progress is simulated on the server timeline.
- **Rematch (Badla).** After a result, "Rematch" invites the same opponent. The new round uses the same chapter(s) and the next level band rule, with a fresh deck through rotation. The head-to-head record is shown.
- **Spectate.** Friends can watch a live Match duel: opponent-style progress for both players, up to 100 watchers. The friend-circle rule is the same as Rapid Fire's `can_watch`.
- **No rewards in W7.** Rewards and XP land in W8 under the anti-farming rules, so duels pay nothing yet.
- **Visibility.** Everything stays behind the Phase 95 portal flag (Match is reachable only when the flag is on, or in dev).

## Functional requirements
- REQ-9601 [event] When a player taps Quick Match in Match setup, the system shall claim a waiting duel with the same scope (chapter set) and a level within ±10, or else create one. It shall start a practice-rival bot after 20 s with no join.
- REQ-9602 [event] When a player taps "Challenge a friend", the system shall create a 6-character invite code (30 min). The player can share it or send it to a friend from the shared friends list. The friend joins by code or from an inbox banner.
- REQ-9603 [always] Both players shall play the identical RoundConfig, with the same deck, seed, level and time limit. A countdown starts at the server's start_at.
- REQ-9604 [always] During play, each player shall see a compact live opponent strip: name or avatar, score, tiles left, lives and a progress bar.
- REQ-9605 [event] When both finish, or at ends_at, the server shall replay both logs and decide the winner by the rule above. Both shall see the result: verified scores, stars, time, head-to-head, Rematch and Share.
- REQ-9606 [unwanted] If a player disconnects, then their round shall continue to be timed by the server. Reconnecting within ends_at resumes their board from the local log. Otherwise they are scored at their last verified checkpoint, or 0.
- REQ-9607 [event] When a player forfeits, the opponent shall win immediately.
- REQ-9608 [always] Blocked players shall never be matched or invited, and invites shall honour the shared friends and blocks.
- REQ-9609 [event] When a friend is in a live Match duel, friends allowed by `can_watch` shall be able to spectate read-only progress.
- REQ-9610 [event] When a player taps Rematch, the system shall invite the same opponent to a new duel with a fresh deck.
- REQ-9611 [always] Friends added in Rapid Fire shall appear in Match, and friends added in Match shall appear in Rapid Fire: one list, with no sync job.
- REQ-9612 [always] Rapid Fire duels, rooms, gangs, cups and the Badla strip shall keep working exactly as before.
- REQ-9613 [always] The OpenAPI spec shall document every Match duel route under `match-v1-duels`.

## Quality
```
Q-9601 Tag: Integrity     Meter: tester submits tampered logs, late finishes, other-player finishes      Must: 0 accepted as verified
Q-9602 Tag: Live.Latency  Meter: opponent strip update delay, preview, 2 browsers                         Must: ≤ 1.5 s p95   Plan: ≤ 0.6 s
Q-9603 Tag: Fairness      Meter: both players' configs identical (hash), 50 duels                         Must: 100%
Q-9604 Tag: Bot.Balance   Meter: bot win rate vs the median sim student, 1,000 sims per band             Must: 35–55%
Q-9605 Tag: Regression    Meter: Rapid Fire duel/room/gang/cup + Match solo regression                   Must: 0 broken
Q-9606 Tag: Perf          Meter: dropped frames over 30 swipes in a live duel (production web)          Must: ≤ 2
```
