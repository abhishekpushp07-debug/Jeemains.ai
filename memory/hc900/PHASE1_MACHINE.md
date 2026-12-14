# High Chance — new Phase 1 "Machine se kaato" + two buttons + Tag Bank (2026-12-04, preview only, NOT deployed)

Owner: "AI read compulsory kyu kr diye button do mai dabaunga." → AI is now a choice. Plan: `/app/plan/plan.md` (top), Phase 1.

## What was built
- `backend/tejas/hc_label_read.py` (pure, no DB, no AI): label books (PHY-/CHE-/MAT-…). Page kinds: index (header says index) › key (capital
  QUESTION + KEY + PAGE/RESULT) › solution (header says solution) › question (a label row carries a type word: MCQ / Numerical …) ›
  "Answer …" → solution › labelled → question. Question = label to next label/UNIT; crop stops 0.016 above the next label, never above
  its own last line; the last one on a page keeps +0.02. Page furniture (a line repeated, digits aside, above the first label on ≥3 and
  ≥30% of question pages, e.g. "Questions 006–007", "Choose one option…") is ignored; anything else above the first label, after a
  question that ended low (>0.8) on the previous page, becomes that question's second box (+ missing options). Key read by its own
  column headers (RESULT/PAGE never the key; PAGE strict digits; Unicode minus). Solutions from PAGE; two on one page split at their
  labels (own answer, own crop). Printed answer: "(X)" within 160 chars after "Answer" (not "Answer key", any case); numerical = number
  after the last "=" on the Answer line. Chapter: UNIT heading, else the book's index → official NTA unit. Every key-table label with no
  cut question is held: "Key mein hai, sawaal nahi mila" (card: `in_key`, `missing`).
- `backend/tejas/hc_label.py`: worker (step 1 reads all page text + saves `hc_card`; not understood → `failed` + why + points to AI;
  step 2 cuts through `hc_whole.keep`) and door POST `/api/admin/high-chance/{exam}/pdfs/book/{id}/read-with-ai` (owner, revision,
  only a machine book that failed with card.ok false; same book switches to AI from page 1; audited).
- `hc_whole.py`: hand-off at the top of `step` when `payload.hc_reader == 'machine'`; `question_of` adds `source_label`, `read_by`
  'machine'/'ai'; held rows keep `label`; one more `fence()` just before the list write.
- Upload door (`book_models.UploadInput.hc_reader` 'ai'|'machine', default 'ai'; `book_imports`): machine only with `hc_whole`,
  own place `high-chance:<subject>:cut` (AI keeps `:whole`). Ordinary uploads unchanged.
- `high_chance.machine_books_of/whole_of`: rows carry `reader`, `card`, fix rows `label`.
- `backend/tejas/hc_tagbank.py`: POST `/api/admin/high-chance/{exam}/{subject}/tag-bank?revision=&dry=&book=` (.xlsx ≤10 MB, sheet
  "Question Tags"): by printed label → chapter (fills empty only; a printed chapter is kept, the difference reported; Primary → Secondary
  → plain-name equivalents: Organic basic principles, Amines, Carboxylic acids, Centre of Mass → Rotational Motion), tag = Primary topic,
  score = Difficulty /100 → level by `matched_rubric.level` (the bank's written band is never read). Blank cells keep what the question
  has; a label written twice is left out and named; labels in 2+ books → owner picks the book. Dry run first, then Lagao; audited.
- Frontend: `HcMachine.js` (two buttons `hc-admin-upload-machine` / `hc-admin-upload-ai` share hidden `hc-admin-upload-file`, default
  'ai'; samajh-card `hc-admin-card-{id}`; `hc-admin-book-ai-{id}`), new `HcTagBank.js` (`hc-tagbank-*`), `HcAdmin.js` mount + wording,
  `uploadBook.js` (`reader`), `highchance.css` (.hc-two, .hc-card). Registered in `server.py`, `route_contracts.py` (incl. upload list).

## Verified (isolated test DBs only; customer data never touched)
- Owner's REAL Physics PDF (502 pages): 300 sawaal (240 MCQ + 60 numerical), 300 key, 300 solution, 300 ready, 0 held, pages
  question 3–157 / key 158–169 / solution 170–469 / index 470–502, ~2 min, no AI. 265 chapters printed; 35 (in 001–100) have none in
  the book → the owner's REAL Tag Bank fills all 35 (0 conflicts, 0 format mismatches) → all 300 with chapter, topic, score, level.
  Crops looked at by eye (PHY-001, 007, 081, 150, 233 and solution page 250).
- Suites: hc_label324 28/28, hc_label_real324 11/11, hc_tagbank324 14/14, hc_label_read_t1_325 10/10, hc_tagbank_t1_325 7/7
  (testing agent probes), ui_hc_label324 19/19; regressions: hc_whole322 17, hc_ai_read322 14, hc_remove318 87, hc_upload311 32,
  hc_mine322 31, hc_chapters319 54, hc_cw320 67, hc_gaps320 24, hc_weight320 14, hc_cov321 18, hc_where317 29, book_publishing_iso170
  105, pytest t1_323 30, ui277 46, ui318 23, ui323 27. `hc_machine308` 1/5 is SUPERSEDED (its header says so).
- Independent review: `/app/test_reports/iteration_325.json` (1 HIGH + 9 minor; all fixed and re-run, see above).
- Runners: `tests/runners/hc_reg324.sh` (backend chain), `hc_ui_reg324.sh` (4 walks), `hc_ui_label324.sh`. Real files for checks:
  `/root/hc/physics.pdf`, `/root/hc/tagbank.xlsx` (downloaded owner uploads, not in the app).

## Known / not done
- Chemistry and Maths books not seen yet (assumed same layout; their samajh-card will tell).
- A numerical question cut from a PDF shows "(sirf picture)" in the owner list: the shared `choice.listed` rule, unchanged.
- Live: owner re-uploads Physics/Chemistry/Maths with "Machine se kaato" after a deploy, then the Tag Bank per subject.
