# Phase 105 journeys: butter smooth everywhere

superseded: none. This phase is invisible except for speed. Every journey is measured on a production web export (412×915, mobile emulation) and, where the harness allows, a native release-like build; the Phase 104 Home row (Formula, Dream, ∞ Match) and the Match tabs are included.

- id: JRN-10510
  steps: Open Match from the ∞ bubble, then switch between the subject tabs 10 times at 6× CPU.
  expected: Each switch paints the tab's chapters in ≤ 200 ms (Plan ≤ 100 ms), and the ∞ spin on Home never causes a long frame over 50 ms.

- id: JRN-10501
  steps: Cold-open the app (6× CPU, Fast 4G) and wait for Home. Close the app and reopen it (warm).
  expected:
    - Cold: Home is interactive in ≤ 4 s (Plan 3 s).
    - Warm: Home renders from cache in the first frame and is interactive in ≤ 2 s (Plan 1.2 s).

- id: JRN-10502
  steps: From Home, tap every tile, every Stories ring (Dream, Formula, the Match portals, story rings), every bottom-bar tab and the profile button, going back each time.
  expected: Each tap paints feedback in ≤ 200 ms (p95 ≤ 100 ms Plan). Each screen is usable in ≤ 2 s cold and ≤ 1 s warm.

- id: JRN-10503
  steps: Colleges: open the list, fling 8 times, search for "IIT", filter, open 3 details, open the photos, set a Dream college, then go back to Home.
  expected:
    - The list renders ≤ 2 s cold and ≤ 1 s warm, with 0 blank cells over 100 ms.
    - Detail opens ≤ 1 s, and photos never block taps.

- id: JRN-10504
  steps: Wit Cards: open Physics, switch to Class 12, open a chapter, swipe through 10 cards, star 1, open Important, open a Formula ring.
  expected: Every step paints in ≤ 200 ms, and the lists scroll at ≥ 55 FPS with 0 blanks.

- id: JRN-10505
  steps: Rapid Fire: open the Quiz tab, play a solo round, open the boards and the store. Match: open a portal and play a solo round.
  expected:
    - No long task over 200 ms during play.
    - Match swipes drop ≤ 3 frames per 30 swipes.
    - Results appear ≤ 1 s after the round ends.

- id: JRN-10506
  steps: Rank: open the cut-off, Rank World and the seat finder. Battles and Mission tabs: open each and scroll.
  expected: Each screen is usable in ≤ 2 s cold, and scrolling runs at ≥ 55 FPS.

- id: JRN-10507
  steps: Low-end emulation (deviceMemory 2, 4 cores, 6× CPU): open Home, scroll, open Colleges.
  expected:
    - Effects are reduced automatically (no blur, static ring bands), and the layout and art are unchanged.
    - Home scrolls at ≥ 55 FPS.

- id: JRN-10508
  steps: Load 100 concurrent students at 0.25 CPU for 5 min, then restart the backend under load.
  expected:
    - First-screen endpoints p95 ≤ 150 ms, with 0 errors.
    - Loop lag ≤ 250 ms, including the first 20 s after the restart.

- id: JRN-10509
  steps: Run the full audit crawl, then a 30-minute soak.
  expected: 0 errors and 0 crashes, with a flat heap. The pixel compares on Home, Colleges, subject, Match and RF are unchanged.
