> App project ki "JEELIVE_Website_Work_List.md" (updated 30 Nov 2026), Owner ke diye download link se 30 Nov ko padhi gayi aur yahan rakhi gayi, taaki link band hone (2 Dec 2026) ke baad bhi rahe.
> Yeh copy ek text-nikalne wale tool se bani hai; shabd wahi rakhe gaye hain. Asli file app ke GitHub (branch App) par `handoff/website_work/JEELIVE_Website_Work_List.md` hai; farq dikhe to wahi sahi hai.
> Is file mein koi number, key ya PIN nahi hai.

# JEELIVE.AI: everything the jeelive.ai website still has to build or answer for the app (updated 30 Nov 2026)

(Owner: forward this whole file to the website project's chat, or attach it there. It replaces the list of 28 Nov 2026,
which stays in the GitHub history. Everything of that list is carried in here; nothing was dropped.)

## Read this first

1. **The website owns the questions, papers, attempts and results.** The app only asks for them and shows them.
2. **After the next store build, phones get no app update until July 2027.** Every door shape in this list has to be
   agreed before that build. The app's own server can still follow a changed name or shape (with the owner's Publish);
   a screen on a phone cannot change.
3. **Live checks use TEST accounts only.** The owner gives their numbers privately, never in a file. The owner's own
   account is only read, never written with.
4. **Nothing is ever deleted.** Taking something back means no longer listing or publishing it.
5. **Each line here is short. The detail note named under it is complete.** Where the two could differ, the note wins.

## Deadlines

| By | What | Items |
| --- | --- | --- |
| 9 Dec 2026 (the All India series starts) | whole-series leaderboard; AITS analysis | 9.1, 9.2 |
| 20 Jan 2027 (first JEE Main shift) | Matched; 2027 Jan Attempt list | 7.1–7.3, 8.1 |
| The store submission | account deletion | 1.1 |
| The store build | every door shape agreed | all |

## Counts

- **13 features, 42 lines.**
- **Done: 4** (1.5, 2.4, 3.5, 10.4). **Nothing to build: 2** (12.2, 13.3).
- **Open: 36.** Two of them only ask you to confirm (12.1, 13.2).
- **Waiting for the owner: 13 decisions** (Part 4a), plus the smaller questions of Part 4b.

## How the status was found

- **"Live, 29 Nov 19:41 UTC"** (30 Nov in India): read on live jeelive.ai through the app's server with a TEST account.
  One sign-in, then reads only (GET). Nothing was started, answered, saved, made or submitted. The script is
  `tests/website_list_peek.py` in the app project.
- **Doors that can only be checked by writing** (making a paper, for example) were not tried. Their status comes from
  the latest record, and the date of that record is given.
- **"Live website code"**: seen in the JavaScript that jeelive.ai serves (read on 29 Nov 2026). Not opened, not clicked.
- **"Not checked"**: nobody on the app side has seen it.

## Where the details are

On the app project's GitHub, after the owner presses "Save to GitHub" (earlier notes were saved on the branch `App`):

| File | What it holds |
| --- | --- |
| `handoff/website_work/JEELIVE_Website_Work_List.md` | this list |
| `handoff/website_work/JEELIVE_High_Chance_Handoff.md` | High chance (block 5) |
| `handoff/website_work/JEELIVE_Random_Sawaal_Handoff.md` | Random sawaal, "Zyada ×2", a chapter's own count (block 3) |
| `handoff/website_work/JEELIVE_Tags_Pipeline_Handoff.md` | four levels and the tags pipeline (block 6) |
| `handoff/website_work/JEELIVE_2027_Jan_Attempt_Note.md` | 2027 Jan Attempt (block 8) |
| `handoff/website_work/JEELIVE_Rank_Matched_MyTests_Handoff.md` | Rank, Matched mocks, My Tests, chapter questions |
| `handoff/feature_book/BOOK.md` (and the PDF beside it) | the Feature Book, version 8: every part, every door (Part 7.2) |
| `memory/APP_REPLY_V5.md`, `memory/WEBSITE_AITS_ANALYSIS_NOTE.md`, `memory/WEBSITE_SERIES_RANK_NOTE.md`, `memory/WEBSITE_OFFLINE_NOTE.md`, `memory/WEBSITE_MISFIRE_MOCK_NOTE.md`, `memory/CHAPTER_QUESTIONS_DECISION.md` | the earlier notes, where a line below names them |

A door below is written without its beginning: `GET /api/auth/me` is `GET https://jeelive.ai/api/auth/me`.

