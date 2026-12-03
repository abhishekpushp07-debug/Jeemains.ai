# What the JEELIVE.AI app needs from the website (Solution button + High Chance 900 + Matched whole bank)
From the app project, 2 Dec 2026. The website owns every rule, time and number; the app only shows what the website
sends. Until this pack arrives the app builds nothing of Solution or High Chance 900 (not even with made-up data).
Please answer every point with the real field names, real JSON samples taken from the website code, and phone
screenshots of the website's own screens.

## A. Solution button during a test

### A1. A clear block on the attempt (`GET /attempts/{id}`)
1. Whether this paper offers Solution for this student, and if not, a reason code.
2. Per question: has a solution or not; locked (solution seen) or not; its 10 minutes used up or not.
3. The solution open right now (question id), that question's time left, the paper's total solution time left.
4. While a solution is open: the paper time left to show on the stopped clock.
5. `server_now` and a version number for the block.
6. With the switch Off, or for a student outside "test accounts only": the block says "no" (or is absent). The app
   shows nothing then.

### A2. The new end time in every answer that changes it
Open, close, answer save, question open (and anything else that moves `deadline`) must return the new `deadline`
and `server_now` in the same response.

### A3. Doors (method, path, body, response)
1. Open a solution: with a request key; the same key sent again returns the same result.
2. Close a solution.
3. One question's solution: correct answer, written or picture solution, saved AI solution.
4. Read the paper's solution state.

### A4. For apps already on phones (they do not know about solutions)
1. A light "time only" door: status, `deadline`, `server_now`. (Until then the app reads `GET /attempts/{id}` once
   before each automatic submit, inside its 0-10 s spread.)
2. A mark on an automatic submit, so the website can refuse one that arrives before the real end time and send back
   the new `deadline`.
3. Please keep the Solution switch off "all students" until the app build with the Phase 1 check is on the Play Store.

### A5. Every refusal: HTTP status, error code, fields, and the Hinglish sentence
Changing a locked answer · another solution already open · that question's 10 minutes used up · total time used up
and the paper submitted · not allowed in this paper · switch Off · no solution for this question · paper already
submitted.

### A6. What still works while a solution is open
The question-time door, question open (visit), Mark for review. Is answer save refused for every question?

### A7. Special cases
The get-ready minute, bonus questions, untimed Mistake retry ("Galtiyan dobara").

### A8. Pictures
Only after open, only that question's, through today's private picture route. Size and format.

### A9. Submit and result fields
Name of the "solution time over" submit mark; per question "seen during the test"; total count and minutes;
question time without solution time; a filter for "solution seen".

### A10. Time on a question
While a solution is open, should the app count that question as "on screen" in its time record (`timeline`)?

### A11. Live check
Both TEST accounts (…4281, …4282) in the "test accounts only" state of every switch on live.

## B. High Chance 900

### B1. Doors
1. Per subject: chapter list with counts (MCQ and numerical), and a list version.
2. Review without making a paper.
3. Make a weightage mock (request key).
4. "Sawaal khud chuno" (up to 75).
5. "My mocks": number, kind, Start / Resume / Result, in pages.
6. Counts: made, taken, best.
7. Coverage: out of 900, and per subject out of 300.
8. The chapter-wise switch state.

### B2. Refusals, with sentences and samples
A question removed · a chapter changed · a PDF removed · the list changed in between.

### B3. Fixed points
Names come from the website (Physics 300 / Chemistry 300 / Math 300). Please confirm in writing that today's Random
mock does not change.

## C. What the app already does (Phase 1, built)
- Before every automatic submit at 00:00 the app reads the paper once more; it submits only when the website's own
  clock says the end time has passed. More time there: the clock runs to the new end time.
- A refused answer save reads the paper again and takes its end time.
- No line or a busy website at that read: no submit, tried again later; answers stay on the phone.

## D. Matched, whole bank (added 3 Dec 2026)
Matching is the website's work only: upload of NTA and memory-based questions, the scan of the WHOLE bank (50 Mocks,
Wing Fire, Bloodline, Chapter-wise, High Chance, Student Choice, AITS), the "soul" match, picking the closest 4, and
publish. Our server only copies what is published (every 2 minutes, `GET /api/matched` doors as today) and the app only
shows it. Neither ever matches or estimates a count.

Checked on 3 Dec 2026 with no change: a published shift whose `ours` come from any part of the bank already reaches
today's app as it is (each `source` line, up to 4 of ours in the website's order, `question_id`, counts). So widening the
scan needs no app build. Please keep sending `source` (≤ 80 characters, e.g. "Wing Fire · Mock 7 · Q 12") for the apps
already on phones.

### D1. Places on each of ours (for coloured marks and counts)
For every question of ours: a list of places, each with a fixed key, the label to show, the paper or chapter, and the
question number. Proposed keys (please confirm or send yours): `mocks_50`, `wing_fire`, `bloodline`, `chapter`,
`high_chance`, `choice`, `aits`. A question asked in two places is sent ONCE with both places.

### D2. One bank id per question
The same permanent bank id on each of ours in Matched AND on every question inside every paper (Wing Fire, Bloodline,
Chapter-wise, High Chance, Student Choice, AITS), so the app can recognise the question in any paper.

### D3. Order and limit
Up to 4 of ours per JEE question, closest first, chosen by the website.

### D4. A small list for phones (Phase 3)
A light door: every bank id that matched, with its shift id and JEE question number, and a version, so a phone can read
it once when the app opens.

### D5. Solution rules
Write in the Solution doors whether opening the solution of the matched JEE question during a test counts as opening a
solution (stopped clock, our answer locked, 10-minute limit).

### D6. Real JSON samples
One shift with several places, and one question of ours that sits in two places.
