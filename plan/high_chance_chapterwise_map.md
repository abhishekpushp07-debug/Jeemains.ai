# High Chance 900 chapter-wise: the website's doors, read from its code and its LIVE answers (4 Dec 2026)

Source: website repo `abhishekpushp07-debug/Jeemains.ai` main @ 52ba500 (backend/tejas/hc_cw.py, hc_mine.py, hc_coverage.py,
hc_weight.py, hc_switch.py, high_chance.py) and live jeelive.ai read on TEST 9000004282 (GETs and the review door, which makes no
paper). Real answers saved in `plan/samples/hc_*.json` (the chapter list trimmed). Nothing in the app is built from this yet.
The app reaches every door through its proxy `/api/jl/...` with the student's own session (as for `/high-chance/papers` today).

## Live state on 4 Dec 2026 (TEST 9000004282)
- Bank: Physics open 300, Chemistry open 286, Mathematics open 291; 75 at most; minutes per question 2.4 / 1.6 / 3.2.
- Chapter-wise switch: open for this TEST account (`{"open": true}`). The switch has three states on the website: Off / only the
  test account / all students. What a normal student sees cannot be read from here (only TEST accounts are used).
- Chapters: Physics 20 (300 questions), Chemistry 20 (286), Maths 14 (286), none without a chapter.
- NOTE for the website: the bank says Maths 291, the chapter list and coverage say 286 (5 questions apart, `without_chapter` 0).

## 1. Is chapter-wise open? — `GET /high-chance/chapterwise/open?exam=jee-main`
- Always 200: `{"open": true|false}` (so a closed page makes no failed call). Another exam: 422 "Is exam ke liye High chance abhi nahi hai."
- App rule: show the "Chapter-wise" button only on `open === true`; anything else (false, failure, unknown) = today's page.

## 2. Chapters — `GET /high-chance/chapters?exam=jee-main`
- `{exam, revision, max_questions: 75, minutes_per_question: {Physics, Chemistry, Mathematics}, subjects: [{name, short,
  without_chapter, chapters: [{key, name, mcq, numerical, total, ids: [question ids in list order]}]}]}`.
- Only open subjects are listed. `short` is "Physics" / "Chemistry" / "Maths".
- Closed switch: 403 "Chapter-wise abhi shuru nahi hua."
- `revision`: the list's version (20 today). The app keeps the ticks per student and refreshes when `revision` changes.

## 3. Review, no paper made — `POST /high-chance/chapterwise/review`
Ask (`CwAsk`): `{exam, mode: "weightage" | "chapter_pick", chapters: [{subject, key}] (1..300), total | counts, more:
[{subject, key}], question_ids}`.
- Weightage: exactly ONE of `total` (whole paper shared by weightage) or `counts` ({Physics, Chemistry, Mathematics}, each subject
  among its own ticked chapters); `more` = the "Zyada ×2" chapters (twice the weight, at least 1 each).
- Khud chuno (`chapter_pick`): `question_ids` only (≤ 75, from the ticked chapters), no total / counts / more.

Answer: `{mode, rows: [{subject, key, name, have, n, more, new, again}], count, counts: {Physics, Chemistry, Mathematics},
maximum (count × 4), minutes (≤ 180), revision}` — `new` = questions he never had, `again` = repeats.

Refusals (real answers, envelope `error.code` / `error.message`):
| case | status | sentence |
|---|---|---|
| a ticked chapter is no longer in the list | 409 | Chune hue chapters ki ginti abhi badli hai. Nayi ginti dekh kar dobara banao. |
| weightage with question_ids, or Khud chuno with a count / Zyada | 422 | Weightage mein sawaal khud nahi chunte, aur "Khud chuno" mein ginti ya "Zyada" nahi. Page dobara kholo. |
| a picked question is no longer in the list | 409 | Chune hue sawaalon mein se kuch ab is list mein nahi hain. List dobara kholo. |
| more asked than the ticked chapters have | 422 | Chune hue chapters mein itne sawaal nahi hain (28). Ginti kam karo ya aur chapters chuno. |
| more "Zyada" chapters than questions asked | 422 | "Zyada ×2" wale 2 chapters hain; is hisse mein kam se kam 2 sawaal chahiye. |
| nothing asked | 422 | Kam se kam ek sawaal maango. |
| a subject counted with none of its chapters ticked | 422 | Chemistry ka koi chapter nahi chuna. |
| a subject closed | 422 | {Subject} ke high chance sawaal abhi nahi khule hain. |
| switch closed | 403 | Chapter-wise abhi shuru nahi hua. |
| **76 or more** (`total` > 75) | 422 `validation_error` | "Request fields or values do not match this operation's contract." — English, no Hinglish sentence |

