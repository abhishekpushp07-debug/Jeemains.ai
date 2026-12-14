# Phase 37a — Every feature works without signing in

Owner: "For using any of the features, signing in must not be required. They can just download and use."

## REQ-861 Audit (written before any code change)

Guests already have one player id, `g:<guest id>`, sent as the `X-Guest-Id` header. It is resolved by
`features/rapid/router.player()`. A signed-in player is `a:<account id>`.

### Backend gates

| # | Feature | File | Current behaviour for a guest | Fix |
|---|---|---|---|---|
| B1 | Friends: list, feed, my Friend Code, preview a code, add by code, remove, block / unblock | `features/duels/social.py` (`account_uid`, used by 10 routes) | 401 "Save your progress first: sign in to play with friends." | `account_uid` accepts any player, so guests pass. Guests get a Friend Code like accounts. |
| B2 | Badla (revenge list), notices inbox | `social.py` `/badla`; `rooms.py` `/inbox` | 401 | Same fix as B1. |
| B3 | Match rooms / challenges: create, open, accept, decline, start, cancel | `features/duels/rooms.py` (`account_uid` ×7) | 401 | Same fix as B1. The friend-only rules stay as they are for everyone. |
| B4 | Code duels: create an invite code, join by code | `features/duels/duels.py` `create` (mode invite), `join` | 401 | Remove the account check. Friend-only rules unchanged. |
| B5 | Gangs and gang wars: mine, create, search, detail, join, edit, new link, close, add / remove members, leave, report | `features/duels/gangs.py` (`account_uid` ×13) | 401 | Same fix as B1. |
| B6 | Friends Cup (private) | `features/cups/cups.py` create (`account_uid` when kind ≠ open) | 401 (Open Cup already works) | Same fix as B1. Cup Night and the All India run already work for guests. |
| B7 | Profile Friend Code | `features/store/store.py` `/profile` (`friend_code` only for `a:`) | `null` | A guest gets its own Friend Code too. |
| B8 | Guest's public name | `social.py` `name_of` | "Guest 4F2K" | "Guest · 4F2K" (REQ-871). A set display name still wins, and it goes through the same Phase 16 name filter as accounts (REQ-872, already shared). |
| B9 | Story Streak server state | `features/witcards/streak.py` `/witcards/streak/me` | 401 "Session ended" | Works already: a guest's streak is counted on the device (34h design) and merged on sign-up. No change. |
| B10 | Wit Cards favourites / marks server copy | `features/witcards/importer.py` `/me/favourites`, `/me/marks` | 401 | Works already: guests keep these on the device, and they are merged on sign-up. No change. |
| — | Rapid Fire solo, revision, weak topics, rival, Quick Match, Open Cup, Cup Night, All India, store, vault, trophies, Rank tools / details / Dream / PDF / share, Colleges Dream / Compare, Stories seen, Battles history | `rapid`, `daily`, `cups`, `store`, `trophy`, `rank`, `colleges`, `stories` routers | Work already (`player()` accepts guests) | Checked only. Each one gets a fresh-guest test. |
| K | Restore on a new phone, change PIN, reset PIN | `features/accounts/router.py` | Account-only | **Stays gated** (REQ-875). |

### Frontend gates

| # | Feature | File | Current behaviour for a guest | Fix |
|---|---|---|---|---|
| F1 | Friends / gangs / challenges / Badla / notices data | `src/jl/guestMode.ts` `studentId()` (used by `src/jl/rapid/social.ts`) | Returns `undefined` for a guest, so nothing is fetched | Return the player id for guests too. |
| F2 | Arena "Play Friends" tile and door | `src/jl/rapid/LobbyTab.tsx` | Sub "Sign in karke"; opens the `StudentsOnly` sign-in door; the friends rows are hidden | Show the same tile and rows as for students. |
| F3 | Arena Gang tab | `src/jl/rapid/GangTab.tsx` | `StudentsOnly` sign-in door | Show the real Gang & Friends tab. |
| F4 | Trophy boards | `src/jl/rapid/TrophyTab.tsx`, `src/trophy/Boards.tsx` (+ `TrophyRoom.tsx`) | Only All India; Friends League and Gang War hidden | Show all three boards. |
| F5 | Cups: Friends Cup choice | `app/rapid/cup/index.tsx` | The Open / Friends segment is hidden | Show it. |
| F6 | Player card: send my Friend Code, add / unblock, remove or block | `app/rapid/player/[pid].tsx` | Hidden | Show them. |
| F7 | Match room | `app/rapid/room.tsx` | Guest note instead of joining | Same as students. |
| F8 | Join a gang by link | `app/rapid/join-gang.tsx` | "Sign in" block | Join as a guest. |
| F9 | Friends page | `src/duel/FriendsPage.tsx` | `friends-guest` sign-in page | The real friends page. |
| F10 | Friend challenge banner | `src/duel/ChallengeBanner.tsx` | Hidden (account only) | Shown for guests too. |
| F11 | Guest door copy | `src/jl/rapid/GuestDoor.tsx` | "Friends, gangs aur apna naam sign in karke milte hain" | No longer shown anywhere (F2/F3). |
| P | After-game sign-in prompt | `src/account/SaveProgressPrompt.tsx`, `app/rapid/duel.tsx` | Shown | **Left alone** (REQ-878, replaced in 37b). |

