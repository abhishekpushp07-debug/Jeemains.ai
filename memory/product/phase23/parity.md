# Phase 23: Rapid Fire parity list (REQ-560)

Rule: "Rapid Fire = JEELIVE's look exactly". Pocket A is Phase 23: the arena world, art, top strip, arena bar, and the arena Home with its sheets.
Pocket B is Phase 24: the play screens. Pocket C is Phase 25: Trophy, Gang, Store, cups, profiles and squads.

Each line gives the reference file, its status in Wit Cards, and the pocket that owns it.
- **same**: ported from JEELIVE's own code (in `frontend/src/jl/`), with only these changes: data adapters onto our /api/rf, "Wit Cards" wording, and NEET.
- **differs → pocket B/C**: it already follows JEELIVE's rules but still has our look. That pocket restyles it.
- **missing → pocket B/C**: not built yet. That pocket builds it.

Q-151 result: **0** items marked missing without an owner pocket.

## World, tokens, art (pocket A): all same
- `src/theme` arena tokens (Blood Red Arena, gems, fx, glitter colours, rapidColors): same, in `src/jl/theme.ts`. There is one fixed look in both app themes. Biology has its own subject colour (#34D399) for NEET.
- Fonts Figtree 400–800 and RobotoMono 400/700: same. They are loaded in the root layout and used inside Rapid Fire only.
- `Art.tsx` (GameIcon, winged PhoenixDiamond, Emblem, Alive, Gem, topGem), `juice.tsx`, `Glitter.tsx`, `arena.tsx` (ArenaBg, Panel, RaisedButton, Ribbon, Badge, GoldTitle, SectionTitle), `ui.tsx`, `parts.tsx`, `components/ui.tsx`, `Glyph.tsx`, `Entry.tsx`, `game.tsx`, `motion.tsx`, `analysis/smooth.ts`, `useCached.ts`, `resourceCache.ts`: same.
- `assets/arena`: the small icons, gems, wings and emblems (37 files, 680 KB) are bundled, as JEELIVE does. Same.
- The big scenes (22 files: backdrops, trophy, silhouettes and scene art) are served lazily from `GET /api/rf/art/arena/{name}`, cached for a year. Allowed difference (REQ-566).
- Avatars: 16 are JEELIVE's originals again. Two copied characters were replaced in the same 3D style: Kung-Fu Panda became "Owl Scholar" (av_owl) and the Einstein look-alike became "Professor Nova" (av_nova). They are bundled (344 KB) and also served from `static/avatars` for our other screens. Allowed difference (REQ-567).
- NEET "PHY CHEM BIO" tile: new art in the same style, with the atom, the flask, and DNA in place of π (`assets/images/pcb-tile.webp`). Same style.
- JEELIVE's squad art (`backend/static/squad/squad1_*` to `squad4_*`) maps one to one onto our four squad levels: 1 Rookie Squad, 2 Golden Glam, 3 Royal Sapphire, 4 Kohinoor Legends. The ids, levels and titles are the same in both apps. It is used by every cheer squad, the Cheer Squads page and shop banner, the profile showcase and the Champions Wall cheer (`src/jl/rapid/squadArt.ts`). Same (Phase 25, REQ-623).

## Arena chrome (pocket A): same
- `TopStrip.tsx`: same. Avatar with level badge (opens your profile), name and XP bar, settings, red gem count (opens the Vault), coins pill (opens the Store). It shows on every arena tab (Home, Trophy, Gang, Store), as JEELIVE does (Phase 25, REQ-621).
- `SoundSettings.tsx`: same. "Game sounds" is our single sound switch (`witcards.sound`, REQ-277). "Card sounds" covers the All India scenes.
- `ArenaBar.tsx`: same. It has the illustrated HOME, TROPHY, GANG and STORE icons (40 px; the selected one jumps, turns and overshoots) and the raised winged 92 px diamond on its gradient plate, with twinkles. HOME returns to Wit Cards Home for both guests and students (REQ-576). JEELIVE's guest "Sign in" label is not used.

## Arena Home (`LobbyTab.tsx`) in JEELIVE's order (pocket A): all same
1. Hero: gold "RAPID FIRE", "PEN DOWN FIGHT", and the winged diamond in the top gem colour with twinkles. Same.
2. "Quests" chest sticker with a ready badge. It opens Trophy on Rewards (daily quests and Diamond Rush), which is where JEELIVE goes. Same place, and since Phase 25 the Trophy tab is JEELIVE's own `TrophyTab`. Same.
3. "Revision cards" target sticker with a count badge. It opens `WeakSheet` (Chapters / Topic Sprint). Replay uses our Phase 14 revision round (`mode=revision`, the missed card ids). Same.
4. "Quick Play" ribbon. It opens JEELIVE's `ScopeSheet`; PLAY starts our Quick Match (`/rapid/duel kind=quick`). On NEET the sheet shows the PCB tab and Biology. Same.
5. Tiles: Play Friends (a guest gets the StudentsOnly door; a student opens our Gang tab, where friends are challenged), the subject picture tile (PHY CHEM MATHS / PHY CHEM BIO, which starts the practice rival), and Solo Sprint (opens the picker, then our Solo Sprint). Same.
6. All India card with "Change style" (opens our styles screen). The card shows PCM or PCB by exam. Same.
7. Weak Topic Sprint strip (our `/weak`, `mode=weak`). Same.
8. Cup Night banner (our `/cups/night`; Join and See go to `/rapid/cup/night`). Same.
9. Champions Wall. Cheer plays the champion's squad right on the wall, using our tested squad player. Same layout and JEELIVE's squad art for the champion's level. Same.
10. Knockout Cup tile (opens `/rapid/cup`, or your live cup). Same.
11. Live strip (friends' live matches; Watch goes to `/rapid/watch`). Same.
12. Badla strip. It was missing on our server, so we built `GET /api/rf/badla` (read only: friends whose latest 1 v 1s you lost, up to 4 in a row). "BADLA LO" uses our tested rematch (`POST /challenges rematch_of`). Same.
13. "Your gang & friends" people strip. The quick sheet challenges a friend. "CHALLENGE GANG" opens the gang's own page, because our server's gang challenge is the Gang War there. Same look.
14. Diamond Vault gem strip and practice note. Same.
15. Daily popup (JEELIVE's look; it opens once a day until played, which is our Phase 19 rule). Same. Its test ids are now `rf-daily-popup-exit` and `rf-daily-popup-backdrop`.
16. Challenge banner: JEELIVE's own `ChallengeBanner`, mounted once app-wide (Phase 24), so it shows on every screen without duplicates. Our Phase 15 rules are unchanged. The Cup Night reminder is JEELIVE's `NightReminder` look too, fed by our `/cups/reminder` (Phase 25). Same.
17. Guest door (`GuestDoor.tsx` StudentsOnly). Same, worded for our sign-in, where a guest's progress is saved.
18. Wit Cards-only additions in arena style: NEET (PCB tile, PCB scopes, Biology), the sound switch (in the settings sheet), and the arena theme tint from the Store. Same rules, restyled.

## Play screens (pocket B): ported in Phase 24 (see phase24/report.md)
- `app/rapid/session.tsx` (Solo Sprint and the other card rounds), `duel.tsx` (ArenaWait, EntryShow, MatchResult), `challenge.tsx` (new), `room.tsx`, `watch.tsx`, `daily.tsx` (DailyParts, DailyMisses, DailyShare, BattleVictory), the challenge banner, CheerSquad and LevelUpOverlay: same.
- Allowed differences: all squad art is lazy; there is no KaTeX or WebView, and indices are drawn as text; match links became a duel code; the crown celebration is pocket C.

## Trophy, Gang, Store, cups, profiles, squads (pocket C): ported in Phase 25
These are ported from JEELIVE's own files into `frontend/src/jl/rapid/` and `frontend/app/rapid/`, with thin adapters onto our tested /api/rf (`src/jl/api/client.ts`).
- `TrophyTab.tsx` (Ranks: All India / Friends / Gang War; Rewards: streak, Diamond Rush, daily quests, Diamond Vault, trophies; My matches: matches and solo sprints), `Leagues.tsx` (Friends League this week / all time with the claim, Gang War legends), `RushTrack.tsx`. Same. Adapters: `/leaderboard` reads our `/trophy/board`; `/duels` history rows get JEELIVE's `scores` / `won` shape (`matchesOf`).
- `GangTab.tsx`, `FriendCodeBox.tsx`, `FriendFeed.tsx`, `app/rapid/gang/new.tsx`, `gang/[gid].tsx` (Gang War "CHALLENGE GANG", members, invite link, leave / report). Same.
  - `/feed` was missing on our server. It is now a read-only `GET /api/rf/feed`, worked out from stored matches and cups: wins against real players, win runs of 3, 5 and 10, and cup titles. Allowed difference: our server keeps no level-up or rare-diamond events, so those two kinds never appear.
  - JEELIVE's line "Players who join your match link become friends too" is dropped, because our rooms use duel codes only for friends (Phase 24). Allowed difference.
- `StoreTab.tsx`, `StoreParts.tsx` (Avatars, Entry Effects, Frames, Arenas, Power-ups, the purchase sheet, Earn sheet, diamond wallet, Cheer Squads banner). Same. Adapter: our `/shop` is drawn in JEELIVE's shape (`shopOf`, with each item's JEELIVE icon and colours from `shopLook.ts`). Buy sends our `{id, rid}`, one charge per buy. Equip and avatar go to our `/shop/equip`. The arena theme tint (Wit Cards, REQ-511) follows the same Store read.
- `app/rapid/cup/index.tsx` (hub, open / friends cup, watch by code), `cup/[cid].tsx` (lobby, bracket, live round, CrownCelebration, CrownShare), `cup/night.tsx`, `CupNight.tsx`, `NightReminder.tsx`, `ChampionsWall.tsx`, `CupShowcase.tsx`, `CrownArt.tsx`. Same. Creating a cup and joining Cup Night now send the student's exam (NEET included).
- `app/rapid/player/[pid].tsx` (own / friend / stranger, Trophy Cabinet, cheer squad, Diamond Vault, trophies, last matches, block / remove), `HeadToHead.tsx` (HeadToHeadCard with "BADLA LO" and the match list), `app/rapid/vault.tsx`, `app/rapid/squads.tsx`, `squadArt.ts`, `app/rapid/daily-styles.tsx`. Same. Our `GET /players/{pid}` adds JEELIVE's read fields (is_me, relation, recent, cups, squad, head_to_head with last, own friend code only), and `GET /players/{pid}/h2h` is new (read only). There are still no phone numbers and no other player's Friend Code.
- Top strip on the Trophy, Gang and Store tabs. Same.
- `GetTheApp.tsx` and the browser-only arena (`arenaMode`). Not applicable: they are JEELIVE's website pieces, and we are app-only.

Q-172 result: **0** items left as "differs" or "missing".

## Progress log (pocket A)
- Done: the parity list; the microphone permission is removed; the port lives in `src/jl/` (49 files); the adapters, the Badla read, the art, the fonts and the NEET tile are in; the checksums in `files.json` are refreshed (107 files).
