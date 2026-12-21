# Phase 94 (W5) part B: Match game UI v1 (setup → play → results, behind the flag)

Version: phase-94b. Builds on 94a (setup, tested 7/7), phase 91 (engine v1, rules 1.0.1, API v1) and phase 92 (Physics content, in progress). Master design: [PLAN](../witdrop/PLAN.md) §2 rules, §4 levels, §5 look, W5 pockets 6–25.

## Goal
A student who gets past the flag can pick chapters and a level, play a real Match game on real content, and see what they learned. They then get a fair next level. It must look premium, stay light, and stay invisible to students until W6.

## Facts
- **Engine:** `src/match/engine` (TS, rules 1.0.1) is owned by the backend builder. The UI only calls its public API (start / move / replay / encodeMoves) and never edits engine files.
- **API:** `/api/match/v1`.
  - `catalog`; `packs/{chapter}` (gzip + ETag).
  - `POST /sessions {chapter_id, level}` → seed, config, dealt ids.
  - `POST /sessions/{id}/finish {log, summary}` → the server-replayed result.
  - Identity: the app's existing auth or guest id (`X-Guest-Id`).
- **Lab:** `/match-lab` already has a dev Board/Tile (incl. IceDrop), the learned toast and the trap toast. Reuse and promote what is good; the lab stays dev-only.
- **Content today:** Laws of Motion, Chemical Bonding and the Physics chapters published by phase 92. Chapters with 0 sets come from catalog `set_count`.
- **Multi-chapter:** the backend will add `chapter_ids` to sessions (contract below). Until it lands, multi-chapter play shows a clear single-chapter fallback (REQ-9435).

## Functional requirements
- REQ-9421 [event] When Play is tapped, the system shall start a server session, load the chapter pack (cached by ETag) and deal the board from the session config.
- REQ-9422 [unwanted] If the session API is unreachable, then the system shall start an offline practice game from the cached pack with a local seed, marked "Practice · not scored", and shall not submit it.
- REQ-9423 [always] The system shall render the production 5×5 board:
  - droplet glass tiles, with anchors visibly distinct;
  - facts of up to 4 lines at ≥12 px;
  - frosted ice droplets with a thaw ring;
  - frosted (trapped) facts.
- REQ-9424 [always] The system shall animate slide, absorb (fact flows into its anchor), completion splash ("splash of 6" for 5 facts), bump, frost and ice thaw. Each animation is ≤250 ms, on the UI thread, with no new runtime library.
- REQ-9425 [always] The system shall show a HUD with score, lives (5 droplets), level, moves and the anchors' fill state.
- REQ-9426 [event] When a set completes, the system shall add it to a learned strip; tapping a learned item opens a peek with the anchor, its facts, the why line and the source card title.
- REQ-9427 [event] When a long press lands on any tile, the system shall show its full text.
- REQ-9428 [event] When a trap fires, the system shall show the correction line in a toast for at least 2.5 s without blocking play.
- REQ-9429 [event] When a stuck board costs a life, the system shall flash the correct pairings, evaporate the cleared tiles and continue.
- REQ-9430 [always] The system shall offer pause, resume and quit (with confirm). Quitting finishes the session as abandoned, with no level change.
- REQ-9431 [event] When the game ends (cleared or out of lives), the system shall submit the move log. It shall then show results: the server-verified score, sets learned (tap → peek), unfinished sets, traps hit with corrections, lives used, and the next level.
- REQ-9432 [always] Level update per chapter, clamped 1 to the content ceiling:
  - cleared with ≥4 lives left → +5;
  - cleared → +3;
  - out of lives with ≥50% of sets completed → +0;
  - otherwise → −3.
  The new level is saved through `src/match/state/levels.ts` for every chapter played.
- REQ-9433 [always] On a student's first game, the system shall show coach marks of 20 s or less (swipe, match facts to their anchor, ice, lives), skippable and never shown again.
- REQ-9434 [always] A swipe that starts on the board shall move tiles, never scroll; outside the board the page scrolls normally.
- REQ-9435 [unwanted] If several chapters are selected and the backend doesn't yet accept `chapter_ids`, then the system shall play the first chapter and say so in one line.
- REQ-9436 [always] Setup shall mark chapters with 0 sets "Coming soon" (not selectable), and shall show "Highest level for now: L n" when the chosen level is above every selected chapter's content_ceiling.
- REQ-9437 [always] Reduce Motion shall replace motion with fades; every control and tile shall have an accessibility label.
- REQ-9438 [always] Layout shall work at widths 340–430 and on tablet, in dark and light, consistent with Home's Liquid Glass.
- REQ-9439 [always] The system shall include testIDs:
  - `match-board`, `match-tile-<r>-<c>`, `match-hud-lives`, `match-hud-score`;
  - `match-pause`, `match-quit`;
  - `match-results`, `match-next-level`, `match-learned-<i>`, `match-practice-badge`.
- REQ-9440 [always] Production builds shall keep Match unreachable (94a gate), and Home, Stories, Chapter Stories, the Important deck, Rapid Fire, Rank and Colleges shall be unchanged.

## Backend contract (backend builder, separate pocket)
`POST /sessions` accepts either `chapter_id` or `chapter_ids` (1–5). Until then, the UI uses REQ-9435.

## Quality
```
Q-9421 Tag: Perf.Play      Meter: production web 390×844, 30 swipes on a real 20+ tile board    Must: ≤2 dropped frames   Plan: 0
Q-9422 Tag: Perf.Start     Meter: tap Play → board interactive, warm pack cache                  Must: ≤1.5 s   Plan: ≤0.8 s
Q-9423 Tag: Bundle         Meter: minified JS delta vs 94a                                       Must: ≤80 KB   Plan: ≤40 KB
Q-9424 Tag: Look.Premium   Meter: orchestrator screenshot review, dark + light, 340/390/430      Must: matches Home glass quality
Q-9425 Tag: Integrity      Meter: results score = server replay score on every finished game     Must: 100%
Q-9426 Tag: Regression     Meter: tester regression checks                                       Must: 0 broken
```