### Merge (REQ-873/874)
The exactly-once claim already exists (`guest_merges` unique `guest_id`; a second merge adds nothing). Existing
mergers: exam, favourites/marks, Stories seen, Rank details, Dreams, Colleges Dream, rewards (xp, coins, diamonds,
counters, badges, streak), sprints, Story streak, Quick Matches.

New mergers for what guests can now own:
- **Friends:** both directions; skip self and anyone the account already has; blocks too.
- **Gang membership:** if the account is in no gang, take the guest's seat (and leadership). If it is already in one,
  leave the guest's gang quietly (the account's gang wins).
- **Store items and look:** owned items are added to the account's; equipped items fill only empty slots on the account.
- **Trophies / cups:** cups won and real cups are added up; best values take the max.
- **Leaderboards:** All India `exam_stats` XP / wins are added up; week stats and day stats are re-keyed or added.
- **Cup and room entries:** cups, Cup Night seats, the All India daily runs (conflict keeps the account's), challenges
  and notices.

### Safety (REQ-877/879)
- Accounts and guests share the same limits: wrong Friend Codes (10 per 10 min, already per player), plus new per-player
  caps on friend adds, room joins and gang joins / invites.
- Bulk guests from one IP are capped per IP.
- Reads stay scoped to the caller's own uid, so one guest can't read another guest's private data.

## What was done
- **Backend**
  - `account_uid` (social.py) now accepts any player, which removes B1–B6 in one place.
  - The code-duel create / join checks are removed (B4), and guests get a Friend Code (B7).
  - The handle is now "Guest · XXXX" (`name_of` and the trophy fallback).
  - `social_cap` in social.py: 40 friend adds / room joins / gang joins + invites per player per 15 min, the same for
    everyone, plus 150 per IP for guests. It reuses the `auth_limits` window. Over the budget, the answer is 429
    "Too many requests. Try again in a few minutes."
  - New mergers in `features/accounts/guest_social.py`: friends + blocks, gang seat, profile extras (All India stats,
    store items / look, cups won, freezes, spent diamonds, paid refs) and records (cups, rooms, notices, Cup Night
    seats, All India runs, week / day stats, awards). They are registered in the same exactly-once merge.
- **Frontend:** F1–F10 are opened. `studentId` returns guests too; the sign-in doors and "Sign in karke" copy are
  removed from Arena, Gang, Trophy, Cups, the player card, join-gang, the Friends page and the challenge banner.
  Nothing else in the UI changed.
- **Kept:** sign-in (restore on a new phone), change PIN and reset PIN stay account-only. The after-game prompt
  (`SaveProgressPrompt` / `GuestNudge`) is untouched, for 37b.
- **Old tests:** 8 asserts that expected 401 for guests now expect the open behaviour (phase 15, 15_public, 16,
  16_review, 23, 23_public_api, 25). One case: a guest who is not a friend of the gang now gets the friends rule
  (403), the same as an account stranger.
- **36c note (a):** the sheet's grab strip is now 25 pt tall. A swipe down closes both sheets with real touch events
  (CDP touch) and with a pointer drag.

## Results
- **`tests/test_phase37a.py`:** 11 tests, run twice, all passing (11/11 and 11/11). They cover:
  - gates removed (friends, feed, Badla, inbox, gangs, code duels, rooms, Friends Cup);
  - the guest handle "Guest · XXXX", and display names through the same filter;
  - change PIN still 401 for a guest;
  - isolation with two or three guest ids (lists, rank details, a room you weren't invited to, the inbox);
  - every new merge type, parametrized ×2: after the merge a retry returns `merged: false` and coins / stats / items
    are unchanged;
  - a gang conflict keeps the account's gang;
  - the per-player cap (the 41st call → 429) and the per-IP guest cap (the 151st → 429).
- **Full backend suite:** 372 / 372 passed, run alone. `/api/openapi.json` 200.
  - The run before it had 2 failures. One was a phase-18 assert that still expected the old guest 401 for a Friends
    Cup, now updated to 400 "Pick friends or a gang for your cup." The other was `test_quick_pairing_scope`, a known
    pairing-queue timing flake that passed 3/3 alone.
- **UI check:** a fresh guest on web sees no sign-in copy in the Arena. The Gang tab shows the real friends list, the
  Trophy tab all 3 boards, and Cups the Open / Friends choice. Shots are in `shots/guest_*.jpg`.
- Nothing committed.
