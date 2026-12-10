# Part 1 — The new app at a glance

## 1.1 Three features, each its own world

JEELIVE's app has many tabs. **The new app has the three that this book covers:**

- **Rapid Fire**, "the Crimson Arena": a game world with its own bottom bar (Home, Trophy, Arena, Gang, Store). JEELIVE hides the app's own tab bar while it is open. Short timed cards (20 seconds each), alone, against practice rivals, against friends and gangs, in knockout cups, and in one All India round a day.
- **Rank**: one black screen of tool tiles (Rank World, Cut off, Target marks, College World, College compare, Dream college) for JEE Main, JEE Advanced, WBJEE, BITSAT and COMEDK, from official 2026 data.
- **Stories**: a row of round rings at the top of the new app's first screen, under its greeting, as on JEELIVE's Home. Each opens a full-screen story of Class 11 or Class 12 formulae or concepts (Part 9).

How the new app opens, its sign-in screen and its own home are the new team's to design, in the same style (Part 7). JEELIVE's sign-in screen is shown in picture 1 because it holds the guest's way into Rapid Fire ("entry-quiz"), which the new app keeps.

[[shots: g01_entry | JEELIVE's sign-in screen: phone, PIN, and the guest's way straight into Rapid Fire without signing in ; g02_lobby | The arena (Rapid Fire's lobby) for a guest: top strip, the PCM stage, Quick Play, three mode tiles, All India Rapid, the arena bar]]

## 1.2 Every Rapid Fire screen

JEELIVE's routes (file-based, expo-router). The new app may name them its own way; it needs every screen.

| JEELIVE's route | File | What it is |
| --- | --- | --- |
| `/rapid` | `app/(tabs)/rapid.tsx` | The Crimson Arena with its bar: the tabs **Arena** (the lobby, `src/rapid/LobbyTab.tsx`), **Trophy** (Ranks, Rewards, My matches, `TrophyTab.tsx`), **Gang** (gangs and friends, `GangTab.tsx`), **Store** (avatars, entry effects, frames, arenas, power-ups, `StoreTab.tsx`). **Home** leaves the arena (JEELIVE: to the app's home; a guest sees **Sign in** there) |
| `/rapid/session` | `app/rapid/session.tsx` | Solo Sprint, Weak Topic Sprint and the missed-cards round: the cards one by one, the result |
| `/rapid/duel` | `app/rapid/duel.tsx` | Every live match: Quick Match, Practice Rival, a friend's challenge, a room's or a cup's round. Entry show, live race, result |
| `/rapid/challenge` | `app/rapid/challenge.tsx` | Play Friends: a WhatsApp link, one gang, or up to 4 friends |
| `/rapid/room/[cid]` | `app/rapid/room/[cid].tsx` | A Match Room waiting for its players (Part 2.5) |
| `/rapid/watch/[did]` | `app/rapid/watch/[did].tsx` | Watching a friend's or a cup's match: scores, streaks, progress, never the cards |
| `/rapid/cup` | `app/rapid/cup/index.tsx` | Knockout Cup: open a cup (4, 8 or 16 players), join by code, your cups |
| `/rapid/cup/[cid]` | `app/rapid/cup/[cid].tsx` | One cup: the bracket, the rounds, the crown |
| `/rapid/cup/night` | `app/rapid/cup/night.tsx` | Cup Night: one cup night every day for everybody |
| `/rapid/daily` | `app/rapid/daily.tsx` | All India Rapid: the server deals one card at a time and keeps the clock |
| `/rapid/daily-styles` | `app/rapid/daily-styles.tsx` | The five scenes of the All India Rapid card, to pick one |
| `/rapid/gang/new` | `app/rapid/gang/new.tsx` | Start a gang (name, emblem, friends), or edit one you lead |
| `/rapid/gang/[gid]` | `app/rapid/gang/[gid].tsx` | One gang: members, online, Gang War, challenge the gang |
| `/rapid/player/[pid]` | `app/rapid/player/[pid].tsx` | A player's profile (yours or another's): level, title, crown, head-to-head |
| `/rapid/squads` | `app/rapid/squads.tsx` | Cheer Squads: the dancers who cheer for a champion |
| `/rapid/vault` | `app/rapid/vault.tsx` | Diamond Vault: every diamond won with a Phoenix streak |

Sheets over the lobby (no route of their own): the chapter picker ("Battleground", `ScopeSheet.tsx`), Revision cards / Weak cards (`WeakSheet.tsx`), the All India pop-up on opening (`DailyPopup.tsx`: ENTER goes to the cards, EXIT stays on the lobby), settings (the gear: card sounds and game sounds, `SoundSettings.tsx`), a guest's door to what needs an account (`GuestDoor.tsx`).

[[shots: g03_lobby_middle | The lobby, lower: the All India Rapid card and the Knockout Cup tile ; g04_lobby_bottom | The lobby, bottom: gang and friends strip, the Diamond Vault strip, "Practice, not exam marks."]]

## 1.3 Every Rank screen

One route, `/rank` (`app/(tabs)/rank.tsx`), "one text-only screen on pure black". JEELIVE opens a tool directly with `/rank?tool=<key>&exam=<exam>` (from a story or a link). The tiles (`src/rank/ToolGrid.tsx`), two by three:

| Tile (as written) | Under it | `tool` key | What it does | Exams |
| --- | --- | --- | --- | --- |
| RANK WORLD | marks se rank | `rank` | Marks (or percentile) → expected rank and percentile | JEE Main (all three paper types side by side), COMEDK, JEE Advanced, WBJEE |
| CUT OFF | college / branch | `cutoff` | One college → all its branches; or one branch → its 100 most wanted college-branches; every round's 2026 cut-off | JEE Main, BITSAT, COMEDK, JEE Advanced, WBJEE |
| TARGET MARKS | college ke liye | `target` | A college → how many marks each branch's 2026 closing rank needed | JEE Main (per paper type and round), COMEDK (range of the 3 analyses), BITSAT, JEE Advanced |
| COLLEGE WORLD | colleges + cutoffs | `college` | Details + score → college-branches in reach, Safe / Likely / Borderline, and "bas thoda sa door" | JEE Main, BITSAT, COMEDK, JEE Advanced, WBJEE |
| COLLEGE COMPARE | side by side | `compare` | 2–3 colleges side by side, and "Meri shortlist" | JEE Main, COMEDK, BITS |
| DREAM COLLEGE | kitne marks door | `dream` | Up to 5 dream colleges per exam, and how far the student's mock scores are | the student's exam |

Inside them: the percentile chart (99.9 to 80, `PercentileChart.tsx`), the round ladder (`Rounds.tsx`), the college sheet (`CollegeSheet.tsx`), the seat list with 25 a page (`SeatList.tsx`), the shortlist (`ShortlistSheet.tsx`), the PDF and WhatsApp buttons (`PdfButton.tsx`), the Rank Card picture to share (`share.ts`). Part 3 has the rules.

Above the tiles, "Add details" keeps the student's marks, percentile, rank and category on the phone so that every tool starts filled in. In the pictures the bar at the bottom (HOME, RANK, QUIZ, MY TESTS, MISSION) is **JEELIVE's own app bar**; the new app has its own bar with its three features.

## 1.4 Rapid Fire in a browser

JEELIVE also serves Rapid Fire alone as a web build of the same code, at `/api/arena` on its server (`backend/arena_web.py`, `src/arenaMode.ts`, `src/arenaGate.tsx`). A friend who opens a match link without the app plays there. The new app may do the same with its own web build. The rules are the same; `GetTheApp.tsx` holds the browser's "get the app" texts.
