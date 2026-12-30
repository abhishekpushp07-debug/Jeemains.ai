# Phase 135 journeys — performance audit and first fix

All timings use the local production build, the India-mid lab profile and the same cache state on both sides of an A/B. Earlier phases' journeys stay valid; nothing is superseded.

- id: JRN-13501
  steps: Open the app cold (no cache), wait for Home.
  expected: Home's main content is visible and tappable. Before/after timings are recorded in evidence.md (≥ 5 runs each, median). The after median is not slower than the before median beyond the baseline spread.

- id: JRN-13502
  steps: Open the app again (repeat visit, service worker active), wait for Home.
  expected: Home is usable. Before/after timings are recorded. Not slower beyond noise.

- id: JRN-13503
  steps: From Home, start a Rapid Fire practice on one chapter, wait for the first question.
  expected: The first question and its options are readable. Timings, API request count and bytes are recorded. The same chapter and seed give the same question before and after.

- id: JRN-13504
  steps: Answer a question in Rapid Fire.
  expected: The result feedback and the next question appear. Score and coins after 5 answers are identical before and after the change.

- id: JRN-13505
  steps: Open NEET "Meri chances", enter a rank and a state, view the results.
  expected: The results list shows the same colleges, bands (Safe / Possible / Reach) and source labels before and after. Timings are recorded.

- id: JRN-13506
  steps: Open Colleges, open one college page.
  expected: The college page shows the same content before and after. Timings are recorded.

- id: JRN-13507
  steps: Start a JEE Match game.
  expected: The board appears with valid sets (no sibling pair on one board). Timings are recorded.

- id: JRN-13508
  steps: Open a Stories ring.
  expected: The first slide appears. Timings are recorded.

- id: JRN-13509
  steps: Read evidence.md.
  expected: It names the slowest important journey and the moment the student waits for, has the ranked findings table (journey, evidence, impact, effort, correctness risk, confirmed/suspected) covering all 8 sources, and lists before/after individual runs, median (p95 where ≥ 20 runs), query counts and response sizes for each kept change.

- id: JRN-13510
  steps: Repeat the slowest journey after the fix, same conditions.
  expected: Its median is faster by more than the baseline spread and by ≥ 15 % (Q-13501), or the pocket is reported as dropped with its numbers.

- id: JRN-13511
  steps: Load a list behind a fixed N+1 at 10, 50 and 200 items and count database queries.
  expected: The query count stays the same as the list grows (if an N+1 fix was kept).

- id: JRN-13512
  steps: Sign in as student A, open personal screens (Me, progress, battles). Sign in as student B on the same browser and open the same screens.
  expected: Student B never sees student A's data. Personal API responses carry `private, no-store`.

- id: JRN-13513
  steps: Change one public content record in the preview database (test record), then reopen the app.
  expected: The change shows on the next open, no later than before this phase.

- id: JRN-13514
  steps: Use the app as a guest on the measured screens, in light mode and in dark mode.
  expected: Every screen looks the same as before (pixel review, 0 look changes). Guest limits are unchanged.

- id: JRN-13515
  steps: Turn the network off after one visit and reopen the app.
  expected: Home and the cached public data still open offline, as before.

- id: JRN-13516
  steps: Hit an endpoint with a malformed or unknown id (for example an unknown chapter or college).
  expected: The same error status and message as before the change (no 500).

- id: JRN-13517
  steps: After the phase closes, look for `perf135` accounts in the preview database.
  expected: None are left. evidence.md reports how many were deleted.
