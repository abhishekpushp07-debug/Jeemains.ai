# Phase 97c evidence: Match Cups, Cup Night, Friends League, All India (backend, $0)

## What was built
- `features/match/duels/cups.py` (collections `match_cups`, `match_cup_nights`, `match_night_seats`): a parallel of RF cups. `features/cups/*` is not edited; it imports RF's pure helpers `cups.clock` (IST, ist_time, qa_shift) and `cups.cups` (LOBBY_SECONDS, BREAK_SECONDS, ROUND_NAMES, cup_gems).
- **Brackets:** 4/8/16 seats. Every match is a Match duel (`match_duels` with `kind: "cup"`, `cup_id`, `cup_round`, `cup_match`). Lobbies: open 40 s, private 300 s with a code. 10 s breaks between rounds. Practice rivals fill empty seats; a rival-v-rival match is decided deterministically from the cup id.
- **Ties:** the duel winner rule, then whoever did not leave, then the real player over the practice rival.
- **Leaving mid-cup** forfeits your live duel and your opponent goes through.
- **Bracket hook:** the bracket moves on Match's own hook in `duels/api.settle` (RF `duels.HOOKS` is not used). A cup duel pays nothing itself.
- **Cup payout:** RF's formulas (champion 30 + 40 × (humans − 1) coins; runner-up 15 × (humans − 1) when there are more than 2 humans; RF `cup_gems` diamonds, including the night bonus) through `award_match` on ref `match:cup:<id>`, once. The resume path re-pays `payout: "pending"` cups via tick/sweep, and nobody is paid twice. **RF pays cup prizes with `pay_once` directly on rf_profiles and has no daily cap, so Match cup prizes are outside the daily ledger too (`uncapped`).** No XP, like RF. RF's `cups_won` and crown are not touched.
- **Cup Night:** daily at `MATCH_CUP_NIGHT_AT` (default `21:00` IST; the RF QA `cup_clock` offset applies). Doors open 30 min before; the reminder fires 5 min before as an `rf_notices` entry of kind `match_cup_night`. RF's reader only returns kind `cup_night`, so no RF file changes. Groups of up to 16, one seat per student per night (unique seat id). The draw happens on the 3 s server loop (`MATCH_CUP_LOOP=1`, the default), so round 1 starts at most a few seconds after 21:00, within the 30 s requirement. JEE only unless the NEET portal flag is on (DEV_ROUTES never opens NEET). `rf_cup_nights` and `rf_night_seats` are never read or written, and RF's own night is still at 8:00 pm (tested). Night content (root 22 Dec): the subject rotates by IST date (Physics → Chemistry → Mathematics, repeating); 3 chapters full at L20 (content ceiling ≥ 20) chosen from the date: a fixed seeded order per subject, night k of that subject takes the cyclic window [3k, 3k+3), so a set never repeats within 7 nights; if a subject had no full chapter the next one in the rotation plays.
- `features/match/boards.py`:
  - **Friends League:** the RF `week_of` IST week on RF's QA-shiftable `dclock`. Rows come from `match_week_stats` (uid:week), ranked by XP then wins.
  - **Freeze:** the circle (you + the shared friends list) is frozen at the first read in the week (`match_league_circle`), and last week's standings are frozen in `match_league_final` on the first read after the boundary.
  - **Empty state:** fewer than 3 active players gives `empty: true`.
  - **Claim:** last week's top 3 claim 150/100/50 coins once, on ref `match:league:<week>`; a second claim answers 409 `already_claimed`. RF's league claim moves coins directly with no daily ledger, so this is uncapped too.
  - `award_match` already books `match_week_stats` (xp, wins, games, clears) and `match_exam_xp` (per exam) on every paid game. It now also stores `test_player` there; cup and league prizes are not counted on the boards.
- **All India:** top 100 by cumulative Match XP per exam (`match_exam_xp`), plus your own rank even outside the top 100. RF's `test_player` rule applies: QA players see only the test board, real players only the real one. Cached 20 s.
- **Gating:** same as duels (portal flag or DEV_ROUTES); NEET nights need the NEET flag.

## Tests
- `test_match_phase97c.py`: 7 passed, on an isolated DB:
  - a 4-cup with 1 human plus rivals, run to champion with 20× concurrent ticks: 1 payout, coins 30, a red diamond, and a resume that doesn't double-pay;
  - leaving mid-cup;
  - the tie rule;
  - an 8-cup bracket (Quarter-finals, Semi-finals, Final);
  - the Cup Night QA-clock timeline: doors closed, then open, one seat each, NEET closed, the reminder at 20:56, the draw of 18 seats into 16 + 4, round 1 within 30 s, RF night still 8:00 pm, RF collections byte-identical;
  - the league: XP-then-wins ranking with prizes 150/100/50, a single claim then refusal, the weekly freeze, the empty state;
  - All India: top 100 with own rank 106, QA players excluded, cached 20 s.
  - Every test asserts RF boards, cups, nights and exam_stats are byte-identical.
