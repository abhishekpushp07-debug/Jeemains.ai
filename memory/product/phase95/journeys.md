# Phase 95 journeys · submit, grading, results

- id: JRN-458
  steps: Submit and open results with no opt-in (JeeLive profile, old client) on a disposable DB.
  expected: Byte-identical to before.
- id: JRN-459
  steps: An opted-in NeetLive student submits; capture the timing; submit again (double tap / retry).
  expected: A fast receipt. The second submit returns the same receipt. One attempt, one grade.
- id: JRN-460
  steps: Open the result immediately after submit.
  expected: "Result taiyar ho raha hai…" briefly, then the score and subjects appear with no reload. Same numbers as before.
- id: JRN-461
  steps: Measure the first result response size for a 180-question attempt; open analysis, PDF and share picture twice.
  expected: The first response ≤ 60 kB. Analysis, PDF and share are built once, then served from cache. The content is the same as before.
- id: JRN-462
  steps: Kill a grading worker mid-job (disposable DB).
  expected: The job resumes and the score is identical.
- id: JRN-463
  steps: Run a storm of 1,000 submits in 60 s, 4 workers.
  expected: p95 receipt ≤ before. Everything is graded within 120 s. 0 lost, 0 double-graded.
- id: JRN-464
  steps: Grade 1,000 TEST attempts old vs new.
  expected: 0 score differences.
- id: JRN-465
  steps: The owner corrects one key on a TEST paper with 200 attempts.
  expected: The owner sees regrade progress. Students see the old result until the new one is ready, then the corrected default with the original one tap away.
- id: JRN-466
  steps: An attempt's window closes with the device closed; a series day before and after release.
  expected: The server auto-submits and grades. The series result is hidden until release, then shown.
- id: JRN-467
  steps: A student asks for a PDF 7 times in a minute; open My Tests with 300 TEST attempts.
  expected: Calm limit copy after 5 PDFs. My Tests pages quickly.
- id: JRN-468
  steps: Full journey at 390 / 340 dark / 1440 dark; Witcircle suites; Phase 94 suites; guards; speed; yarn build.
  expected: Same screens, words, testids and numbers. Feed 42/42, inbound 31/31. Batch / chaos suites green. Speed ≤ +5%. Spend 0.
