# Phase 96b: Match live duels UI report

All smoke tests ran on the **preview** (https://witcards-jee--7dwx0gi8.preview.emergentagent.com), using the dev web build against the real backend. On the preview the backend has DEV_ROUTES=1 and the real 20 s bot wait.
- **Guests:** `tscheck-p96b-*`.
- **Portal:** turned on with the dev-only local override; the server flag was not touched.
- **Playing:** rounds were played through the dev seam `__matchAuto`, which feeds normal swipes.
- **Raw results:** `check_96b_{quick,bot,code,friends,rematch}.json`.
- **Script:** `tools/p96.mjs`.

## What was built
| Piece | File(s) | Notes |
|---|---|---|
| Duel client + live view | `src/match/state/duels.ts` | Calls every `match-v1-duels` route; the friends list is the shared Rapid Fire `/api/rf/friends`. The WebSocket sends token or guest first (plus `watch` when spectating), pings `"p"` every 20 s, and re-renders on `{"t":"view"}`. If the socket is down, it polls `GET /{id}` every 1.5 s; bot duels always poll, because the server computes the rival's progress when it is read. Server time comes from `server_now`. Error codes become plain words. `not_available` hides every duel entry. The local duel log is kept for reloads. |
| Duel mode in the game hook | `src/match/ui/game/useMatchGame.ts` (optional 5th argument `duel`) | Uses the duel's server RoundConfig, with content from the chapter packs. After every committed entry and each idle beat it calls `onEntry(log)`, and at the round's end `onEnd(log)`. A reload is rebuilt with `replayRound`. Without the `duel` argument, solo behaves exactly as before; the p95 checks below are green. |
| Own board | `src/match/ui/duel/DuelBoard.tsx` | The normal GameBoard, HudV5 and status line, memoised with stable props, so rival updates never re-render it. Progress is sent at most once per second; a merge is sent at the next allowed second. A checkpoint is sent every 5 s and right after a reload is rebuilt. The finish goes up at the round's end. |
| Rival strip | `src/match/ui/duel/OpponentStrip.tsx` | Shows name, or "Practice rival" with a "practice rival · bot" tag; score, tiles left, ♥ lives and a progress bar. Memoised on the seat's own numbers. Fits a 320 pt phone. |
| Duel screen | `app/match/duel.tsx`, `src/match/ui/duel/DuelScreen.tsx` | waiting → 3 s countdown → play → result. |
| Result | `src/match/ui/duel/DuelResult.tsx` | Only the server's settlement is used: the outcome from `winner_seat`/`reason`, and both verified scores, stars and times (with "last checkpoint" where that applies). Head-to-head shows when the rival's player id is known. Then Rematch, Share and Back to Match. |
| Entries | `src/match/ui/duel/DuelEntries.tsx`; `LevelDock.tsx` (an `extra` slot below Play); `MatchSetup.tsx` (2 lines) | Below Play: Quick Match and Challenge a friend, then the links "Join with code" and "Play a practice rival". Above the chapters: the inbox banner (Accept / Not now) and "Friends playing now" (Watch). |

The duel screen's states:
- **Waiting:** "Finding a rival…" with a 20 s ring, or "Your practice rival is on the way…". For an invite it shows the code, its expiry, Share code and Copy. Cancel is always there.
- **Countdown:** 3 s after the server's `start_at`, timed on the server clock.
- **Play:** the rival strip above your own board, with Forfeit behind a confirm.
- **After your round:** "Waiting for rival to finish…", or "Time's up. Waiting for the result…".
- **End:** the result, or a polite note if the duel expired or was cancelled.
- **Watching** (`watch=1`): read-only strips for both seats, then the final result.

## Smoke results (preview, real backend)
| Journey | Result |
|---|---|
| JRN-9601 Quick Match pair (A at 390 pt, B at 320 pt) | Same duel id, so the same RoundConfig. Countdown, then both boards. |
| JRN-9604 live strips | Each saw the other's score, tiles left and lives. A saw B's swipes about 2.1 s after B started swiping; that includes B's own moves and the 1 s progress pacing, so it is not pure push delay. |
| JRN-9605 result | A: "You lose" (higher score), 107 vs 126. B: "You win!", 126 vs 107. |
| JRN-9602 bot | The practice rival joined about 24 s after the tap (the 20 s rule plus page time). Its strip score rose 0 → 60 at a believable pace. Result: "You win!", 161 vs 120. |
| JRN-9603 invite by code | The code was shared and B joined with it, putting both players in the same duel. A wrong code got "That code has expired or doesn't exist." |
| JRN-9603 friend + inbox | Friend invite, then the friend's inbox banner, then Accept, then both play. |
| JRN-9612 one friends list | Friends added through the shared Rapid Fire API appear in Match's Challenge sheet. |
| JRN-9606 reload | Moves were 4 before the reload and 4 after it, with no countdown. |
| JRN-9607 forfeit | Confirm dialog, then "You forfeited" for one player and "You win! Your rival forfeited." for the other, straight away. |
| JRN-9610 watch | A friend saw "Friends playing now", opened Watch, and saw both strips live (read-only, no board), then the final result. |
| JRN-9611 rematch (bot) | Rematch started a fresh duel (new id) with the rival at once. |

**Dropped frames:** 0 over 30 swipes on A while B's updates were streaming in. This was measured on the **dev** build with requestAnimationFrame gaps; the requirement asks for production web. An earlier run, while the 30-second text reads were slowing the test, measured 4.

**Not tested in the smoke** (the code path exists): `watch_full` (needs 100 watchers), `not_available` (the preview has DEV_ROUTES on), `cannot_invite` and `too_late`. The server answers for `cannot_invite` and `bad_code` were checked with curl.

## Regressions
- **Type check / lint:** `tsc --noEmit` 0 errors; ESLint on `src/match` and `app/match` 0 errors.
- **Match engine tests:** `node scripts/match-test.mjs` gave **ALL PASS** (golden v0–v4, rules v1/v1.0.1, multi; 1,000 fixture games with 0 replay mismatches).
- **Phase 95 solo checks** (`p95b.mjs`, dev build, real backend):
  - rounds: JRN-9501/9502/9506/9507 all verified.
  - resume: JRN-9508 verified, and abandon works.
  - regress: JRN-9512 for JEE and NEET, 0 page errors.

## Backend gaps (not fixed; for the backend owner)
1. **No player id in the duel view's seats, or in inbox invites.** `GET /h2h?pid=` needs the rival's public id. The UI can only show head-to-head when it already knows the pid: the inviter, who picked a friend. A Quick Match pair, the invitee coming from the inbox, and code joins show no head-to-head. Fix: add `pid` to each human seat in `view()` and `from_pid` to the inbox invite.
2. **No immediate-bot route.** "Play a practice rival" can only call quick-match, so it waits the 20 s and might pair with a waiting human. Fix: add an optional `rival: true` flag to quick-match.
3. **`start_at` is stamped at the join, with no lead time.** The UI adds a fixed 3 s countdown after `start_at`, on the server clock, so both phones start together. That uses about 3 s of the ends_at margin; the integrity rule ("summed time ≤ wall clock + 2 s") is unaffected.

## Cleanup
- All 10 smoke duels for `tscheck-p96b-*` guests were deleted, plus 1 inbox entry; none are left.
- The friend links between the throwaway guests `tscheck-p96b-xf1/xf2/xf3` (made through the Rapid Fire friends API) were left in place.
- No export was made, and `/app` was not used for caches.

## Shots (`shots/`, WebP, 7–28 KB each)
`duel_waiting_finding`, `duel_waiting_rival`, `duel_countdown`, `duel_play_strip_390`, `duel_play_strip_320`, `duel_play_rival`, `duel_waiting_for_rival`, `duel_result_win_lose`, `duel_result_320`, `duel_result_rival`, `duel_result_h2h`, `duel_result_forfeit_win`, `duel_forfeit_confirm`, `duel_challenge_sheet`, `duel_challenge_friends`, `duel_invite_code`, `duel_inbox_banner`, `duel_watch_live`, `duel_watch_result`, `duel_rematch_started`.

## Follow-up: the backend closed the 3 gaps
- **Countdown:** the client's extra 3 s is gone. The countdown runs to the server's `start_at` (join + 3 s), corrected with `server_now`. The board takes no input before then, and the round clock (`running` = playing && !hold) starts only at `start_at`.
  - Both browsers' countdowns ended **96 ms apart** (the target was ≤ 300 ms).
- **Head-to-head:** comes from `GET /duels/{id}/h2h` for every pairing path, and a 409 `no_opponent` is handled quietly.
  - **Quick pair:** A showed "Head-to-head vs Player: 1 won · 0 lost · 0 tied" and B "0 won · 1 lost".
  - **Code join, both sides:** E (who forfeited) showed "0 won · 1 lost" and D "1 won · 0 lost".
  - **Bot:** "Your record vs practice rival: 1 won · 0 lost · 0 tied".
  - The client no longer uses `/h2h?pid=` or passes `pid` around.
- **Practice rival:** sends `quick-match` with `rival: true`. It went from the tap to the countdown in **344 ms**, the finding screen never appeared, and the board showed about 1 s after the tap. Plain Quick Match is unchanged.
- **Checks:** tsc 0, ESLint 0 (`src/match`, `app/match`), and match-test **ALL PASS**.
- **Quick pair:** the result was 145 vs 132, the higher score winning on both sides.
- **Reload mid-duel:** 8 moves before and after, with no countdown.
- **Dropped frames:** 6 over 30 swipes on the dev build. That run had three browsers and two scripts going at once, against 0 in the earlier, quieter run. The production web build has not been measured.
- **Cleanup:** the smoke duels were deleted.
- **Files:** `src/match/api/duels.ts` (DuelH2H, QuickIn, COUNTDOWN_LEAD_S), `src/match/state/duels.ts`, `src/match/ui/duel/{DuelScreen,DuelResult,DuelEntries}.tsx`.

## Follow-up: progress pacing (strip delay)
- DuelBoard: progress snapshots now use a leading+trailing throttle. A change the rival's strip shows (merge, score, tiles left, lives) is sent at once if the window has passed, otherwise at the end of the window with the latest state. Moves/time only are still sent about 1/s. A 429 drops that snapshot and arms the trailing send. Round end goes through the same throttle. No new React state, and the board and strip memoisation are unchanged.
- Window is 530 ms, not 500. At exactly 500, 13 of 375 posts got 429 (too_fast) because network jitter landed sends inside the server's 0.5 s, and each one held the strip back about 0.5 s (p95 628 ms). At 530: 0 of 269 posts got 429, and no two sends were closer than 520 ms.
- Preview, 2 browsers, tscheck-p96c guests, 6 duels (all deleted). Delay = A's strip change minus B's own HUD showing the move. 24 samples: p50 70 ms, p95 320 ms, max 576 ms. B's send to A's strip: p50 98 ms, p95 113 ms. Data: check_96b_latency.json; tool: tools/p96lat.mjs.
