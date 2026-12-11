# Phase 25: Rapid Fire in JEELIVE's exact look — pocket C (Trophy, Gang & Friends, Store, cups, profiles, squads)

Version: phase-25. Last Rapid Fire visual pocket. Continues the owner's decision "JEELIVE's look exactly, same art and layout" (overview UI/UX Rules). Builds on Phase 23 (pocket A) and Phase 24 (pocket B) under `frontend/src/jl/`, and on `phase23/parity.md` (every item owned by pocket C). Mechanics stay as built and tested in Phases 13–21.

Source of truth: JEELIVE reference `frontend/src/rapid/TrophyTab.tsx`, `Leagues.tsx`, `ChampionsWall.tsx`, `CrownShare.tsx`, `CupShowcase.tsx`, `CrownCelebration.tsx`, `GangTab.tsx`, `FriendCodeBox.tsx`, `StoreTab.tsx`, `StoreParts.tsx`, `src/components/Entry.tsx`, `src/avatars.ts`, `frontend/app/rapid/vault.tsx`, `squads.tsx`, `player/[pid].tsx`, `gang/new.tsx`, `gang/[gid].tsx`, `cup/index.tsx`, `cup/[cid].tsx`, `cup/night.tsx`, `daily-styles.tsx`, `src/rapid/CupNight.tsx`, `NightReminder.tsx`, `HeadToHead.tsx` (HeadToHeadCard), plus JEELIVE pictures `arena_arena-tab-trophy_340.jpg`, `arena_arena-tab-gang_340.jpg`, `arena_arena-tab-store_340.jpg` and `test_reports/artifacts_iter*/`.

## Functional requirements

- REQ-620 [always] The system shall draw the Trophy, Gang and Store arena tabs, the top strip on those tabs, and every page they open (Trophy Room segments, Friends League, Gang War legends, badges, Diamond Vault, Diamond Rush, quests, Trophy Cabinet, Cheer Squads, Store sub-tabs and purchase sheet, Gang & Friends, Friend Code box, gang create / page / search / Gang War, Knockout Cup hub / lobby / bracket / watch-by-code, Cup Night page and reminder, Champions Wall, crown celebration and crown share, player profiles, All India card styles page) with JEELIVE's own UI code, art, tokens, fonts and motion, wired to our tested /api/rf endpoints through thin adapters.
- REQ-621 [always] The system shall keep the top strip (avatar, level, XP bar, settings, gems, coins) on every arena tab, as JEELIVE does.
- REQ-622 [event] When the student opens a profile of a player who won the last match between them, the system shall show JEELIVE's HeadToHeadCard with "BADLA LO", backed by `h2h.last` from `GET /api/rf/players/{pid}`.
- REQ-623 [always] The system shall map JEELIVE's squad art to our four squad levels (Rookie, Golden Glam, Royal Sapphire, Kohinoor Legends) and use it in every cheer squad, shop preview and Champions Wall cheer.
- REQ-624 [always] The system shall keep Wit Cards-only behaviour (NEET, exact payout-once rules, IP-safe avatars, Wit Cards wording in all share cards) drawn in JEELIVE's style.
- REQ-625 [always] The system shall keep every screen word as JEELIVE wrote it, with "Wit Cards" for "JEELIVE".

## Quality requirements
```
Q-170 Tag: Look.Parity
      Scale: unexplained visible differences vs JEELIVE pictures / code for each pocket-C screen at 390 and 340
      Meter: side-by-side shots reviewed by tester
      Must: 0   Plan: 0
Q-171 Tag: Mechanics.Unchanged (money-like + trust)
      Scale: failing backend tests; wallet, payout, league, cup, gang rule regressions
      Meter: full backend suite alone 3× + p16–p21 checks with updated ids
      Must: 0   Plan: 0
Q-172 Tag: Feature.Parity complete
      Scale: parity.md items still "differs" or "missing" after this pocket
      Meter: parity.md review
      Must: 0   Plan: 0
Q-173 Tag: Speed
      Scale: ms to first content for Trophy, Gang, Store tabs (median of 10, warm)
      Meter: browser timing
      Must: 1200   Plan: 500
Q-174 Tag: Smoothness
      Scale: frames > 50 ms scrolling Store grid and Trophy Room (production web export, CPU 4×)
      Meter: trace, 5 runs
      Must: ≤ 3   Plan: 0
Q-175 Tag: Layout
      Scale: cut or overlapping text on every pocket-C screen at 390×844 and 340×720, both app themes
      Meter: automated + visual
      Must: 0   Plan: 0
```
