# Phase 91 journeys · capacity model + page weight

- id: JRN-429
  steps: Read CAPACITY_10M.md.
  expected: It has measured per-request costs (bytes, requests, DB ops, CPU ms, memory) for start, save, submit and result, and the 10M arithmetic. Every number is labelled measured or estimate. A ledger row with ceiling, need and ADR for pictures, pack, save, submit + grading, leaderboard, session and public routes. The order of work for 93–97. A labelled cost estimate per live day. A plain statement that 10M is a target, not achieved.
- id: JRN-430
  steps: Re-run the measurement script on an isolated DB.
  expected: It reproduces the doc's measured numbers within ±20%.
- id: JRN-431
  steps: As a signed-out visitor, then a student, load the landing page, Home and a paper at 390 px; capture the JS loaded.
  expected: No Super Admin or Studio chunk is loaded. Chart / PDF chunks load only on result / analysis / PDF screens. The JS weight per route is ≤ the recorded "before".
- id: JRN-432
  steps: Run the bundle budget guard after adding a deliberately oversized import in a scratch build.
  expected: The guard fails and names the route. The real build passes.
- id: JRN-433
  steps: Measure landing, Home and player first load at 390 px, slow 4G, CPU 4× slow, before vs after.
  expected: After ≤ before on each. Landing LCP ≤ 4.0 s. CLS 0.00 on the key screens. A before / after table in the speed record.
- id: JRN-434
  steps: A TEST student signs in, opens the NEET UG hub, starts the TEST mock, answers, submits and opens the result and analysis PDF; repeat in dark mode at 340 and 1440.
  expected: Everything works as before. Same screens, same words, same testids. No console errors.
- id: JRN-435
  steps: Run guards, all suites, walks, route count, server speed and yarn build.
  expected: Green except the inherited suites. Routes ≥ 524 / 569. Speed ≤ +5%. Spend 0. JeeLive unchanged.
