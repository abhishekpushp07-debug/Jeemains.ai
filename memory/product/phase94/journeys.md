# Phase 94 journeys · answer saves at scale

- id: JRN-446
  steps: An old client (no opt-in header) and JeeLive save answers on a disposable DB.
  expected: Request and response are byte-compatible with before. Same results.
- id: JRN-447
  steps: A NeetLive student answers 10 questions quickly, changing two answers; capture the network.
  expected: The saves are batched (fewer requests than answers). The server holds the final choice for every question. The indicator shows its usual words.
- id: JRN-448
  steps: Replay the same batch twice, and send an older batch after a newer one.
  expected: Applied once. The newer answer is kept.
- id: JRN-449
  steps: Answer 5 questions, then refresh the page before the batch is sent; also close the tab and reopen.
  expected: All 5 answers are present after reload and on the server.
- id: JRN-450
  steps: Go offline for 60 s while answering 8 questions, then come back.
  expected: The player keeps working calmly. After reconnect, all 8 answers reach the server, with no sign-out.
- id: JRN-451
  steps: The server returns 503 / 429 with Retry-After for 20 s during answering.
  expected: The device retries after Retry-After with jitter, and every answer arrives. No error page.
- id: JRN-452
  steps: Answer the last question and press Submit within 200 ms; also let the timer run out with 3 unsent answers.
  expected: The graded result includes the final answers in both cases.
- id: JRN-453
  steps: Run the chaos suite (worker kill, 30% drop, offline, refresh, step-down if a replica set is available) with 200 students × 180 answers.
  expected: 0 lost answers, scores identical to the device's final state.
- id: JRN-454
  steps: Replay 1,000 TEST attempt streams through old and new code.
  expected: 0 score differences.
- id: JRN-455
  steps: Measure writes per paper and p95 save before vs after (4 workers, disposable DB).
  expected: Both ≤ before, numbers recorded in CAPACITY_10M.
- id: JRN-456
  steps: The owner opens the answer-loss audit for a TEST attempt; a student tries the same.
  expected: The owner sees the device-vs-server comparison (0 differences). The student gets 403.
- id: JRN-457
  steps: Full student journey (Phase 92 / 93 journey) at 390, 340 dark and 1440 dark; Witcircle suites; guards; speed; yarn build.
  expected: Same screens, words, testids and grading. Feed 42/42, inbound 31/31. Green except the inherited suites. Speed ≤ +5%. Spend 0.
