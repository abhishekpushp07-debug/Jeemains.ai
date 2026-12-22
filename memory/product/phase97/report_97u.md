# Phase 97 UI report: Match rewards and group play (frontend only)

## What was built
- **Reward display (REQ-9709).** `src/match/ui/reward/RewardLine.tsx` reads only the server's `reward` object. It shows "+N XP · +N coins", a diamond chip, the "Level up! Level N" pop, and the zero reason in plain words (all 10 reasons; daily cap reads "Daily Match limit reached — come back tomorrow"). It appears on:
  - solo results (`reward` from finish, including the 422 body's `reward`)
  - duel results (`result.reward`), with a note on cup matches that they pay through the cup prize
  - room and gang war results (`result.reward`)
  - the cup end card (`reward`)
  - the league claim
- **Rival finished.** OpponentStrip shows a "Rival finished" pill while you keep playing. On a 320 pt screen it sits under the name.
- **Rooms** (`/match/room?kind=room`). Entry is "Play with friends" in the setup dock. The flow:
  - Create a room, or join with its code.
  - The lobby has 5 seats, the share and copy code, and an invite sheet for the shared friends list. Each friend row shows its own state, including "Can't invite this player".
  - The host can add practice rivals and taps Start when 3–5 seats are filled.
  - The countdown runs to `start_at` on the server clock.
  - During play the board is the duel board (memoised, same 530 ms throttle) and posts to `/rooms/{id}/*`. Above it sits StripRow: full strips, or a scrollable chip row on narrow phones or with 3+ rivals, with a toggle.
  - Results show places, shared places as "=2", each seat's verified score, stars and time, and the reward.
  - Room invites appear in the existing inbox banner (kind "room").
- **Gang War** (`/match/gangwar`, then `/match/room?kind=gangwar`).
  - The setup screen lists your shared Rapid Fire gangs with their Match record. You find a rival gang by name or code and challenge it, or join your gang's war with its war ID.
  - The lobby shows sides A and B (up to 5 a side), and the challenger taps Start.
  - During play, two side bars show the live mean score and members.
  - Results show the winner, the reason, both sides' mean and cleared counts, the Match gang record and the reward.
- **Cups** (`/match/cups`).
  - The Cup Night card shows 9:00 pm IST, doors from 8:30 pm, Join tonight, seated / closed states and the reminder. Tonight's subject and chapters are shown only when the server sends `content`. The card hides on not_available, which covers NEET.
  - You can open a 4, 8 or 16 cup or a private cup, or join by pasting the invite.
  - The cup view polls every 2 s. It shows the lobby countdown and the bracket (one column per round, sideways scroll), with live / done / waiting states, the 10 s break and practice rivals.
  - Each match auto-opens on the duel screen with `&cup=`, which returns to the bracket.
  - "Leave cup" sits behind a confirm and is hidden once you are knocked out.
  - The end cards are champion, runner-up and out, with the prize.
- **Boards** (`/match/boards`).
  - Match League tab: rows, an empty state under 3 active players, and the claim button ("Claim N coins", then "Already claimed").
  - Match All India tab: the top 100 and a pinned "You: #N" row.

## Files
- **New:**
  - `app/match/{room,gangwar,cups,boards}.tsx`
  - `src/match/api/group.ts`
  - `src/match/state/group.ts`
  - `src/match/ui/reward/RewardLine.tsx`
  - `src/match/ui/group/{GroupEntries,RoomScreen,RoomLobby,RoomResult,StripRow,GangWarScreen,CupsScreen,CupBracket,CupNight,BoardsScreen}.tsx`
- **Changed:**
  - `src/match/api/duels.ts`: Reward in result, cup kind, room inbox fields.
  - `src/match/state/duels.ts`: `req` exported.
  - `src/match/state/api.ts`: ApiError carries the body; `Finished2.reward`.
  - `src/match/ui/game/useMatchGame.ts`: `Result.reward` from the server only.
  - `src/match/ui/game/Results.tsx`
  - `src/match/ui/duel/{DuelBoard,DuelResult,DuelScreen,OpponentStrip,DuelEntries}.tsx`: DuelBoard `kind` prop; DuelScreen `cup` param.
  - `src/match/ui/setup/MatchSetup.tsx`: GroupDock.
- **Tools:** `tools/p97.mjs` (smoke), `tools/clean97.py` (cleanup), `tools/runcheck.mjs` (runs a named check).

## Verification (preview, tscheck-p97u-* guests, all created data deleted)
- tsc clean, ESLint clean (`src/match`, `app/match`), `match-test.mjs` ALL PASS.
- **Room** of 3 humans + 1 rival (`check_97u_room.json`):
  - Invites sent ("Invited"). The blocked invite showed "Can't invite this player".
  - Both friends joined from the inbox banner.
  - The 320 pt phone showed a chip row with a toggle.
  - Results: places 1–4. Host 1st, paid "+635 XP · +96 coins" with Level up 3. The others got "+160 XP" with Level up 2.
- **Gang war** 2 v 2 with throwaway gangs (`check_97u_war.json`):
  - "Your gang wins!", reason "higher mean score", sides 119 vs 100 avg. Records 1-0-0 and 0-1-0.
  - The losing side was paid +160 XP. The winner's seat got "+0 XP · Too short", because the dev auto-play cleared in 6 s.
- **Open 4-cup** with rivals (`check_97u_cup_champion.json`): won SF 136–102 and the Final 146–120, "Champion!", "+30 coins" and a red diamond. Earlier runs ended as runner-up ("No prize: cup prizes need more real players") and as out.
- **Solo:** "+40 XP" on a verified round of 20 s or more. A fast round got "+0 XP · Too short: play at least 20 s and make 6 moves to earn".
- **Practice-rival duel:** "Rival finished" appeared while still playing. Results showed "+80 XP" on the first run and "Too short" on the second.
- **Boards:** both tabs render. The league showed its empty state. All India showed the test board (0 rows) plus "You: not ranked yet".
- **Regression checks (by name):** p95-regression-core PASS. p96-quick-match-pair-strip PASS (strip p50 89 ms / p95 537 ms, 0 progress 429s).
- **Shots:** `phase97/shots/*.webp`, 26 files, about 425 KB.

## Not covered
- The league claim with a real last-week prize was not smoke-tested (it needs the QA week clock).
- The NEET night hiding was checked at the API (404 not_available), not in the UI.
- The room latency target Q-9705 was not measured.

## Backend gaps found (not fixed)
1. A room's join-by-code only seats players who were invited (`rooms/join` checks `invited`). The share code therefore helps invitees only. The room view also doesn't list pending invites, so the lobby can't show who was invited.
2. Gang War has no inbox entry or list of open wars for a gang. Members need the war ID passed to them some other way.
3. A Gang War is created from `identity.gang_of()`, which is an unsorted `find_one`. A student in several gangs can't choose which gang challenges, because WarIn has no "my gang" field.
4. Cups have no list of open cups and no way to join a private cup by code alone. Joining needs the cup_id, so the UI shares and pastes an invite containing the cup_id and the code.
5. The cup view has no `server_now`, so the lobby and break countdowns use the phone clock. Duels and rooms use the server clock.

## Follow-up 97u: backend gaps closed, UI wired in (22 Dec)
- **Rooms.**
  - "Join with code" now works for anyone holding the code.
  - The lobby lists `invites` (name with Pending / Joined / Declined). The code label reads "anyone with it can join".
  - The inbox "Not now" calls POST /rooms/{id}/decline.
- **Gang War.**
  - "Pick your gang" reads GET /gangwars/my-gangs, and a challenge is sent with `my_gang_id`.
  - "Open wars" for the picked gang reads GET /gangwars/open (polled every 5 s), with "You're seated" / "Join".
  - The inbox banner handles kind "gangwar" and joins with the war's room_id.
  - The war-ID share, copy and paste are removed.
- **Cups.**
  - "Open cups" reads GET /cups/open?size= (4 / 8 / 16 tabs, polled every 3 s), with "Join" / "You're in".
  - "Join private cup" takes the 6-character code alone (POST /cups/join-code).
  - The cup_id+code invite paste is removed. The share text now carries only the code, or points to Open cups.
- **Server time.** The cup lobby, the break, the open-cup "starts in" and the Cup Night countdown ("Doors open in…" / "Starts in…") use `server_now` (epoch seconds), through `skewOf()` in `state/group.ts`.
- **Duel progress fix, found by re-running p96-quick-match-pair-strip.** The check now saw 4–5 progress 429s on B's seat.
  - Cause: the check posts progress as B through the API while B's own UI is still live. B's 2 s idle beats (time only) went through the about-1/s path and landed within 0.5 s of the check's posts.
  - Fix in DuelBoard:
    - An idle beat with only the time changed sends nothing. A swipe that changes only the move count still sends at about 1/s. Strip changes still send at once or at the 530 ms mark.
    - A 429 re-arms the trailing send once, not in a loop.
  - Results: 9 of 10 runs since the fix had 0 429s. One run still had 2, because the check's own posts on B's seat can still overlap the UI's sends.

### Files (follow-up)
- `src/match/api/group.ts`: `invites`, OpenWar, OpenCup, `server_now`.
- `src/match/api/duels.ts`: inbox kind "gangwar", `gangs`, optional `code`.
- `src/match/state/group.ts`: `rooms.decline`, `wars.myGangs`, `wars.open`, `wars.create(my_gang_id)`, `cups.open`, `cups.joinCode`, `skewOf`.
- `src/match/ui/group/{GangWarScreen,RoomLobby,GroupEntries,CupsScreen,CupNight}.tsx`
- `src/match/ui/duel/{DuelEntries,DuelBoard}.tsx`
- `tools/p97.mjs`: new modes room2 / war2 / cup2.

### Verification (follow-up; preview, tscheck-p97u-* guests, all deleted)
- tsc clean, ESLint clean, `match-test.mjs` ALL PASS.
- **room2:** an uninvited 320 pt guest joined by code. The lobby showed 3 seats and invites "Joined" (accepted from the inbox) and "Declined" (via "Not now"). Shots: `room_code_join_320`, `room_lobby_invites`.
- **war2:** A1 has 2 gangs, picked gang A and challenged B (no ID shown). B1 got "Gang War: A vs B" in the inbox and accepted. A2 and B2 joined from Open wars, which then showed "You're seated". The lobby showed 2/5 v 2/5. Shots: `gangwar_pick_gang`, `gangwar_inbox_320`, `gangwar_open_wars`, `gangwar_lobby_2v2`.
- **cup2:**
  - A 4-cup opened by K1 was joined by K2 from the Open cups list ("Player's cup · L1 · 1 of 4 · starts in 39 s"), and both were in the same lobby, 2 of 4.
  - A private cup was joined by its code alone (same cup, 2 of 4).
  - Shots: `cups_open_list_320`, `cup_lobby_joined_320`, `cup_private_code`.
- **Checks:** p95-regression-core PASS. p96-quick-match-pair-strip PASS 3 of 3 after the fix (one earlier run had 2 429s, as above).

## Follow-up: Cup Night label (22 Dec)
- CupNight.tsx shows the server's `content.label` exactly as sent as the card's main line (headline size, no line limit). The secondary lines are "9:00 pm IST · doors from 8:30 pm", an L20 chip with seat info, and the countdown. If `content` is absent, the card falls back to the previous rendering. api/group.ts gained the optional `content.label` type.
- On the preview at 320 px, the card text equals the API label exactly. It wraps to 3 lines ("Tonight: Chemistry · / Solutions, Thermodynamics, / Equilibrium") with no overflow and no ellipsis. Shot: shots/cup_night_label_320.webp.
