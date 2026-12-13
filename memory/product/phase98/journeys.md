# Phase 98 journeys · live-day control room

- id: JRN-489
  steps: The owner opens Super Admin › Live day at 390 and 1440, light and dark; a student opens the same address and calls its doors.
  expected: The owner sees the live counts, errors / slow, queues, cache hits and backup info (or "platform se nahi milta"). The student gets 403 and the page is not shown.
- id: JRN-490
  steps: Run a TEST 1,000-student rehearsal on a disposable DB with the dashboard open.
  expected: Counts are within 5% of the load tool's. Dashboard CPU ≤ 1%.
- id: JRN-491
  steps: Mid-rehearsal, turn on "Naye start roko".
  expected: New starts get calm copy. In-progress students keep answering and submitting, with 0 lost. Turning it off restores starts. Audited.
- id: JRN-492
  steps: Pause PDFs and share pictures; turn on "Analysis baad mein" and "Board baad mein".
  expected: Students see the calm states and the score as usual. Turning them off restores everything. Audited.
- id: JRN-493
  steps: Set the banner "Server par kaam chal raha hai, aapke answers safe hain"; clear it.
  expected: It shows to signed-in students within 30 s and goes away after clearing.
- id: JRN-494
  steps: Run the pre-open checklist for a TEST series day, once healthy and once with a missing picture and a visible key.
  expected: Healthy is all pass. The broken case fails on the picture and the key, each with a reason.
- id: JRN-495
  steps: After close, run the post-close checklist; extend a day by 15 minutes with a reason.
  expected: Submitted vs started, queue empty and release set are shown. The extension applies to that day only and is audited.
- id: JRN-496
  steps: Run the daily integrity check on clean data, then with one injected mismatch.
  expected: 0 mismatches, then exactly that one listed.
- id: JRN-497
  steps: Check the alerts with the email switch Off; read the runbook in Super Admin.
  expected: In-app alerts appear and no email is sent. The runbook is plain Hinglish.
- id: JRN-498
  steps: With every switch Off, run the full student journey; run Phase 93–97 suites, guards, speed and yarn build; run p92_journey.py with no arguments.
  expected: Byte-identical behaviour. Green except the inherited suites. Speed ≤ +5%. p92_journey runs on its own.
