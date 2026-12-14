# Phase 96 journeys · leaderboard at scale

- id: JRN-469
  steps: On a disposable DB with a 1,000-attempt TEST paper (ties, staff, a test account, 2 key versions), compare snapshot board / Compare / class stats with the full computation.
  expected: 0 differences.
- id: JRN-470
  steps: Grade 50 new attempts one by one.
  expected: The board updates incrementally (no full recompute logged). Places match a full computation after each.
- id: JRN-471
  steps: The owner corrects a key on that paper.
  expected: The old board shows until the new version's board is ready, then it switches. Places match the full computation on the latest version.
- id: JRN-472
  steps: A student in the middle of the board opens it; measure CPU and DB ops for their own place.
  expected: The correct place and tie number, with CPU and ops within Q-44 / Q-45.
- id: JRN-473
  steps: A series day before and after release.
  expected: The board is sealed before release and correct after.
- id: JRN-474
  steps: Scan board responses; open the board at 340 / 390 / 1440 on preview with a TEST student.
  expected: No phone / PIN / session. Same words, testids and paging as before.
- id: JRN-475
  steps: Run 10,000 board reads / min, then the same during a 1,000-submit storm; then with the cache down.
  expected: 0 503s. Correct boards in all cases (slower with the cache down).
- id: JRN-476
  steps: The owner runs the consistency checker on a paper; a student tries it.
  expected: The owner sees 0 differences. The student gets 403.
- id: JRN-477
  steps: board_basis_iso54, Witcircle rank feed, full journey, Phases 93–95 suites, guards, speed, yarn build.
  expected: 17/17. Feed 42/42. Same screens and numbers. Green except the inherited suites. Speed ≤ +5%. Spend 0.
