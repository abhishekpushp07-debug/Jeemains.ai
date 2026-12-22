# Phase 95 (Match W6): JEE PLAYABLE (Home portals)

Version: phase-95. Builds on 94a/94b/94c (setup, the game UI v5.3, rules 2.0.0 timed rounds, owner "UI pass" 21 Dec), phase 91 (API v1) and phases 92/93 (content: JEE Physics 29 chapters, JEE Chemistry 21 chapters; Maths in progress). Map: PLAN.md §9 W6. Owner roadmap (21 Dec): 32 phases, JEE perfect at phase 12, multiplayer in W7/W8.

## Goal
JEE students reach Match from Home and play a full timed round end to end, in production. Nothing else breaks. NEET keeps its Stories rings until NEET Match is ready (W18).

## Decisions (CTO, under the owner's delegated authority)
- **Server switch.** Match is turned on for students by a server-driven flag, not by a new build: `GET /api/match/v1/catalog` → `features.portal = {"JEE": bool, "NEET": false}`. Default false. The orchestrator turns JEE on only after the independent test passes. Turning it off hides the portals at once, the next time the app fetches the catalog, with no data loss.
- **Home rings.** The JEE Home rings become Match portals: one per JEE subject that has Match content. The Dream ring stays exactly as it is. Maths shows a "Coming soon" ring state until its catalog set_count is above 0, then becomes a portal automatically. NEET rings are untouched.
- **Data stays.** Stories data and the Stories backend stay intact, and Chapter Stories (grid Wit Cards → tap-through stories) are unchanged. Only the JEE Home rings' tap target changes, and only while the flag is on.
- **The dev gate stays for the lab.** /match-lab stays dev-only. The production /match routes are reachable only when the flag is on for the student's exam.

## Functional requirements
- REQ-9501 [state] While `features.portal.JEE` is true and the student's exam is JEE, Home shall show the JEE subject rings as Match portals (glossy ring + subject icon + the student's level badge), and tapping one shall open Match setup with that subject preselected.
- REQ-9502 [state] While the flag is false, or the exam is NEET, Home shall show exactly today's rings and behaviour.
- REQ-9503 [always] The Dream ring and Chapter Stories shall be unchanged in every flag state.
- REQ-9504 [state] While a JEE subject has 0 Match sets, its ring shall show "Coming soon" and stay unselectable; it shall become a portal automatically once the catalog shows sets.
- REQ-9505 [always] Deep links `witcards://match?subject=physics&chapter=<id>` and the web path `/match?...` shall open setup preselected when the flag allows, and otherwise fall back to Home.
- REQ-9506 [always] Session history: the backend shall store each finished round (chapter(s), level, score, stars, cleared, date) per player, and setup shall show the last 5 rounds and the best per chapter.
- REQ-9507 [event] When a student taps "Open card" on a learned set in results or peek, the app shall open that source Wit Card in Chapter Stories (existing viewer), and Back shall return to results.
- REQ-9508 [event] When the app is killed mid-round, then on next open the system shall offer "Resume round" (restoring board, time and lives from the local log) or "Abandon". A resumed round finishes and verifies normally.
- REQ-9509 [always] The system shall prefetch the packs of a student's last-played and selected chapters (ETag), so a round starts at ≤ 1.5 s warm and offline practice works for them.
- REQ-9510 [unwanted] If the API is down or the catalog is empty, then portals shall show a calm "Match is resting — try again soon" state and never crash Home.
- REQ-9511 [always] The client shall send privacy-safe calibration events (chapter, level, cleared, stars, time used, traps hit, set ids completed and unfinished) with no personal data beyond the opaque Match player id, rate-limited.
- REQ-9512 [always] Results shall carry a small attribution line: "Built from your Wit Cards and Rapid Fire questions."
- REQ-9513 [always] The production build shall reach Match only through the flag; /match-lab and every dev helper (force trap, auto-play, instant time-out) shall be absent from production bundles.
- REQ-9514 [always] Web shall have parity with native for portals, setup, play and results.
- REQ-9515 [always] Home, Stories rings for NEET, Chapter Stories, the Important deck, Rapid Fire, Rank, Colleges, stars, aliases and saved progress shall keep working exactly as before.

## Quality
```
Q-9501 Tag: Regression       Meter: independent tester regression of all existing features, flag on and off   Must: 0 broken
Q-9502 Tag: Perf.HomeImpact  Meter: Home time-to-interactive, flag on vs off, production web 390×844          Must: ≤ +100 ms   Plan: ≤ +30 ms
Q-9503 Tag: Perf.Start       Meter: portal tap → board interactive, warm                                         Must: ≤ 1.5 s
Q-9504 Tag: Bundle           Meter: production JS delta vs phase 94c                                             Must: ≤ +40 KB
Q-9505 Tag: Safety           Meter: flag off → no Match entry point reachable (tester, production build)         Must: 0 entry points
Q-9506 Tag: Integrity        Meter: every finished round verified by server replay                              Must: 100%
```
