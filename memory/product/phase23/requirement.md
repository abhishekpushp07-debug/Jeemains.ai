# Phase 23: Rapid Fire in JEELIVE's exact look — pocket A (arena world, art, top strip, arena bar, arena Home)

Version: phase-23. Owner (Dec 2026): "The quiz of both is the worst… 10 out of 100… Our Rapid Fire app is so good, which I gave you… You just dumbed it down." Owner chose **"JEELIVE's look exactly, same art and layout"**; "Mechanism stay same as jeeapp; if you have not built that then build." Product rules: `../overview.md` → UI/UX Rules → "Rapid Fire = JEELIVE's look exactly".

This phase is the first of three isolated pockets (A: world + arena Home; B: play screens, Phase 24; C: other arena tabs and pages, Phase 25). Each pocket only touches Rapid Fire UI files; backend mechanics, Home, Rank, subjects, accounts stay untouched.

**Source of truth (copy, don't reinterpret):**
- Code: `/app/jeelive_reference/frontend/src/rapid/arena.tsx`, `ArenaBar.tsx`, `LobbyTab.tsx`, `TopStrip.tsx`, `AllIndiaCard.tsx`, `DailyScenes.tsx`, `WeakSprint.tsx`, `CupNight.tsx`, `ChampionsWall.tsx`, `LiveStrip.tsx`, `BadlaStrip.tsx`, `ScopeSheet` (Quick Play), the `PhoenixDiamond`, `GoldTitle`, `Twinkles`, `PictureTile`, `Glitter`, `GameIcon`, `GemStrip`, `SoundSettings` components, `src/theme.ts` L423–531 (arena tokens, gems, fx, glitterColors, Figtree / RobotoMono), `src/arenaGate.tsx`, `src/arenaMode.ts`.
- Art: `/app/jeelive_reference/frontend/assets/arena/` (59 files), `assets/avatars/` (18), `assets/squad/`, `backend/rf_art/`.
- Pictures of the real thing: `/app/jeelive_reference/tests/out_t1_200/look_rapid_390.jpg`, `look_rapid_340.jpg`, `look_rapid_884.jpg`, `rapid_lobby_340.jpg`, `g_rapid_lobby_340.jpg`, `arena_arena-tab-*_340.jpg`, `g_chapter_picker_340.jpg`, `/app/jeelive_reference/test_reports/artifacts_iter30/rapid_home_390.jpeg` and other `artifacts_iter*` folders.

## Functional requirements

### Parity audit (first)
- REQ-560 [always] The system shall have a written parity list (`phase23/parity.md`) of every JEELIVE Rapid Fire screen, section, button, sheet and state, each marked "same", "differs → fixed in pocket A/B/C" or "missing → built in pocket A/B/C" (interpreted: owner said "all features of rapid fire was not there").
- REQ-561 [always] The system shall build every JEELIVE Rapid Fire feature that is missing, keeping the already-tested Wit Cards backend rules.

### Arena world
- REQ-565 [always] The system shall draw every Rapid Fire screen with JEELIVE's "Blood Red Arena" tokens (stage #B0101E → #7C0913 → #45050C, panels #16070A / #2B0C12, rim #8E2231, gold #FFD75E / #C98A12, teal #14B8A6, aqua #9EF3E6, text #FFF, muted #EBBFC6), JEELIVE's glitter borders, and Figtree / RobotoMono fonts, the same in light and dark app themes.
- REQ-566 [always] The system shall use JEELIVE's own illustrated art files, bundled only where JEELIVE bundles them and otherwise served lazily from our backend.
- REQ-567 [always] The system shall replace only art that copies someone else's character or a real person (e.g. "Kung-Fu Panda", an Einstein look-alike) with an original made in JEELIVE's exact art style (interpreted: Play Store / copyright safety).

### Top strip
- REQ-570 [state] While in the arena, the system shall show JEELIVE's top strip: avatar with level badge, name, XP bar, settings (sound settings sheet), red gem count (opens Diamond Vault) and coins pill (opens Store).

### Arena bar
- REQ-575 [always] The system shall show JEELIVE's arena bar: illustrated HOME, TROPHY, GANG, STORE icons (40 px, jump / turn on select) and the raised winged PhoenixDiamond "ARENA" (92 px, gradient plate, twinkles).
- REQ-576 [event] When the student taps HOME on the arena bar, the system shall return to the Wit Cards Home.

### Arena Home (lobby), JEELIVE's order
- REQ-580 [state] While on the arena Home, the system shall show, top to bottom, exactly as JEELIVE: hero (gold "RAPID FIRE", "PEN DOWN FIGHT", winged diamond in the student's top gem colour with twinkles) between the "Quests" chest sticker and the "Revision cards" target sticker (with count badge); the "Quick Play" ribbon; the tiles row Play Friends · subject picture tile · Solo Sprint; the All India card with "Change style"; Weak Topic Sprint strip; Cup Night banner; Champions Wall; Knockout Cup tile; Live strip; Badla (rematch) strip; "Your gang & friends" people strip; Diamond Vault gem strip and practice note.
- REQ-581 [event] When the student taps "Quests", the system shall open the daily quests and Diamond Rush (JEELIVE's sheet / place).
- REQ-582 [event] When the student taps "Revision cards", the system shall open JEELIVE's revision sheet (Phase 14 rules).
- REQ-583 [event] When the student taps "Quick Play", the system shall open JEELIVE's scope sheet (chapter / subject picker in JEELIVE's look) and start a Quick Match.
- REQ-584 [always] The system shall show the subject picture tile as "PHY CHEM MATHS" for JEE and "PHY CHEM BIO" for NEET in JEELIVE's art style (interpreted: NEET tile made in the same style).
- REQ-585 [event] When the student taps any lobby section, the system shall go where JEELIVE goes, using our existing tested screens (their new look comes in pockets B and C).
- REQ-586 [always] The system shall keep every Wit Cards-only addition (NEET, sound switch, combo / cheer celebrations) and draw it in JEELIVE's arena style.

## Quality requirements
```
Q-150 Tag: Look.Parity (owner trust — the reason for this phase)
      Scale: visible differences between Wit Cards arena Home / top strip / arena bar and JEELIVE's screenshots at 390 and 340 (order, art, colours, fonts, sizes, spacing, glow), other than allowed ones
      Meter: side-by-side screenshots of every section, both app themes, reviewed by tester + owner
      Must: 0 unexplained   Plan: 0
Q-151 Tag: Feature.Parity
      Scale: JEELIVE Rapid Fire items in parity.md marked missing with no owner pocket
      Meter: parity.md review
      Must: 0   Plan: 0
Q-152 Tag: Speed
      Scale: ms from tapping the Phoenix key to arena Home fully drawn (median of 10, mid Android profile, CPU 4× slow)
      Meter: browser trace
      Must: 1200   Plan: 600
Q-153 Tag: Smoothness
      Scale: frames > 50 ms while scrolling the arena Home top to bottom (CPU 4× slow)
      Meter: trace, 5 runs
      Must: ≤ 3   Plan: 0
Q-154 Tag: Lightness
      Scale: KB added to the app install by bundled Rapid Fire art
      Meter: bundle report
      Must: ≤ 2,500 KB   Plan: ≤ 1,800 KB (large scenes and squads served lazily)
Q-155 Tag: Isolation
      Scale: changes to Home, Rank, subjects, accounts, backend game rules; failing earlier tests
      Meter: git diff scope + full backend suite + Phase 13–22 regression checks
      Must: 0   Plan: 0
Q-156 Tag: Layout
      Scale: cut or overlapping text in arena Home, top strip, arena bar, quests / revision / scope sheets at 390×844 and 340×720
      Meter: automated + visual
      Must: 0   Plan: 0
```
