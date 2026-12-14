# Phase 23 (pocket A): report

Date: 2026-12-11. No Universal Key or LLM was used. No old-app host was contacted, and the no-old-app guard found 0 hits in 9 live paths. The package id is unchanged (com.witcards.app).

## What was built
- **The port.** The reference Rapid Fire arena code is in `frontend/src/jl/` (49 files): its tokens, fonts, Art, juice, Glitter, arena kit, TopStrip, ArenaBar, LobbyTab and every lobby section, ScopeSheet, WeakSheet, SoundSettings, DailyPopup, GuestDoor, motion and useCached. Only these were changed:
  - thin adapters onto our `/api/rf` (`src/jl/api/client.ts`, `auth.tsx`, `exam.ts`, plus shape mappers for catalog, revision, weak and profile);
  - "Wit Cards" wording;
  - NEET support: the PCB trio, a Biology tab and colour, and the PHY CHEM BIO tile.
- **Arena screen.** `app/(tabs)/quiz.tsx` shows the arena stage, the top strip and the lobby. `src/rapid/ArenaBar.tsx` now draws the ported illustrated bar.
- **Badla.** The reference had it and we did not, so it is built: `GET /api/rf/badla` (read only).
- **Art.**
  - The small icons, gems and emblems are bundled.
  - The 22 big scenes are lazy, from `/api/rf/art/arena/{name}`.
  - 16 avatars are back to the reference originals. av_owl and av_nova replace the copied Panda and Einstein in the same style.
  - The reference squad art is copied for pocket C.
  - The new NEET tile is in.
- **Microphone permission removed.** The expo-audio plugin now has `microphonePermission: false`, and Android `blockedPermissions` includes RECORD_AUDIO. Sound still plays, because playback needs no permission.

## Measures
| Q | Must / Plan | Measured |
|---|---|---|
| Q-150 Look.Parity | 0 unexplained | Side-by-side shots are in `shots/sbs_*` (390 and 340, light and dark). Two references exist only for the top of the lobby (`look_rapid_390/340`), the chapter picker, and an older lobby version. Lower sections are compared with the code itself, which is the reference's own, ported as is. Allowed differences are listed in parity.md: lazy scenes, the replaced avatars, the NEET tile, Wit Cards wording, HOME going to Wit Cards Home, and two small-phone text fixes. |
| Q-151 Feature.Parity | 0 | 0 items missing without an owner pocket (parity.md). |
| Q-152 Speed | 1200 / 600 ms | **541 ms** median over 10 opens (CPU 4× slow, web trace). The first cold open is 1735 ms. |
| Q-153 Smoothness | ≤ 3 / 0 | 1, 1, 1, 2 and 2 slow frames (> 50 ms) over 5 top-to-bottom scrolls (CPU 4×). The worst frame is 62 ms. |
| Q-154 Lightness | ≤ 2,500 / ≤ 1,800 KB | **989 KB** of bundled Rapid Fire art: arena 610 KB, avatars 308 KB, the two subject tiles 70 KB. Not counted as art: the bundled reference sounds, 25 files totalling 404 KB. |
| Q-155 Isolation | 0 | Home, Rank, subjects, accounts and game rules are untouched. Outside `src/jl` and art, the changed files are `app/(tabs)/quiz.tsx`, `src/rapid/ArenaBar.tsx`, `src/trophy/TrophyRoom.tsx` (Quests opens Rewards), `src/store/Look.tsx` (avatar cache key), `app/_layout.tsx` (fonts only; the icon prewarm is kept), `app.json`, `backend/features/duels/social.py` (the new read-only /badla), `features/store/store.py` (the lazy arena art route) and `data/bundle/files.json`. Full backend suite: 243 passed. The 2 failures were order and data artefacts, both fixed and passing (a stray tester account 6000000299, and an event-loop flake). Tester iteration 38 found no critical bugs. |
| Q-156 Layout | 0 | 0 cut or overlapping texts at 390×844 and 340×720. Fixed for small phones: the sticker width, the Champions Wall kicker and crown line, the Weak Topic names (2 lines), and the scope sheet SAVE caption. |

## Test ids that changed (for old regression checks)
- Daily popup: `rf-daily-popup-exit` and `rf-daily-popup-backdrop`.
- Top strip: `arena-top-profile`, `arena-top-settings`, `arena-top-diamonds`, `arena-top-coins`.
- Lobby: `rf-phoenix`, `rf-daily-quests`, `rf-weak-cards`, `rf-chapter-picker`, `rf-play-friends`, `rf-duel-ai`, `rf-start-button`.
- Scope sheet: `rf-scope-sheet`, `rf-scope-play`, `rf-scope-sheet-close`.
- Arena bar: `arena-tab-home`, `arena-tab-trophy`, `arena-tab-arena`, `arena-tab-gang`, `arena-tab-store`.

## Tests
- `backend/tests/test_phase23.py` (7 tests) checks: Badla guest refused and its shape; losses in a row cleared by a win; lazy scenes with caching; the art budget; the bundle checksums; no microphone permission; openapi lists /badla.
- `backend/tests/test_phase23_public_api.py` (9 tests, added by the tester).