App consequence: the app must never send more than 75 (its own stepper stops at 75, as the Random sheet does today); if the
generic contract error ever arrives, show the app's own plain sentence. NOTE for the website: please give `total > 75` the
Hinglish "Ek mock mein 75 se zyada sawaal nahi ho sakte." like the Random door.

## 4. Make the mock — `POST /high-chance/chapterwise/papers`
Ask = the review's ask + `request_key` (same key for every retry) + `expected: [{subject, key, n}]` (the rows he saw).
- `{set_id}`; the same key again returns the same `set_id` (never two mocks).
- The counts changed since the review he saw: 409 "Chune hue chapters ki ginti abhi badli hai. …" → the app shows a fresh review.
- Too many today: 429 "Aaj bahut High chance mock ban gaye ({n}). Kal naya mock bana sakte ho."; bad key: 422 "Mock ban nahi paaya. Dobara try karo."
- The paper then opens like any High Chance mock (`/set/{id}`), label "Chapter-wise".
- NOT called from here (it writes); the first real call is the app's own TEST-account check when the screens are built.

## 5. "Mere High Chance mocks" — `GET /high-chance/my-mocks?exam=jee-main&page=N&per_page=12` (≤ 50)
`{exam, items: [{number, paper_id, title, kind ("Random" | "Subject" | "Weightage" | "Khud chuno"), mode, questions, maximum, minutes,
chapters, subjects: {Physics: n…}, created_at, state ("start" | "resume" | "result"), attempt: {id, status ("active" | "expired" |
"completed" | "grading"), deadline} | null, score, best, tries}], page, per_page, total, pages, counts: {made, taken, best: {number,
paper_id, score, maximum, percent} | null}, server_now}`.
- Newest first; `number` = the order it was made (#1 = first). Mocks made on the website and in the app are both here.
- Behind the same switch (403 "Chapter-wise abhi shuru nahi hua.").
- Live today on TEST …4282: 1 mock (#1, Random, Physics 30, result, score −2).

## 6. Coverage — `GET /high-chance/coverage?exam=jee-main`
`{exam, subjects: {Physics: {total, seen, percent}, …}, all: {total, seen, percent}}` — percent rounded down, 1% as soon as one
came, 100% only when all came. Live: Physics 30 of 300 (10%), all 30 of 872 (3%). Behind the same switch.
- The owner's words "900 में से": the website's `all.total` is 872 today; the app shows the website's number, never 900 by itself.

## 7. What stays as it is
- `/high-chance/bank`, `/high-chance/subjects/{S}/questions` (through our server) and `POST /high-chance/papers` (Random /
  Sawaal khud chuno) — today's High Chance pages are untouched.
- My Tests, results and the player: a chapter-wise mock is an ordinary High Chance paper.

## 8. App pockets when the owner says go (each its own small file, nothing in today's pages moves)
1. A reader for doors 1, 2, 5, 6 (unknown or odd answers = closed / nothing shown).
2. The "Chapter-wise" button on the High Chance page, only on `open === true`.
3. Chapter ticks (search, "Sab chuno", MCQ / numerical counts), kept per student, refreshed on a new `revision`.
4. Weightage (total or per subject, "Zyada ×2") and Khud chuno (≤ 75), then the review box from door 3.
5. "Haan, mock banao" with request key + expected, 409 → fresh review.
6. "Mere High Chance mocks" + counts + coverage.
7. TEST-account check of every door and refusal above, then all old checks.
