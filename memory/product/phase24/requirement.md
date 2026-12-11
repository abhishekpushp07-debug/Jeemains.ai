# Phase 24: Rapid Fire in JEELIVE's exact look — pocket B (every play screen)

Version: phase-24. Continues the owner's decision "JEELIVE's look exactly, same art and layout" (overview UI/UX Rules). Builds on Phase 23 (pocket A: arena world, top strip, arena bar, arena Home, `frontend/src/jl/`) and its `phase23/parity.md` (all items owned by pocket B). Mechanics stay as built and tested in Phases 13–21.

Source of truth: JEELIVE reference `frontend/app/rapid/session.tsx`, `duel.tsx`, `challenge.tsx`, `daily.tsx`, `room/[cid].tsx`, `watch/[did].tsx`, and `frontend/src/rapid/` play components (`HeadToHead.tsx`, `ArenaWait.tsx`, `MatchParts.tsx`, `CardClock`, `CardCount`, `RushTrack`, `PlainRound`, `MatchResult.tsx`, `BattleVictory.tsx`, `CrownCelebration.tsx`, `CheerSquad.tsx` / `CheerBanner`, `Diagram.tsx`, `ScientificDiagram.tsx`, `DailyParts.tsx`, `DailyMisses.tsx`, `DailyShare.tsx`, `DailyPopup.tsx`, `WeakSprint.tsx`, `WeakSheet.tsx`, `StreakGem.tsx`, `ChallengeBanner.tsx`, `src/components/game.tsx` reward panel / level-up / badge toast, `src/components/Entry.tsx` entry show), plus JEELIVE screenshots in `/app/jeelive_reference/tests/out_t1_200/` and `/app/jeelive_reference/test_reports/artifacts_iter*/`.

## Functional requirements

### Fix from Phase 23 testing
- REQ-600 [event] When the student taps "BADLA LO" on the Badla strip or a profile, the system shall open the scope sheet with the catalog's subjects (mapped like the lobby's `subjectsOf()`), allow SEND BADLA and open the rematch room.

### Play screens (port, not reinterpret)
- REQ-605 [always] The system shall draw every play screen with JEELIVE's own UI code, art, tokens, fonts, sounds and motion, wired to our tested /api/rf endpoints through thin adapters.
- REQ-606 [always] The system shall cover: Solo Sprint / Weak / Revision / Repeat card screen (card, clock, count, Rush track, streak gem, combo, formula hide rule), Practice Rival, Quick Match search and ArenaWait, VS / entry show (HeadToHead with equipped entry effects and frames), live duel, friend challenge screen (JEELIVE's "Play Friends" challenge flow), code duel, match room and banner, watch / spectator (duo, list, gang team), All India daily popup, play, resume and result, Misfires, all result screens (solo result + reward panel + level-up + badge toast, MatchResult, BattleVictory, crown celebration, cheer squad), review / diagrams, and their share cards.
- REQ-607 [event] When the student taps "Play Friends", the system shall open JEELIVE's friend-challenge screen (pick friends / gang, code duel, room) instead of the Gang tab.
- REQ-608 [always] The system shall keep every Wit Cards-only behaviour (NEET, formula-hide rule, mute switch, Reduce Motion stills, celebration order result → squad → level-up → save prompt, guest save prompt, offline sprint and sync) drawn in JEELIVE's style.
- REQ-609 [always] The system shall keep every screen word as JEELIVE wrote it, with "Wit Cards" for "JEELIVE".
- REQ-610 [unwanted] If a Solo Sprint's session is not found at the end (e.g. token revoked), then the system shall still show the saved result from the server or the phone, never a bare "Session not found" (interpreted).

## Quality requirements
```
Q-160 Tag: Look.Parity
      Scale: unexplained visible differences vs JEELIVE screenshots / code for each play screen at 390 and 340
      Meter: side-by-side shots (JEELIVE reference where it exists, else JEELIVE code rendered) reviewed by tester
      Must: 0   Plan: 0
Q-161 Tag: Mechanics.Unchanged (trust)
      Scale: failing Phase 13–21 backend tests or scoring / payout / fairness checks
      Meter: full backend suite run alone + re-run of e1 p13–p21 checks with updated ids
      Must: 0   Plan: 0
Q-162 Tag: Speed
      Scale: Start → first card (median of 10); answer tap → feedback (median of 20)
      Meter: browser timing
      Must: 1500 / 150 ms   Plan: 600 / 50 ms
Q-163 Tag: Smoothness
      Scale: frames > 50 ms during a 30-card sprint and during the VS show and celebrations (CPU 4× slow)
      Meter: trace, 5 runs
      Must: ≤ 3   Plan: 0
Q-164 Tag: Lightness
      Scale: total bundled Rapid Fire art after this pocket
      Meter: bundle report
      Must: ≤ 2,500 KB   Plan: ≤ 1,800 KB
Q-165 Tag: Layout
      Scale: cut or overlapping text on every play screen at 390×844 and 340×720
      Meter: automated + visual
      Must: 0   Plan: 0
```