---

## PART 1 to 3: the website's work, feature by feature

Every line has the same labels: **What to build · Status · When it is done, the app… · Deadline** (only when there is
one) **· Full detail.** Inside a block, the most urgent line comes first.

### 1. Account and sign-in

**1.1 A way to delete an account**
- What to build: any shape. Either the student's own request with phone and PIN, or a call from the app's server.
- Status: no such door on the website (record of 28 Nov; not tried today). Today the app erases its own data at once,
  and the owner deletes the website account by hand within 30 days, from the app's owner panel.
- When it is done, the app… finishes a request in one step. That needs a small change on the app's server.
- Deadline: before the store submission (Google Play and the App Store ask for it).
- Full detail: Feature Book Part 6.5.

**1.2 Two test students**
- What to build: two test students (phone and PIN) given to the owner, kept out of leaderboards and exports. Or: keep
  the TEST accounts the app side made out of them (the owner sends their numbers privately).
- Status: not given by the website. The app side made its own TEST accounts on live through the normal sign-up
  (29 Nov). Whether the website keeps them out of leaderboards and exports: not checked.
- When it is done, the app… needs nothing. Writes (papers, names) can be tested without touching real students' lists.
- Full detail: `memory/APP_REPLY_V5.md` Part 9.

**1.3 "Meri details" kept with the account**
- What to build: `GET /api/profile/rank-details` → `{ "rank_details": <rank.profile.v1 shape> | null, "at": <ms> }`.
  `PUT` with the same body → the same answer. `null` with an `at` = removed. The newer `at` wins. One per account,
  phone and browser.
- Status: not built (live, 29 Nov 19:41 UTC: 404).
- When it is done, the app… keeps the details in step by itself, without a new build, in app versions that hold this
  (today the preview only). Until then they stay on the phone.
- Full detail: `memory/APP_REPLY_V5.md` Part 3.

**1.4 Answers about load**
- What to build (answers, not code): a limit by address? How many requests a second were tested? Where and when may a
  load test run? Do you count `X-Forwarded-For` from the app's server? Please do not limit the app's server by its
  address (it is not fixed). The app side proposes a shared secret header, for example `X-JL-Relay: <secret>`, given by
  the owner to both sides as a secret.
- Status: not answered (records of 28 Nov).
- When it is done, the app… can measure for 1 lakh students at once. The header is a small change on the app's server.
- Full detail: `memory/APP_REPLY_V5.md` Parts 6 and 7; Feature Book Parts 7.3 and 7.6.

**1.5 `display_name` in the sign-in answers**
- What to build: in the user of `POST /api/auth/phone`, `POST /api/auth/phone/signup`, `POST /api/auth/refresh` (when
  it sends the user) and `GET /api/auth/me`: the name as kept, or `null`. Always there. Never "Learner XXXXXXXX".
- Status: **done, live** (29 Nov 19:41 UTC): there in sign-in and in `auth/me`, `null` for an account without a saved
  name. `auth/refresh` was not checked.
- When it is done, the app… shows the right name everywhere, by itself.
- Full detail: `memory/APP_REPLY_V5.md` Part 1.

### 2. Chapter-wise tests

**2.1 Time by the subject rule, 180 minutes at most**
- What to build: for every published JEE Main chapter-wise test, `rules.minutes` = its question count × the minutes
  of its subject (Physics 2.4, Chemistry 1.6, Mathematics 3.2), rounded **up**, **never more than 180**. A whole
  number. It changes when the count changes. A running attempt keeps its deadline.
- Status: not done (live, 29 Nov 19:41 UTC: all 81 tests have 60 minutes).
- When it is done, the app… shows the new time by itself. Student Choice's sentence about chapter-test time also
  changes by itself.
- Full detail: Feature Book Part 1.8.

**2.2 The new chapter questions (150 a chapter)**
- What to build: each question in its **real chapter**. Only if that cannot be done well: three groups of 50, named
  like "Organic mix 1", "Organic mix 2", "Organic mix 3". Each is an ordinary chapter-wise paper
  (`test_kind: "chapter"`). Tell the app side which way, and the names.
