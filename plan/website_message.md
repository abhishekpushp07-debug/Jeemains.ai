Paste this into the website job:

---
The JEELIVE.AI app will show the Solution button (JEE Main practice tests, not AITS) and High Chance 900 exactly as
the website runs them. The app decides nothing itself. Before building, the app needs a pack from you. The full list
is in the app project at `plan/app_requirements_for_website.md`; in short:

1. Solution: the block on `GET /attempts/{id}` (offered or not and why; per question: has solution, locked, 10 minutes
   used; open solution and its time left; total left; stopped-clock time; `server_now`; version), the open / close /
   solution / state doors with a request key, and the new `deadline` + `server_now` in every response that moves it.
2. For apps already on phones: a light "time only" door, and a mark on automatic submits so an early one can be
   refused with the new `deadline`. Keep the Solution switch off "all students" until the new app build is on the
   Play Store.
3. Every refusal: status, code, fields and the Hinglish sentence. Real JSON samples from the website code, and phone
   screenshots of the website's screens.
4. High Chance 900: chapter lists with counts and version, review, weightage mock, "Sawaal khud chuno" (75), my mocks,
   counts, coverage (900 / 300 per subject), the switch state, refusals with sentences. Random mock unchanged.
5. Both TEST accounts (…4281, …4282) in "test accounts only" on every switch on live.

6. Matched, whole bank: matching stays on the website only (scan of the whole bank, "soul" match, closest 4,
   publish). Today's published shift already reaches the app with any `source` line (checked). Please add: places
   per question of ours (fixed key, label, paper or chapter, question number; one question once with all its
   places), one permanent bank id on every question in Matched and in every paper, up to 4 closest first, later a
   small "matched bank ids" door for phones, and say whether opening a matched JEE question's solution in a test
   counts as opening a solution. Real JSON samples please. Keep sending `source` for old apps.

Already done in the app: before every automatic submit at 00:00 it reads the paper again and submits only if the
website's end time has really passed. Leaving a test and coming back now shows "Resume attempt".
---
