Paste this into the website job:

---
App side: the in-paper Solution button is built and tested in the app preview against your pack v7 (34 JSON
samples). Nothing new is needed for High Chance or Matched right now. Only 3 small things:

1. On live, please confirm the Solution code (commit 8310a90 or later) is deployed, and set the Solution switch to
   "test accounts only" for 9000004281 and 9000004282. Keep "all students" Off until the new app build is on the
   Play Store.
2. One real JSON sample of the solution content door where `ai_solution` has text (in pack v7 it is `null` in
   04_solution_open.json and 06_solution_content.json). Also one sample where the question has only images and no
   written solution, if such questions exist.
3. Please do not rename or remove any field or refusal code from pack v7 (`offered`, `version`, `has`, `locked`,
   `time_over`, `total_left`, `paper_left`, `until`, `ends_paper`, `deadline`, `server_now`, `answer_locked`,
   `solution_open`, `not_yet_ended`, `switch_off`). Adding new fields is fine.
---