- Status: not started (the owner's decision is saved; no answer from the website yet).
- When it is done, the app… shows them by itself.
- Full detail: `JEELIVE_Rank_Matched_MyTests_Handoff.md` 13.5; `memory/CHAPTER_QUESTIONS_DECISION.md`.

**2.3 Class 11 / Class 12 on each chapter**
- What to build: `"class_level": 11 | 12 | null` on every chapter row, **following the app's list**:
  - Physics 11: 01–15 · Physics 12: 16–30
  - Chemistry 11: 01–08, 15, 16, 17 · Chemistry 12: 09–14, 18–23 · Chemistry null: 24 Miscellaneous
  - Mathematics 11: 01–17 · Mathematics 12: 18–27

  If a chapter looks wrong, say which: the owner decides and both lists change together. Until it exists, tell the app
  side **before** a chapter-wise test is renamed, added, merged or removed.
- Status: not built (live, 29 Nov 19:41 UTC: 0 of 81 rows carry it).
- When it is done, the app… needs a small app change to read it. Until then it uses its own list.
- Full detail: `memory/APP_REPLY_V5.md` Part 2.

**2.4 100 rows a page**
- What to build: `per_page=100` on the chapter list. Without `per_page`, keep 12 and the right `pages`.
- Status: **done, live** (29 Nov 19:41 UTC: Physics 30, Chemistry 24, Mathematics 27 rows on one page each).
- When it is done, the app… needs nothing. It already sends it.
- Full detail: this list (line A7 of 28 Nov).

### 3. Student Choice

**3.1 Random sawaal: one word on door A, one mode on door C**
- What to build: `"shuffle": true` on `GET /api/choice/bank?exam=jee-main`. `POST /api/choice/papers` with
  `"mode": "shuffle"`, `counts` (all three subjects, sum 1 to 75) and `chapters` (the chapter-wise test ids the student
  ticked, for each subject with a count). Random inside the ticked chapters. The 422 sentences of the note. The paper:
  `test_kind: "choice"`, +4 / −1 / 0, minutes from `counts`, rounded up, **not** cut at 180. The same `request_key` =
  the same paper.
- Status: not built. Live, 29 Nov 19:41 UTC: door A has no `shuffle`. Record of 29 Nov: door C with `"mode": "shuffle"`
  answers 409 "Paper banana abhi band hai."
- When it is done, the app… opens "Random sawaal" by itself within 2 to 4 minutes, in app versions that hold the screen
  (today the preview only). Please send `true` only when door C works on that same server.
- Full detail: `JEELIVE_Random_Sawaal_Handoff.md` Parts 1 to 3 and 7.

**3.2 "Zyada ×2"**
- What to build: `"shuffle_more": true` on door A. On door C (mode `shuffle`), the optional `more`: for a subject, its
  "Zyada ×2" chapter ids. Weight 2 for their questions, 1 for the others, drawn one at a time without putting back,
  inside one subject only. New questions first still wins. Please send a count from a test with it (for example 2,000
  papers drawn).
- Status: not built (live, 29 Nov 19:41 UTC: door A has no `shuffle_more`).
- When it is done, the app… shows the "Zyada ×2" chip by itself, as in 3.1.
- Full detail: `JEELIVE_Random_Sawaal_Handoff.md` 10.1 to 10.4 and 10.7.

**3.3 A chapter's own count**
- What to build: `"shuffle_exact": true` on door A. On door C, the optional `exact`: for a subject, chapter id → its own
  count (1 or more). Exactly that many from that chapter. The four 422 sentences of the note.
- Status: not built (live, 29 Nov 19:41 UTC: door A has no `shuffle_exact`).
- When it is done, the app… shows − / + on every ticked chapter by itself, as in 3.1.
- Full detail: `JEELIVE_Random_Sawaal_Handoff.md` 10.1 to 10.3.

**3.4 New questions first**
- What to build: in Random sawaal, "new" = a question the student has not had in a Student Choice paper they
  **started**. Take the new ones first. Only when they are not enough, the rest from the old ones, seen longest ago
  first. Never refuse a paper because questions repeat.
- Status: not checked (it is the website's own draw; no shuffle paper can be made yet).
- When it is done, the app… needs nothing. Its screen already says so.
- Full detail: `JEELIVE_Random_Sawaal_Handoff.md` Part 1 rule 4 and Part 3.3.

**3.5 Doors A, B and C (pick and random)**
- What to build: nothing more.
- Status: **done, live.** Live, 29 Nov 19:41 UTC: door A `pick`, `random` and `misfire` true, `max_questions` 75. Door
  B (`GET /api/choice/chapters/<chapter test id>/questions?page=1`) 200, 50 questions a page, no options. Record of 29 Nov: door C made a random mock and a picked paper for a TEST
  account; the same `request_key` gave the same paper.
- When it is done, the app… needs nothing.
- Full detail: Feature Book Part 1.6.

### 4. Misfire Mock

**4.1 Two small open points**
- What to build: (a) the 409 sentence for a mock already made, "Yeh mock pehle hi ban chuka hai…": the app side asked
  you to add "Misfire ke Mock tab mein dekho". (b) An answer: after the website changed its production database on
  28 Nov, did old students keep their `user.id`?
- Status: (a) not checked. (b) not answered in the app side's records.
- When it is done, the app… needs nothing. It shows the sentence as you write it.
- Full detail: `memory/WEBSITE_MISFIRE_MOCK_NOTE.md` Part 6.

Everything else of the Misfire Mock is done (Part 5).

### 5. High chance questions (JEE Main)

**5.1 Door 1: which subjects are ready**
- What to build: `GET /api/high-chance/bank?exam=jee-main` → `subjects` with `Physics`, `Chemistry`, `Mathematics`,
  each `{ "open": true | false, "count": <1 to 2000> }`, optional `max_questions` (1 to 75) and `minutes_per_question`.
  The same answer for every student. 404 = nothing ready. Open a subject only when doors 2 and 3 work for it.
- Status: not built (live, 29 Nov 19:41 UTC: 404).
- When it is done, the app… opens the subject's box by itself within 2 to 4 minutes, and the big button when all three
  are open, in app versions that hold the page (today the preview only).
- Full detail: `JEELIVE_High_Chance_Handoff.md` Part 2.

**5.2 Door 2: a subject's questions, without options**
- What to build: `GET /api/high-chance/subjects/<Subject>/questions?page=1` → `pages` (1 to 8) and `items` with `id`,
  `number`, `type` (`mcq` / `integer`), `chapter`, `text`, `stem` pictures. 50 a page, as door B of Student Choice. **Never options, answer or
  solution.** Pictures https, open without cookies, valid 24 hours or more.
- Status: not built (live, 29 Nov 19:41 UTC: 404 for Physics).
- When it is done, the app… lists them by itself under "Sawaal khud chuno".
- Full detail: `JEELIVE_High_Chance_Handoff.md` Part 3.

**5.3 Door 3: make the mock**
- What to build: `POST /api/high-chance/papers`, the student's own request. Mode `random` with `counts` (any three whole
  numbers from 0, sum 1 to 75), or mode `pick` with one `subject` and 1 to 75 `question_ids`. The same `request_key` =
  the same `set_id`. The 422 sentences of the note. New questions first. The paper: `test_kind: "high_chance"`, +4 / −1
  / 0, minutes `min(180, ceil(P × 2.4 + C × 1.6 + M × 3.2))`, the question count never lowered, no leaderboard, owned by
  the student only.
- Status: not built (record of 29 Nov 16:07 UTC: 404; not tried today, because it is a write).
- When it is done, the app… makes the mock and opens its page. Its Dream College meter never counts it.
- Full detail: `JEELIVE_High_Chance_Handoff.md` Parts 4 to 6 and 10.

**5.4 The owner's place in Super Admin**
- What to build: for each subject, the owner's list of high chance questions (add, remove, order), each with its
  chapter, answer key and solution, and one "open" switch for each subject (what door 1 says).
- Status: not checked (the app side cannot see Super Admin).
- When it is done, the app… needs nothing.
- Full detail: `JEELIVE_High_Chance_Handoff.md` Part 7.

### 6. Four levels and question tags

**6.1 Each question's level in the Analysis**
- What to build: in `GET /api/attempts/<id>/analysis`, keep the three old keys for older phones: `easy`, `moderate`,
  `tough`, `unrated` (Extremely hard counted under `tough`), named "Easy", "Medium", "Hard", "Not rated" in
  `copy.levels`. Add `questions[].level` (`easy`, `medium`, `hard`, `extreme`) on **every question of a paper, or on
  none**, and `compare.by_level`. A question without a card = `medium`. `difficulty_source` `"paper"`, and
  `difficulty.unlock` = `null` for a paper rated from its cards.
- Status: not built. Live, 29 Nov 19:41 UTC, one finished chapter test: `level` on 0 of 38 questions, every old key
  `unrated`, `copy.levels` still "Moderate" and "Tough", `unlock` set.
- When it is done, the app… shows three levels on today's phones and four on the next build, by itself.
- Full detail: `JEELIVE_Tags_Pipeline_Handoff.md` Part 1, checks in Part 10.

**6.2 The chapter on every question, under one name**
- What to build: `questions[].topic` = the chapter, in the analysis **and** the result; `performance.has_chapters`,
  `chapters[]` and `weak[]` from those names. **One spelling of a chapter everywhere** (the default is without its
  number, "Redox Reactions"). JEE Main PYQ papers: real chapter names, or `has_chapters: false` (today "Previous-year
  paper"). Build saved analyses again when a chapter or a level is added later. The analysis under 1 second.
- Status: not built. Live, 29 Nov 19:41 UTC: the chapter test's analysis has `topic` on 0 of 38 questions. Record of
  29 Nov: "Biomolecules" in a Student Choice paper, "08 Redox Reactions" in a Misfire Mock.
- When it is done, the app… shows the chapter rows by itself.
- Full detail: `JEELIVE_Tags_Pipeline_Handoff.md` Parts 4.2 and 4.4; `memory/WEBSITE_AITS_ANALYSIS_NOTE.md` items 1 to 3.

**6.3 The tags door**
- What to build: `GET /api/question-tags/<set_id>`, no sign-in, 404 = no tags yet. Each question: `question_id`,
  `tags` (texts of up to 40 characters, or lists of up to 4), up to 3 `notes`, up to 2 `matched`. Up to 2 `cards` a
  paper. `updated_at`. For a paper that still gives a rank: list its tags only after its result is released. First on
  one TEST paper.
- Status: not built (live, 29 Nov 19:41 UTC: 404).
- When it is done, the app… shows tags after the app side checks the TEST paper and turns its switch on (the app's
  server, one Publish; no app update).
- Full detail: `JEELIVE_Tags_Pipeline_Handoff.md` Parts 7 and 10; Feature Book Part 9.4.

**6.4 The later tags pipeline (your Phase 3)**
- What to build: levels from the cards for chapter-wise tests; tags of a made paper under its own `set_id`; pointers
  from our questions to the JEE Main question they matched; door B never carries tags.
- Status: not started (records of 29 Nov; your own plan builds Phase 2 first).
- When it is done, the app… needs nothing more than 6.1 to 6.3.
- Full detail: `JEELIVE_Tags_Pipeline_Handoff.md` Parts 4 to 6.

### 7. Matched

**7.1 The two public doors**
- What to build: `GET /api/matched` → `{ "card": "auto" | "on" | "off" (optional), "shifts": [ { "id", "updated_at" } ] }`,
  published shifts only. `GET /api/matched/<shift id>` → `{ id, asked, updated_at, paper_id, items: [ { n, subject,
  chapter, jee, ours: [ … with source, tag, question_id ] } ] }`, 404 when not published. Shift ids like
  `2027-01-21-s1`. Pictures: https, open without sign-in, never expire. The same `updated_at` in the list and the
  shift. Limits: 200 shifts, 150 matched questions a shift, 4 of ours for one question. Never delete: take back.
- Status: not built (live, 29 Nov 19:41 UTC: `GET /api/matched` 404).
- When it is done, the app… fills the Matched pages by itself within 5 minutes at most (usually 3).
- Deadline: before 20 Jan 2027, with one rehearsal shift first (Home's card switched off).
- Full detail: Feature Book Parts 2.3, 2.4c and 2.5.

**7.2 One paper for each shift**
- What to build: "Make the paper" makes one ordinary paper of all our matched questions of the shift: every signed-in
  student can open it, +4 / −1 / 0, minutes by the subject rule rounded up, `test_kind: "matched"`. Each of ours gets
  its `question_id` (its id inside that paper) written in the shift.
- Status: not built (record; nothing in Matched answers yet).
- When it is done, the app… shows "Attempt all matched", and the JEE question under ours in the player and Solutions.
- Deadline: before 20 Jan 2027.
- Full detail: Feature Book Parts 2.4b and 2.7.

**7.3 The super admin page "Matched"**
- What to build: for every shift, the JEE questions that matched (number, subject, chapter, question, answer,
  solution), with 1 to 4 of ours from our own bank (`source`, `tag`, answer, solution); `asked`; "Make the paper";
  publish / take back; Home's card switch auto / on / off. The checks and warnings before publishing.
- Status: not checked (the app side cannot see Super Admin).
- When it is done, the app… needs nothing.
- Deadline: before 20 Jan 2027.
- Full detail: Feature Book Parts 2.4a, 2.8 and 2.9.

**7.4 The matching machine**
- What to build: the machine that pairs a JEE Main paper's questions with ours (your plan: the named pair and match %,
  the bar, matching from the Excel tags, the review desk).
- Status: built nowhere yet (records of 29 Nov).
- When it is done, the app… needs nothing. It sees only what 7.3 publishes.
- Full detail: `JEELIVE_Tags_Pipeline_Handoff.md` Part 6.1.

**7.5 The mocks list**
- What to build: a `mocks` list in the same `GET /api/matched` answer. Each mock: `id`, `number`, `title`, `paper_id`
  (`""` until made), `shifts` (the shift ids it was made from), `counts` (Physics, Chemistry, Mathematics, **each 0 to
  25, total 1 to 75**), `question_ids`, optional `minutes` (else the subject rule, 180 at most), `updated_at`. Its paper:
  an ordinary paper with `test_kind: "matched"`.
- Status: not built (live, 29 Nov 19:41 UTC: no Matched answer at all).
- When it is done, the app… fills the "Mocks" tab of the Matched page by itself at the app server's next read (every 2 minutes), in app
  versions that hold the tab (today the preview only). A mock that breaks a rule is not shown.
- Full detail: `JEELIVE_Rank_Matched_MyTests_Handoff.md` 13.2.

### 8. JEE Main 2027 Jan Attempt

**8.1 The shift paper list**
- What to build: `GET /api/shift-papers` (another path is fine: tell the app side). Without sign-in; with it, the
  student's own state. One row a shift: `shift`, `set_id`, `source` (`memory` / `official`), `count`, `of`, `minutes`,
  `maximum`, optional `levels` (`easy`, `medium`, `hard`, `extreme`: whole numbers from 0, at least one above 0, together
  no more than `count`), optional `title` and `note`, `updated_at`; signed in also `attempt`, `latest_result_id`,
  `attempt_count`, `first`. Optional `tile` and `notice` at the top. The paper: `test_kind: "shift"`, +4 / −1 / 0, 180
  minutes for a whole paper. A published paper's questions never change.
- Status: not built (live, 29 Nov 19:41 UTC: 404).
- When it is done, the app… shows the papers by itself within 5 minutes. A row without `levels` has no strip of
  levels and is otherwise fine.
- Deadline: before 20 Jan 2027, with one TEST paper on live first.
- Full detail: `JEELIVE_2027_Jan_Attempt_Note.md` Parts A to F; Feature Book Part 8.3.

### 9. All India Test Series

**9.1 The whole-series leaderboard, in the app and on the website's own series page**
- What to build: `GET /api/series/all-india-jee/leaderboard` and `?q=<name or Rank>`, signed in. The same envelope and
  rows as the day leaderboard, plus `days_counted`, optional `maximum`, and `days` in each row. Only live attempts of
  released days; a student's first attempt of a day; the same tie-break and names; never a phone number; **one handle
  per student for the whole series**. Answer 404 until the whole shape is ready.
- Status: not built (live, 29 Nov 19:41 UTC: 404).
- When it is done, the app… shows a "Poori series" tab with its Rank card and share card, by itself.
- Deadline: before 9 Dec 2026.
- Full detail: Feature Book Part 7.5; `memory/WEBSITE_SERIES_RANK_NOTE.md`.

**9.2 The AITS analysis**
- What to build: each AITS question's chapter and level from its card inside the analysis (6.1 and 6.2), from the
  first student on. Saved analyses built again when tags change. While `class.state` is `preparing`, the app asks again
  6 times, 2.5 seconds apart: have the class numbers ready inside that time at the peak, or send the analysis without
  them. The analysis under 1 second at the peak (a saved analysis, not built on every request).
- Status: not checked (the series starts on 9 Dec 2026; no AITS day has been held).
- When it is done, the app… needs nothing.
- Deadline: before 9 Dec 2026.
- Full detail: `memory/WEBSITE_AITS_ANALYSIS_NOTE.md`; `JEELIVE_Tags_Pipeline_Handoff.md` Part 6.3 (where the two
  differ on when a level shows, the later note, Part 6.3, holds).

**9.3 Optional: day by day, and a friend**
- What to build: `GET /api/series/all-india-jee/my-days`, and one handle per student (or
  `GET /api/series/all-india-jee/compare?with=<handle>`).
- Status: not built (live, 29 Nov 19:41 UTC: `my-days` 404).
- When it is done, the app… draws a lighter Rank graph and compares with a friend day by day.
- Full detail: `memory/WEBSITE_SERIES_RANK_NOTE.md`.

### 10. My Tests

**10.1 Optional: a filter by kind**
- What to build: honour `kind=<test_kind>` on `GET /api/my/tests`.
- Status: not built (live, 29 Nov 19:41 UTC: `kind=misfire` gave the same 11 rows as without it).
- When it is done, the app… opens each section's "Mere papers" line faster. Until then it filters on the phone.
- Full detail: `JEELIVE_Rank_Matched_MyTests_Handoff.md` 13.3.

**10.2 100 rows a page**
- What to build: `per_page=100` on `GET /api/my/tests` (today 12 a page).
- Status: not checked today (the TEST accounts have fewer than 12 rows). On 28 Nov it was ignored.
- When it is done, the app… needs nothing. It already sends it and reads every page either way.
- Full detail: `memory/WEBSITE_OFFLINE_NOTE.md` Part 4.

**10.3 A confirmation**
- What to build (an answer): is a row's `version` the number that changes when its result changes?
- Status: not answered in the app side's records.
- When it is done, the app… needs nothing, or a small change on the app's server if the answer is no.
- Full detail: `memory/WEBSITE_OFFLINE_NOTE.md` Part 4.

**10.4 The paper's kind on every row**
- What to build: nothing more. `test_kind` on every row (and on the paper, the attempt and the result): `chapter`,
  `pyq`, `series`, `choice`, `high_chance`, `matched`, `shift`, `misfire`, `full`.
- Status: **done, live** (29 Nov 19:41 UTC: on 11 of 11 rows of a TEST account, `chapter` and `misfire`; `choice` seen
  on 29 Nov).
- When it is done, the app… needs nothing.
- Full detail: `JEELIVE_Rank_Matched_MyTests_Handoff.md` 13.3.

### 11. PYQ pictures

**11.1 An empty part is a "try again", never an empty success**
- What to build: a picture part that cannot be filled answers 503 with `Retry-After`, never a `200` with no items, and
  is never cached at the edge. On the CDN part links, also `Access-Control-Expose-Headers: Retry-After`. Please confirm
  that a set's part links are the same for every student. The website's own result pages use the same routes.
- Status: your reply of 28 Nov said the 503 with `Retry-After` is built on your preview. Live: not checked (no TEST
  account has a PYQ attempt). The header and the confirmation: not answered.
- When it is done, the app… gets the pictures back by itself. It asks a part once more after a `Retry-After` of 20
  seconds or less.
- Full detail: `memory/WEBSITE_OFFLINE_NOTE.md` Parts 1 and 4; `memory/APP_REPLY_V5.md` Part 8.

### 12. Rank

**12.1 The website's own Rank page, from its preview to live**
- What to build: the Rank page like the app's (Cut off tool, "Meri details", rank entry) on live.
- Status: seen in the live website code (29 Nov: "Cut off", "Meri details", `rank/predict`, `rank/cutoff`). Not
  opened. **Please confirm** that it is live, and since when.
- When it is done, the app… needs nothing.
- Full detail: `memory/APP_REPLY_V5.md` Part 3; `handoff/JEELIVE_Rank_Mission_Website_Handoff/`.

**12.2 JEE Advanced and WBJEE**
- What to build: **nothing.** To show them on the website, call the app's own routes `/api/rank/x/adv/…` and
  `/api/rank/x/wb/…` (`meta`, `estimate`, `predict`, `college`, `branch`, `compare`). Keep the words "estimate,
  guarantee nahi", the sources, and that WBJEE's marks → rank comes from three public analyses.
- Status: built on the app's preview only. In production after the owner's next Publish.
- When it is done, the app… —
- Full detail: `JEELIVE_Rank_Matched_MyTests_Handoff.md` 13.1.

### 13. The website's own pages

**13.1 The differences in the owner's 10 screenshots**
- What to build: what your own guide lists (app against website).
- Status: not checked (the list is in your guide; the app side does not have it).
- When it is done, the app… needs nothing.
- Full detail: your own guide.

**13.2 The Rapid Fire button that opens Google Play**
- What to build: the button.
- Status: seen in the live website code (29 Nov: a "Rapid Fire · app on Google Play" link to the app's Google Play
  page). Not clicked. **Please confirm** that it is live, and since when.
- When it is done, the app… needs nothing.
- Full detail: Feature Book Part 5.3.

**13.3 Chapter-test time and the whole-series leaderboard on your own pages**
- What to build: nothing apart. They come with 2.1 (the same sets) and 9.1 (the same door).
- Status: see 2.1 and 9.1.
- When it is done, the app… —
- Full detail: Feature Book Part 1.8; Feature Book Part 7.5.

---

## PART 4: waiting for the owner

### 4a. The website builds nothing for these until he decides

| # | Decision | The default in its note |
| --- | --- | --- |
| 1 | Colour: should the website look like the app, or the app like the website? | nothing changes until he answers |
| 2 | Student Choice, Matched and High chance on the website itself, for its own students? | doors for the app only |
| 3 | Class 11 / Class 12 tabs on the website's own chapter-wise page? | none on the website |
| 4 | A made Student Choice paper above 3 hours (75 Maths = 240 minutes): cut at 180? | not cut (High chance is cut at 180 by his own rule) |
| 5 | A shortest time for chapter tests (the rule gives 4 minutes for the 2-question Miscellaneous test)? | none |
| 6 | A Matched paper in the Dream College meter: counted as a full mock? | never counted |
| 7 | Daily limits for made papers (for example 20), removing papers made but never started? | the Misfire Mock's 5 a day; for the others the website's own limit, if any; no leaderboard on a made paper |
| 8 | A Class 11 mock (door C with `chapters`) and one All India mock for everybody? | not built |
| 9 | The level of PYQ and BITSAT papers (your decision 1): (a) as today, or (b) "Not rated" until the AI reads them? | not answered; you suggest (a) |
| 10 | The tag list as final (your decision 2)? | not answered; nothing in the app depends on it |
| 11 | Papers on the phone before they are started (an encrypted paper, its key given at Start)? | not built; the app keeps finished papers only |
| 12 | Rapid Fire opened from the website without typing the PIN again (`POST /api/arena/ticket`)? | not built: only when he asks |
| 13 | A test copy of the app's server joined to the website's preview? | not done; TEST accounts on live instead |

Details: 1 to 8 are Part C of the list of 28 Nov (in the GitHub history) and Feature Book Parts 1.8 and 3.8;
9 and 10 are `JEELIVE_Tags_Pipeline_Handoff.md` Part 11 (F, G); 11 is `memory/WEBSITE_OFFLINE_NOTE.md` Part 2; 12 is
Feature Book Part 5.4; 13 is `memory/APP_REPLY_V5.md` Part 7.

### 4b. Smaller questions inside the notes: the website builds with the default unless he says otherwise

- **High chance** (`JEELIVE_High_Chance_Handoff.md` Part 11, A to F): the owner picks the questions in Super Admin;
  "already had" = High chance mocks the student started; other papers do not count; the oldest first; the same daily
  limit as other made papers; not on the website's own pages.
- **Random sawaal** (`JEELIVE_Random_Sawaal_Handoff.md` Parts 8 and 10.8, A to F): "already had" = Student Choice
  papers the student started; whole chapter tests do not count; the oldest first; new first wins over "Zyada"; a fixed
  chapter is filled with old ones when the new are too few; a wrong id is left out in `more` and refused in `exact`.
- **Tags** (`JEELIVE_Tags_Pipeline_Handoff.md` Part 11, B to E): a chapter without its number; the block of solved hard
  questions stays; chips in the order topic, sub-topic, concept, type, skill, source; notes trap, shortcut, decisive
  step; a question of an All India day not held yet never shows in Matched, a chip or a pointer before that day's
  result is released.

---

## PART 5: already done (nothing to build)

| Line | What | Seen |
| --- | --- | --- |
| 1.5 | `display_name` in the sign-in answers | live, 29 Nov 19:41 UTC |
| 2.4 | 100 rows a page on the chapter list | live, 29 Nov 19:41 UTC |
| 3.5 | Student Choice doors A, B and C (pick and random) | live, 29 Nov |
| 10.4 | `test_kind` on every My Tests row | live, 29 Nov 19:41 UTC |
| — | Misfire Mock: its switch on door A, door C `mode: "misfire"`, `GET /api/my/misfire/mocks`, `misfire` in a result, 5 a day | checked end to end on live with TEST accounts, 29 Nov |
| — | Dream College and Mission through the website's relay | live, 27 Nov |
| — | The picture routes of 23 Nov (one picture, `asset_revision`, `/assets/links`, `/assets/pack`) | in use by the app |

---

## PART 6: how to report back

1. **One word for each line number** (1.1 to 13.3): done, in work, or not started.
2. **For each "done":** live or preview, and since when (UTC).
3. **Answers** for 1.4, 4.1 (b), 10.3, 11.1 (the confirmation), 12.1 and 13.2, as text.
4. **Any change to a door's path or shape is told in writing before it is made.**
5. Part 4: nothing from the website. The owner answers.

When a line is done, the app side runs one live check with a TEST account and marks it done here.
