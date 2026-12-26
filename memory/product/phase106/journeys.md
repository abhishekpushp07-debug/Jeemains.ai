# Phase 106 journeys: Speed 40 → 90

superseded: none. Look and behaviour stay the same except REQ-10607 (Android frosted glass without live blur), REQ-10608 (decorative loops pause while scrolling or in transitions) and REQ-10611 (shorter transitions).

All lab journeys use the production build at 4× CPU + Fast 4G, 412×915 (the mid-phone proxy), 3 runs, unless stated.

- id: JRN-10601
  steps: Open the public preview link in a fresh browser and look at the main bundle request.
  expected: The bundle is production-mode and minified (no `dev=true`), the app works end to end, and the Emergent overlay and the Expo mobile preview still load.

- id: JRN-10602
  steps: Cold-open the public preview link, then reload it (warm).
  expected: Home is usable in ≤ 4.0 s cold (Plan ≤ 2.0 s) and ≤ 2.0 s warm (Plan ≤ 1.0 s).

- id: JRN-10603
  steps: Tap through Home → each Explore tile → Back, the tab bar, the ⭐ Formula and ∞ Match bubbles, Colleges → a college → Back, and Quiz → Rapid Fire start.
  expected: Every tap shows its pressed frame within 150 ms p95 (Plan 50 ms). Every screen opens within 1,000 ms p95 warm (Plan 400 ms). Transitions have ≤ 10 % janky frames (Plan 2 %). No task is longer than 250 ms (Plan 100 ms).

- id: JRN-10604
  steps: Fling-scroll Home, Colleges, the Quiz arena, Match setup (all three tabs), a chapter list and Rank, 8 flings each.
  expected: The worst FPS is ≥ 50 (Plan 59) with 0 blank rows. Decorative loops pause during the fling and resume after it.

- id: JRN-10605
  steps: From Home, open Colleges right after returning from a subject screen.
  expected: Colleges is usable in ≤ 1,000 ms (it was 2.75 s at 6×).

- id: JRN-10606
  steps: Use the app for 3 minutes on web and on native (Expo preview), then open the dev speed page.
  expected: The page lists that session with S1–S8 and a Speed Score, labelled web/native and preview/production. The samples hold no personal data. With the meter endpoint blocked, the app shows no error.

- id: JRN-10607
  steps: Compute the lab Speed Score on the public preview link and on the production export.
  expected: Must ≥ 80 on both (Plan ≥ 90). The per-metric table is in phase106/perf.md.

- id: JRN-10608
  steps: Take before/after shots of Home, Colleges, Physics, Match, Rank and RF with Reduce Motion, light and dark. Then look at an Android glass card.
  expected: 0 differing pixels outside the glass areas. On Android, the frosted cards look the same at a glance without live blur.

- id: JRN-10609
  steps: Play a Match round, a Rapid Fire solo round, open a Formula story, and pick a dream college.
  expected: Everything works as before. Goldens 86/86. The JEE portal is ON in preview and NEET is OFF.
