# Phase 25 (pocket C) report: Trophy, Gang & Friends, Store, cups, profiles and squads in JEELIVE's look

## What changed
- **Arena tabs (REQ-620, REQ-621).** `app/(tabs)/quiz.tsx` draws every tab inside the arena world with the top strip: Home (`LobbyTab`), Trophy (`TrophyTab`), Gang (`GangTab`) and Store (`StoreTab`). Wit Cards' old Trophy, Friends and Store screens are no longer mounted there. The Store's arena theme tint (Wit Cards, REQ-511) reads the same `/shop` cache, so equipping tints the arena at once.
- **Ported from JEELIVE** (`port.py`: imports moved to `src/jl`, "JEELIVE" becomes "Wit Cards", JEE becomes the student's exam):
  - In `src/jl/rapid/`: `TrophyTab`, `Leagues`, `GangTab`, `FriendCodeBox`, `FriendFeed`, `StoreTab`, `StoreParts` and `CupShowcase`.
  - In `app/rapid/`: `vault`, `squads`, `daily-styles`, `player/[pid]`, `gang/new`, `gang/[gid]`, `cup/index`, `cup/[cid]` and `cup/night`.
  - From pockets A and B: `ChampionsWall`, `CupNight`, `CrownCelebration`, `CrownShare`, `CrownArt`, `HeadToHead`, `RushTrack` and `squadArt`. `NightReminder` now uses our `/cups/reminder`, and the app-wide reminder draws it.
- **Thin adapters** (`src/jl/api/client.ts`):
  - PUT, PATCH and DELETE pass through to our routes.
  - Store: `/shop` is drawn in JEELIVE's shape (`shopOf`, with icons and colours in `shopLook.ts`). Buy becomes `{id, rid}` (charged once). Equip and avatar go to our `/shop/equip`.
  - Match history: `/duels` rows get JEELIVE's `scores`, `won` and `tie` fields (`matchesOf`).
  - The All India board reads `/trophy/board?exam=…`.
  - Creating a cup and joining Cup Night now send the student's exam.
- **Backend: read-only additions only, so no rule or payout changes.**
  - `GET /rf/players/{pid}` adds JEELIVE's fields: `is_me`, `online`, `seen_ts`, `recent`, `trophy_list`, `diamonds`, `best_phoenix`, `cups`, and `squad` for champions. Your own profile also gets `friend_code` and `friend_count`. Another player's profile gets `relation` and `head_to_head` with `last` (REQ-622).
  - `GET /rf/players/{pid}/h2h` is new: every 1 v 1 between the two of you, newest first, last 30.
  - `GET /rf/feed` is new: friends' wins against real players, win runs of 3, 5 and 10, and cup titles from the last 7 days.
  - Tests: `tests/test_phase25.py`.
- **Squads (REQ-623).** JEELIVE's squad art for levels 1 to 4 maps one to one onto Rookie Squad, Golden Glam, Royal Sapphire and Kohinoor Legends. The ids, levels and titles are the same in both apps.
- **Wording (REQ-625).** JEELIVE's words are kept. Allowed differences:
  - The Friend Code hint drops "Players who join your match link become friends too", because our duel codes are for friends only.
  - On phones under 360 pt, the gang page's GANG WAR and Invite link buttons stack, so their lines stay whole.
- **Web smoothness.** `src/jl/scrollCalm.ts` holds the glitter rings and sparkles still while the Trophy or Store list scrolls on the web, and they run again 180 ms after scrolling stops. Phones are unchanged.

## Q-170 to Q-175
| Q | Must / Plan | Measured |
|---|---|---|
| Q-170 Look.Parity | 0 / 0 | Side-by-side shots: `shots/sbs_trophy.jpg`, `sbs_gang.jpg`, `sbs_store.jpg` (JEELIVE 340 next to Wit Cards 340 dark, 340 light and 390). Every pocket-C screen is in `shots/screens/` (19 screens × 340 and 390 × light and dark, 76 shots). Only the explained differences above remain. |
| Q-171 Mechanics.Unchanged | 0 / 0 | See "Backend suite" below. |
| Q-172 Feature.Parity | 0 / 0 | `phase23/parity.md`: **0** items left as "differs" or "missing". |
| Q-173 Speed (ms to first content, median of 10, warm, production export) | 1200 / 500 | Trophy 182 (max 195), Gang 56 (max 60), Store 50 (max 56), on the final build. |
| Q-174 Smoothness (frames over 50 ms, production export, CPU 4×, 5 runs) | ≤ 3 / 0 | See "Smoothness" below. |
| Q-175 Layout (cut or overlapping text, 390×844 and 340×720, both themes) | 0 / 0 | The automated check over 76 shots finds 0 text past the screen edge. One ellipsis was found at 340 (gang page "for friends of members") and is fixed by stacking. Light and dark shots are pixel-identical apart from motion (mean difference under 1.5 of 255 on 75 of 76; the other is a moving avatar ring). |

## Backend suite
- Run alone, 3 times in a row with `-rs`, after the last backend change (the gang rows and the `test_midnight` fix): **270 passed (709 s), 270 passed (655 s), 270 passed (730 s)**. There were 0 failures and 0 skips. This includes `test_phase25.py`, `test_phase25_night_guard.py` and `test_iter43_gang_recent.py`.
- The series before it caught one order-dependent test, `test_phase19::test_midnight`. Its random QA day could reuse decks an earlier run had drawn in another order. It now clears its own two QA days first.
- The money-like and trust rules (wallet, buy-once by rid, quest, rush and league claims, cup prizes "30 + 40 per real rival", gang limits, blocks and privacy) are untouched: the backend changes are read-only routes and fields.

## Smoothness (Q-174), production export, CPU 4×, 390×844
- The test scrolls each list 12 × 250 px and counts frames over 50 ms, in 5 runs per list (`/tmp/perf/tabs.js`).
- **Store grid: 0, 0, 0, 0, 0.**
- **Trophy Room (All India ranks, 50 rows): 3, 3, 3, 3, 3, then 3, 3, 3, 3, 2 on the final build.** The Must (≤ 3) is met. The Plan (0) is not met.
  - Before `scrollCalm` it was about 30 per run: 50 turning glitter rings repainting under the moving list.
  - The 3 left come from scrolling itself in headless Chromium's software rasteriser. With every animation on the page paused, the same scroll still drops 2 to 3 frames.

## Fixes after the first test pass (testing agent, iteration 41)
- The cup hub's subject picker reads our catalog through `subjectsOf` (it was stuck on "Loading chapters…"). Fixed by the tester.
- `go.duel` maps JEELIVE's `did` / `review` params to our duel screen's `id`. This fixes the cup's PLAY YOUR MATCH, My matches rows, the head-to-head list and the gang page "View". Fixed by the tester.
- Cup Night no longer crashes on our inbox (which has no `notices`). Fixed by the tester.
- Deep links (`/rapid/gang/{gid}`, `/rapid/cup/{cid}`) wait for the session before the first request, so there is no 401 flash (`src/jl/auth.tsx`: no user until the account has loaded).
- The squad preview shows the student's own name, avatar and frame. Our inbox has no `me`, so it uses the game profile.
- A cup match header reads "KNOCKOUT CUP · {chapter}" instead of "KNOCKOUT CUP · Friend duel · …".
- At 340 pt, gang names in My gangs and the cup lines in the profile's Trophy Cabinet wrap to 2 lines instead of being cut.
- Cup Night join refuses a night that has already been drawn, and leave says so instead of answering 200 and doing nothing. Only a moved QA clock reaches these paths; real users meet the existing "has started" rule first.
- Kept as JEELIVE does it: every new app session starts with no subject picked ("Nothing is picked until the student picks"). A screen opened straight from a link asks you to pick subjects first.
- Gang page "Last gang matches" rows (iteration 42, HIGH): our `GET /rf/gangs/{gid}` rows now also carry JEELIVE's `battle`, `subject`, `chapter` and `you_played` (read only). Rows read "WON 12–6 vs Wit Toppers", and View opens the review for members who played. Verified by the testing agent (iteration 42 retest, 4 of 4 backend and frontend checks pass). `shortSubject` writes "Physics", as JEELIVE's own helper does.