- The Match suite and RF suites are listed in the report.

## Full route list (rooms, gang war, cups, boards)
| method | path | tag | summary |
|---|---|---|---|
| POST | `/api/match/v1/rooms` | match-v1-rooms | Open a room (you host; seat 0); invite up to 4 friends, fill empty seats with practice rivals, then Start |
| POST | `/api/match/v1/rooms/{room_id}/invite` | match-v1-rooms | Invite a friend (shared friends list) to your room; blocks are checked against the host and every seated player; lands in the Match inbox |
| POST | `/api/match/v1/rooms/join` | match-v1-rooms | Take your invited seat by the room's code (from the Match inbox) |
| POST | `/api/match/v1/rooms/{room_id}/rivals` | match-v1-rooms | Host: fill empty seats with practice rivals |
| POST | `/api/match/v1/rooms/{room_id}/start` | match-v1-rooms | Host: start - every seat gets the same RoundConfig (config hash) and the 3 s countdown |
| GET | `/api/match/v1/rooms/{room_id}` | match-v1-rooms | The room, masked for you (the WebSocket's polling fallback) |
| POST | `/api/match/v1/rooms/{room_id}/progress` | match-v1-rooms | Display-only progress (at most 2/s per seat), fanned out at once to every seat and watcher |
| POST | `/api/match/v1/rooms/{room_id}/checkpoint` | match-v1-rooms | A server-verified log prefix (every <= 5 s and on reconnect; at most one per 2 s) |
| POST | `/api/match/v1/rooms/{room_id}/finish` | match-v1-rooms | Your full log, replayed against the shared round; late, foreign or tampered logs are rejected |
| POST | `/api/match/v1/rooms/{room_id}/forfeit` | match-v1-rooms | Leave: you rank last (a lobby seat just leaves; the host leaving a lobby cancels it) |
| GET | `/api/match/v1/rooms/{room_id}/ws` | match-v1-rooms | WebSocket (documented here; an HTTP GET answers 426): live masked views of one room |
| POST | `/api/match/v1/gangwars` | match-v1-gangwar | Challenge another gang (you sit on side A; up to 5 a side; shared rf_gangs membership, read only) |
| POST | `/api/match/v1/gangwars/{war_id}/join` | match-v1-gangwar | A member of either gang takes a seat on their side (up to 5 a side) |
| POST | `/api/match/v1/gangwars/{war_id}/start` | match-v1-gangwar | Challenger: start once both sides have a member - one identical round for every seat |
| GET | `/api/match/v1/gangwars/record/{gang_id}` | match-v1-gangwar | A gang's Match Gang War record (match_gang_record only; the RF gang record is separate and unchanged) |
| GET | `/api/match/v1/gangwars/{room_id}` | match-v1-gangwar | The gang war, masked for you (the WebSocket's polling fallback) |
| POST | `/api/match/v1/gangwars/{room_id}/progress` | match-v1-gangwar | Display-only progress (at most 2/s per seat), fanned out at once to every seat and watcher |
| POST | `/api/match/v1/gangwars/{room_id}/checkpoint` | match-v1-gangwar | A server-verified log prefix (every <= 5 s and on reconnect; at most one per 2 s) |
| POST | `/api/match/v1/gangwars/{room_id}/finish` | match-v1-gangwar | Your full log, replayed against the shared round; late, foreign or tampered logs are rejected |
| POST | `/api/match/v1/gangwars/{room_id}/forfeit` | match-v1-gangwar | Leave: you rank last (a lobby seat just leaves; the host leaving a lobby cancels it) |
| GET | `/api/match/v1/gangwars/{room_id}/ws` | match-v1-gangwar | WebSocket (documented here; an HTTP GET answers 426): live masked views of one gang war |
| GET | `/api/match/v1/cups/night` | match-v1-cups | Tonight's Match Cup Night: doors, start, your seat, your cup (JEE only unless the NEET portal flag is on) |
| POST | `/api/match/v1/cups/night/join` | match-v1-cups | Take tonight's seat (doors open 30 min before; one seat per student per night) |
| GET | `/api/match/v1/cups/night/reminder` | match-v1-cups | The 8:55 pm (T-5 min) in-app reminder for a Match Cup Night seat holder |
| POST | `/api/match/v1/cups` | match-v1-cups | Open a 4/8/16 Match cup (open lobby 40 s, private 300 s with a code); practice rivals fill empty seats |
| GET | `/api/match/v1/cups/{cup_id}` | match-v1-cups | The cup: players, bracket, your current duel (play it on /duels/{id}), prizes when finished |
| POST | `/api/match/v1/cups/{cup_id}/join` | match-v1-cups | Take a lobby seat (a private cup: send its code) |
| POST | `/api/match/v1/cups/{cup_id}/leave` | match-v1-cups | Leave: in the lobby your seat frees up; mid-cup you forfeit your live duel and your opponent goes through |
| GET | `/api/match/v1/boards/league` | match-v1-boards | This week's Match Friends League (weekly Match XP, then wins) and last week's frozen final + your prize |
| POST | `/api/match/v1/boards/league/claim` | match-v1-boards | Collect last week's top-3 prize (150 / 100 / 50 coins) once |
| GET | `/api/match/v1/boards/all-india` | match-v1-boards | Top 100 by cumulative Match XP for the exam, plus your own rank (cached 20 s) |
| GET | `/api/rf/cups/champions` | trophy | Champions |
| GET | `/api/rf/cups/reminder` | cups | Reminder |
| POST | `/api/rf/cups/reminder/{nid}/done` | cups | Reminder Done |
| GET | `/api/rf/cups/night` | cups | Night |
| POST | `/api/rf/cups/night/join` | cups | Night Join |
| POST | `/api/rf/cups/night/leave` | cups | Night Leave |
| GET | `/api/rf/cups` | cups | Mine |
| POST | `/api/rf/cups` | cups | Create |
| POST | `/api/rf/cups/watch` | cups | Watch |
| GET | `/api/rf/cups/cabinet` | cups | Cabinet |
| GET | `/api/rf/cups/{cid}` | cups | Get |
| POST | `/api/rf/cups/{cid}/join` | cups | Join |
| POST | `/api/rf/cups/{cid}/leave` | cups | Leave |
| POST | `/api/rf/cups/{cid}/start` | cups | Start |
## WebSocket shapes
- Duels (96): `/api/match/v1/duels/{id}/ws`. Server frames are `{"t": "view", "duel": <GET /duels/{id}>}`.
- Rooms and gang wars (97b): `/api/match/v1/rooms/{id}/ws` and `/api/match/v1/gangwars/{id}/ws`.
  - First frame: `{"token": "…"}` or `{"guest": "…"}`, plus `"watch": true` to spectate (RF can_watch).
  - Server frames: `{"t": "view", "room": <GET body>}` on connect and on every change.
  - Ping with `p` (answered `p`) at least every 20 s. Close codes: 4401 auth, 4404 not found / not allowed.
- Cups use no new WS: poll `GET /cups/{id}` every 2 s, and play your match on `/duels/{my_duel}` (duel WS).

## Response bodies
- **Room / gang war view** (`GET /rooms/{id}`, `GET /gangwars/{id}`, every action):
  `{room_id, kind: "room"|"gangwar", status: "lobby"|"live"|"settled"|"cancelled", code (members only), host_seat: 0, chapter_ids, level, you_seat,
   seats: [{seat, you, name, bot, label ("practice rival"|null), side ("A"|"B"|null), finished, forfeit, progress {score, tiles_left, lives, moves, elapsed_ms}|null, finish?, checkpoint? (own seat only)}],
   gangs: {A: {id, name}, B: {id, name}}|null, start_at, ends_at, server_now, config + config_hash (own seat only),
   result: null | {settled_at, seats: [{score, stars, cleared, elapsed_ms, from: "finish"|"checkpoint"|"bot"|"forfeit"|"none"}],
           places: [1-based per seat] (room) | sides: {A: {mean, cleared, seated}, B: …}, winner_side: "A"|"B"|null, reason: "mean score"|"members cleared"|"tie" (gang war),
           reward: <reward> (your own)}}`
- **Gang record:** `GET /gangwars/record/{gang_id}` → `{gang_id, w, l, t}`.
- **Reward** (solo finish `reward`, duel/room/gangwar `result.reward`, cup `reward`):
  `{paid, xp, coins, diamonds: {red|blue|emerald|gold|kohinoor: n}, zero_reason: null|"too short"|"not verified"|"daily cap"|"same rival limit"|"practice limit"|"reward hold"|"repeat clear limit"|"forfeit"|"rewards off"|"too few players",
    capped, reason, run, won, level_before, level_after, level_up, xp_total, coins_total, level_floor, next_level_xp, held_until}`
- **Cup** (`POST /cups`, `GET /cups/{id}`, join/leave):
  `{cup_id, kind: "open"|"private"|"night", status: "lobby"|"live"|"finished", size, exam, chapter_ids, level, round, champion (seat)|null, night_id,
    players: [{seat, name, bot, label, forfeit, you}], rounds: [{name, matches: [{a, b, duel_id|null, winner|null}]}],
    code (private, members only), lobby_ends_ts, next_round_ts, my_duel (your current duel id: play it on /duels/{id}), reward (your own prize), prizes {seat: coins}}`
- **Cup Night:**
  - `GET /cups/night?exam=JEE` → `{night_id, exam, phase: "before"|"doors"|"live", doors_ts, remind_ts, start_ts, time_label "9:00 pm", doors_label, content: {subject, level: 20, chapter_ids, chapters: [titles], label: "Tonight: Physics · Laws of Motion, …"}, seated, seats, cup_id|null, qa}`.
  - `POST /cups/night/join {exam}` → `{ok, night_id}`; errors are 409 `doors_closed`, `already_seated` and 404 `not_available`.
  - `GET /cups/night/reminder` → `{notice: null | {id, exam, start_ts, time_label, night_id}}`.
- **League:**
  - `GET /boards/league` → `{this_week: {week, active, empty, rows: [{name, xp, wins, rank, you, prize}], me}, last_week: {…same, frozen_ts}, prize, claimed}`.
  - `POST /boards/league/claim` → `{coins, coins_total, week}`; errors are 409 `no_prize` and `already_claimed`.
- **All India:** `GET /boards/all-india?exam=JEE` → `{exam, top: [{rank, name, xp, wins, you}] (≤ 100), me: {rank|null, xp, wins}, cached_s: 20}`.

## 97u backend gaps (report_97u.md), closed 22 Dec, $0
1. **Room join by code:** anyone holding a valid room code may join when a seat is free and the room is still in the lobby, unless a block exists either way with any seated player (host included), exactly like the duel code rule. Invites still go to the inbox.
   - Room view adds `invites: [{name, status: "pending"|"joined"|"declined"}]` (display names only).
   - New `POST /rooms/{id}/decline` (invitee) → `{ok}`, and the host sees `declined`.
2. **Gang War discovery:** on create, a Match inbox entry is written for every member of both gangs except the creator and blocked pairs: `{inbox_id, kind: "gangwar", room_id, from_name, gangs, chapter_ids, created_at, expires_at, status}` (read with `GET /duels/inbox`).
   - `GET /gangwars/open?gang_id=` (members only, else 403 `not_in_gang`) → `{wars: [{room_id, status: "open"|"starting", gangs, your_side, chapter_ids, level, seated: {A, B}, you_seated, start_at}], server_now}`.
3. **Choosing your gang:**
   - `POST /gangwars` body adds `my_gang_id`; a gang you are not in gets 403 `not_in_gang`.
   - `GET /gangwars/my-gangs` → `{gangs: [{id, name, members}]}` (rf_gangs read only, sorted by name).
   - Joining a war checks all your gangs (no unsorted gang_of).
4. **Cup discovery:**
   - `GET /cups/open?size=4|8|16` → `{cups: [{cup_id, size, exam, chapter_ids, level, players, host, lobby_ends_ts, you_in}], server_now}` (public lobbies with a free seat).
   - `POST /cups/join-code {code}` → the cup view (private cup by code alone); an unknown code gets 404.
5. **Server time:** `server_now` (epoch seconds) is now in the cup view and in `GET /cups/night`. Room, gang war and duel views already carry an ISO `server_now`.
- Tests: test_match_phase97b.py 7 passed (+ code join by a non-invitee, blocked code join both ways, invites without uids, decline, gangwar inbox for both gangs minus a blocked pair, open wars, my_gang_id validation, my-gangs); test_match_phase97c.py 9 passed (+ open cups, size filter, join-code, server_now). Match suite 115 passed.

## 97v (root, iteration 100 follow-ups), 22 Dec, $0
- **Match test rule:** `boards.is_test_player(uid)` = RF `is_test` OR guest id/display name starting "tscheck". Used only for Match board rows (match_exam_xp, match_week_stats) and the All India viewer. RF's rule is unchanged. Back-fill `boards.backfill_test_players(db)`. Test: test_tscheck_guests_are_test_players_on_match_boards_only.
- **Preview cleanup** (`phase97/cleanup_97_testers.py`): 381 tscheck-p96*/p97* guests. Deleted match_payouts 84, match_reward_days 77, match_week_stats 77, match_exam_xp 77, match_reward_runs 36, rf_awards match:* 84, match_duel_inbox 6, rf_notices (kind match_cup_night) 2, match_duels 17, match_rooms 3, match_cups 3, rf_friends 2, rf_gangs 2, match_cup_nights 1, rf_profiles 370 (none of these guests had any RF awards of their own). Nothing kept was mixed with a real player. Back-fill then marked 1 + 1 rows (a tscheck-p95 guest).
- **Trophy tab:** RF endpoints for test-4 take about 75–80 ms cold, warm and after a Match game (/players/me about 160 ms); see `phase97/time_trophy_97.py`. The Match night_tick takes p50 0.6 ms. The click is intercepted by RF's own `rf-daily-popup` Modal ("Today's Big Match", app/(tabs)/quiz.tsx), which shows on opening Rapid Fire. After EXIT, Trophy clicks in 110 ms. Not Match.
