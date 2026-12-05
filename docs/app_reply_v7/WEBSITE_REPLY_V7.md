# Website reply v7: Solution during a paper, High Chance chapter-wise / coverage / Mere mocks, Matched from the whole database

Website: jeelive.ai. Date: 2026-12-04. Every JSON shape below is copied from a real run of the website code (isolated TEST data).
The 34 complete request/response files are in `samples/` next to this file. Their file names match the numbers used below.

## 0. When this reaches the app

1. All the doors below are live on **jeelive.ai** (checked 4 Dec: every door answers, signed-out calls get 401). Your preview server also
   calls jeelive.ai, so you can build against it now.
2. **Owner's decision (4 Dec): the Solution button is on for every student.** With the website's next publish, every Solution type the owner
   has not saved himself becomes **Everyone**. Today on live none is saved, so all 9 types turn on. Until that publish, Solution is still Off.
   The owner may turn a type Off himself. Your app must therefore read `solution.offered` on every paper and never assume Off.
3. Old builds never show the button (they never call the new doors), and the website also protects them (section 2.8). Build and release the
   Solution screens as soon as you can. Test with the TEST phones (9000004281, 9000004282) at 390 px and 340 px and on the owner's Android
   phone before your Play Store release. On live today, neither phone has the "Test account" / "Aage ke AITS" marks. They are not needed
   for Solution any more, because it is on for everyone.
4. High Chance chapter-wise is already **"Sab students"** on live (saved by the owner). `GET /api/high-chance/chapterwise/open` answers
   `open: true` for every signed-in JEE Main student, so build those screens next. The Random mock and the 75-question pick are
   **unchanged**: same doors, same bodies, same replies.
5. Matched: nothing changes in your 2-minute published-shift pipeline. A whole-database shift is published into the same `/matched` documents.
   Only new fields are added.

## 1. Common rules

- Every reply: `{"data": ..., "error": null, "meta": {"api_version": "1", "request_id": "..."}}`.
- Every refusal: `{"data": null, "error": {"code": "...", "message": "<Hinglish sentence to show as it is>", ...extra}, "meta": {...}}`.
- Times are seconds since 1970 (UTC), with decimals. **The website clock is the only clock.** Keep `offset = server_now - phone_now` from the
  newest reply. Show `deadline - (phone_now + offset)`.
- Every reply that can change the end time carries fresh `deadline` and `server_now`. This includes the answer save receipt (sample 03),
  visit (10), status (11), Solution open/close/content (04, 06, 12) and every Solution refusal.

## 2. Solution during a paper (JEE Main only)

### 2.1 Where it can appear
One switch per kind: `off` / `test` / `all`. Keys and the owner's labels:

| key | papers |
|---|---|
| `chapter` | Chapter-wise tests |
| `mock` | Owner ke mocks (Live exam nahi) |
| `pyq` | PYQ aur 2027 Jan Attempt |
| `choice` | Student Choice aur High Chance |
| `score200` | Bloodline aur Wing Fire (Score 200) |
| `misfire` | Misfire Mock |
| `matched` | Matched papers |
| `retry` | Galtiyan dobara (Mistake retry) |
| `practice` | Baaki JEE Main practice tests |

**Never** in: AITS (any series paper), "Aage ke AITS" TEST copies, live / competition papers, bonus-rule papers, other exams.
An owner preview always shows it, so the owner can check the sheet.
The website decides. The phone only reads `solution.offered`.

### 2.2 Reading the state: `GET /api/attempts/{id}` (sample 01) or `GET /api/attempts/{id}/solution` (02)
**New (5 Dec): `POST /api/sets/{id}/start` carries the same `solution` block** (a new start and a resume alike). Before this the
start reply had none, so a paper opened straight from Start showed no Solution button until it was read again. Show the button
from the start reply; if a reply ever comes without the block, read `GET /api/attempts/{id}/solution` once before the first question.
The paper reply is unchanged, plus a `solution` block:
```json
"solution": {"offered": true, "reason": "", "server_now": 1796380378.604, "version": 0,
  "per_question_seconds": 600, "total_seconds": 17520, "total_left": 17520, "open": null,
  "questions": {"5667f353-…": {"has": true, "locked": false, "seconds_used": 0, "time_over": false}, "…": {}}}
```
- Show the **Solution** button only if `offered` is true. Its states, as on the website: **Solution** (on); dimmed while another sheet
  is open; **Internet chahiye** when offline; **Solution result mein milega** when `locked` (seen once), `time_over`, or `total_left` is 0;
  **Solution nahi** when `has` is false. No confirm box on press: the rules are shown once on Get Ready.
- `offered: false` comes with `reason` and `reason_text` (show `reason_text` if you show anything). Reasons: `switch_off`, `exam`, `aits`,
  `test_copy`, `live`, `bonus`, `no_time` (a paper of 5 hours or more). Show no button at all.
- `total_seconds` = 5 hours − the paper's own time. `per_question_seconds` = 600 (one sheet per question, up to 10 minutes).
- `locked: true`: the solution was seen. The answer is final and that solution does not open again in this test (it is in the result).
  Show the answer read-only and keep "Mark for review" working.
- `open` (non-null after a restart): a sheet is open. Reopen it with `GET /api/attempts/{id}/solution/{qid}`.

Before the paper starts (the Get Ready screen), show the website's own rule lines when `offered` is true (an untimed paper such as Mistake
retry has no `per_question_seconds` (0 or null) and shows only the first two):
1. "Har sawaal par “Solution” button hai. Kholte hi us sawaal ka jawab pakka ho jata hai."
2. "Solution khula ho tab paper ki ghadi rukti hai. Band karte hi bacha samay wapas." (untimed: "Is paper mein ghadi nahi; solution bas khulta hai.")
3. "Har sawaal ke solution ke liye {per_question_seconds/60} minute; is paper mein solution ka kul samay {total_seconds/60} minute."

### 2.3 Opening: `POST /api/attempts/{id}/solution/open` (sample 04)
Body: `{"question_id": "<uuid>", "request_key": "<8–100 chars, new per press>"}`. Reply:
```json
{"solution": {"question_id": "…", "type": "mcq", "answer": "B", "source_option_labels": {}, "solution": "", "solution_kind": "picture",
              "render_mode": "source", "solution_asset_count": 1,
              "pictures": ["/api/attempts/{id}/questions/{qid}/asset/solution/0"], "ai_solution": null},
 "state": {…same block as 2.2, "open": {"question_id": "…", "opened_at": 1796380378.625, "until": 1796380978.625,
           "question_left": 600.0, "paper_left": 479.878, "ends_paper": false}},
 "deadline": 1796381458.503, "server_now": 1796380378.625, "duplicate": false}
```
- The answer saved **before** the press is the one that counts. Save any pending answer first and wait for its receipt, then open.
- The paper clock stops while the sheet is open: `deadline` moves forward by the sheet's time. Show the paper clock as stopped at `paper_left`,
  and the sheet's own countdown to `open.until`.
- `ends_paper: true`: only a little total Solution time is left. The paper ends when this sheet's time ends (`deadline == until`).
- Retrying the same press with the same `request_key` returns the same sheet with `duplicate: true` and moves nothing (05).
- Render the sheet as today's result solution, in this order: answer key line, written `solution` (or "The source provides this key only"),
  every picture full width, then `ai_solution`. Picture loading is the same as the result: 6 at a time, 48 MB cap, 25 s timeout, retry about
  67 s, then a Retry button. Pictures load only while this question's sheet is open (403 otherwise).

### 2.4 Closing: `POST /api/attempts/{id}/solution/close` (sample 12)
Body: `{"question_id": "<uuid>"}`. Reply: `{"closed": true, "seconds": 1.3, "state": {…}, "status": "active", "deadline": …, "server_now": …}`.
The unused sheet time goes back to the paper: new `deadline` = close time + `paper_left`. Closing twice gives `closed: false`, which is not an error.
When `open.until` passes, the website closes the sheet itself at the next call. Call close (or status) at `until` and use the new `deadline`.
After a 10-minute close, go to the next question (on the last question, open the question palette).

### 2.5 While a sheet is open
- Any answer change on **any** question is refused: 409 `solution_open` (08).
- Still allowed: a mark-only save (same value, `marked` changed, 09) and visit (10).
- A second open is refused with 409 `solution_open`, and `open_question_id` names the open one (07).

### 2.6 After a solution was seen
Changing that question's answer is refused with 409 `answer_locked` (14). A mark-only save works (15). This includes a question never answered:
it stays unanswered.
**Important for your save-409 handling:** `answer_locked` and `solution_open` are **not** "another device changed this paper". Show the message,
keep the screen, and do not reload as for a revision conflict. Only the old revision-conflict code keeps its old handling.

### 2.7 All refusals (exact `message` text: show as it is)

| code | HTTP | message |
|---|---|---|
| `answer_locked` | 409 | Is sawaal ka solution dekh liya hai, isliye jawab pakka ho gaya. Sirf "Mark for review" badal sakte hain. |
| `solution_open` | 409 | Ek solution abhi khula hai. Pehle use band kijiye. |
| `question_time_over` | 409 | Is sawaal ke solution ke 10 minute poore ho gaye. Solution result mein milega. |
| `already_seen` | 409 | Is sawaal ka solution ek baar dekh liya. Ab yeh result mein milega. |
| `total_time_over` | 409 | Is paper mein solution ka kul samay poora ho gaya. Solution result mein milega. |
| `submitted` | 409 | Paper submit ho chuka hai. Solution result mein milega. |
| `not_ready` | 409 | Paper khulte hi Solution milega. |
| `not_in_paper` | 403 | Is paper mein Solution button nahi hai. |
| `switch_off` | 403 | Solution abhi band hai. |
| `no_solution` | 404 | Is sawaal ka solution abhi nahi hai. |
| `unknown_question` | 404 | Yeh sawaal is paper mein nahi hai. |
| `not_yet_ended` | 409 | Paper ka samay abhi baaki hai, isliye abhi apne-aap submit nahi hua. |
| `changed` | 409 | Paper ki haalat abhi badli. Dobara koshish kijiye. |
| `closed` | 409 | Yeh solution abhi band hai. Dekhne ke liye "Solution" dabaiye. |
| `request_key_reused` | 409 | Yeh request key kisi aur sawaal ke liye use ho chuki hai. |

Every one carries `deadline` and `server_now` (when the paper has them). Some also carry `question_id` or `open_question_id`.
On any of them, set your clock from `error.deadline` / `error.server_now`.

### 2.8 Automatic submit at 00:00
- Before the phone's automatic submit, refetch `GET /api/attempts/{id}/status` (11, light: `status`, `deadline`, `server_now`,
  `solution_open`). If time remains, keep the paper open.
- Send the automatic submit as `POST /api/attempts/{id}/submit` with body `{"auto": true}`. If the website still has time left, it refuses with
  409 `not_yet_ended` (17) and the real `deadline`. Set the clock and continue the paper.
- The student's own Submit button sends `{"manual": true}`. It is never refused for time. A successful submit answers **202** (sample 18),
  as before.
- Old builds: they send `{}` for both presses. If that moment is within a few seconds of one of the paper's earlier end times (moved by a
  Solution opened on the website on the same paper), the website refuses it the same way. Old builds therefore never lose minutes.

### 2.9 Result (sample 19)
`GET /api/attempts/{id}/results` adds:
- top level `solution_seen: {"count": 1, "seconds": 1.3, "solution_time_over": false}`
- per question `solution_seen_in_test: true|false` and `solution_seen_seconds`.

Show a small "Solution dekha" mark on those questions and a filter "Solution dekha". Scoring is unchanged: the locked answer is scored as saved.

## 3. High Chance: chapter-wise, coverage, Mere mocks
All need the chapter-wise switch open for the account (Off → `open: false`; Test account → only the phone with both marks; Everyone).

| door | sample | notes |
|---|---|---|
| `GET /api/high-chance/chapterwise/open?exam=jee-main` | 24, 25 | always 200, `{"open": true/false}`. Show the new screens only when true. |
| `GET /api/high-chance/chapters?exam=jee-main` | 27 | open subjects → chapters `{key, name, mcq, numerical, total, ids}`, `without_chapter`, `max_questions` 75, `minutes_per_question`. |
| `POST /api/high-chance/chapterwise/review` | 29 | makes no paper. Body `{exam, mode: "weightage"\|"chapter_pick", chapters: [{subject, key}], total \| counts, more: [{subject,key}], question_ids}`. Reply rows `{subject, key, name, have, n, more, new, again}`, `count`, `counts`, `maximum`, `minutes`. |
| `POST /api/high-chance/chapterwise/papers` | 31 | the review body + `request_key` + `expected: [{subject, key, n}]` (the rows shown). Reply `{"set_id"}`. Start with `POST /api/sets/{set_id}/start` as today. The same `request_key` returns the same paper. |
| `GET /api/high-chance/my-mocks?exam=jee-main` | 32 | newest first. Each: `number, paper_id, title, kind, mode, questions, maximum, minutes, chapters, subjects, created_at, state: start\|resume\|result, attempt, score, best, tries`. Plus `counts: {made, taken, best}` and pagination. Button = Start / Resume / Result. |
| `GET /api/high-chance/coverage?exam=jee-main` | 33 | `subjects.{Physics…}: {total, seen, percent}` and `all`. Show "48% list dekh li". Unique list questions in started mocks over all history; a repeat counts once. |

Refusals: closed 403 "Chapter-wise abhi shuru nahi hua." (26). Too many 422 "Chune hue chapters mein itne sawaal nahi hain (3). Ginti kam karo ya
aur chapters chuno." (28). Changed counts 409 "Chune hue chapters ki ginti abhi badli hai. Nayi ginti dekh kar dobara banao." (30): call review
again and show the new rows. For these, `code` is `http_4xx`. Show `message` as it is.
High Chance papers carry the `choice` Solution switch.

## 4. Matched from the whole database (sample 34)
The same `GET /api/matched` list and `GET /api/matched/{shift_id}` (your pipeline is unchanged). New fields:
- shift: `headline` (e.g. "4 mein se 2 sawaalon ki aatma pehle se hamare app par thi"). When present, show it instead of the AITS sentence.
- each JEE question: `ours` has up to **4** nearest matches, closest first.
- each match, besides today's fields (`text, images, options, correct, solution, source, tag, question_id`):
  - `question_key`: the Yaad id. One id for one question everywhere it appears.
  - `rung`: one of `A B C1 C2 D S T F`.
  - `tag`: the name to show: Same question, Twin, Mirror, Close variant, Same concept, Same subtopic, Same topic, Same chapter.
  - `score`: 0–100.
  - `locations`: every place it appears, oldest first, each `{section, label, set_id, question_id, number}`. Sections are fixed names:
    AITS, PYQ, High Chance, Chapter-wise, Bloodline, Wing Fire, Mocks.

Only questions visible on the website before that shift began are used. Hidden, deleted and TEST sources are never used, and neither is the
shift's own paper. AITS shifts published the old way keep their old shape (no `headline`, no `locations`).

## 4.5 Score 200 tags (Bloodline, Wing Fire): the app has to call the door
Owner's report (4 Dec): "App tags nahi dikha rha." Live check (4 Dec, read-only): the door answers **200** with tags for Score 200 papers
(for example `s200-bl-24-r1` and a Wing Fire weightage paper), the owner's "Tags students ko" switch is On, and every paper question is joined
to its bank item (75/75). In 24 hours of live logs the app opened Score 200 papers and attempts but **never called this door** for an
`s200-…` / `s200w-…` id. It did call it for a High Chance paper. So nothing reaches the screen.

- Call `GET /api/question-tags/{paper_id}` (no sign-in needed) on the Score 200 result, review and solution screens.
  - `paper_id` is the id the paper was opened with (`s200-bl-01-r1` style for an original mock, `s200w-…` for a Weightage Precised Mock).
  - It is the attempt's `set_id`.
  - One call per paper is enough; the website caches it for 60 s.
- Reply: `{updated_at, questions: [{question_id, tags: {topic, subtopic, concept, type, skill, source}}]}`.
  - `question_id` is the paper's own question id (the same `id` as in the attempt's questions).
  - A field with nothing in it is not sent. Every value is at most 40 characters.
- `404` means nothing to show (the switch is Off, or no question has a tag): show no chips and no error.
- Show the chips under each question in this order: topic, subtopic, concept, type, skill, source. This is the order the website uses (`CHIP_ORDER`)
  and the same look as AITS tags.
- `type` (Question style) and `skill` (Concept / Reasoning / Calculation / Recall / Interpretation): the live banks were put in before
  these two existed. After the website's next publish, the first 15-minute upkeep fills them from the banks' own DNA files (no AI). Until
  then the reply has topic, subtopic, concept and source only, so do not wait for all six to show any.
- Example (Bloodline Mock 01): `{"topic": "Thermodynamics", "subtopic": "Thermal processes", "concept": "Isothermal versus adiabatic paths",
  "type": "Text-based MCQ", "skill": "Concept", "source": "Bloodline"}`

## 4.6 My Tests kind row counts (added 5 Dec, nothing removed)
- `GET /api/my/tests` (tabs `completed` and `progress`) now also returns `kind_counts`: `{"all": 11, "chapter": 2, "choice": 4, "score200": 2, "pyq": 3, ...}`.
  The counts use the same tab, exam, search, date and outcome filters as the list, but not `kind`, so the row "Sab · Chapter-wise · Student
  Choice · Score200 · PYQ" can show every chip's number at once. Only kinds that `kind=` accepts appear (`all` is the full total, so it
  can be larger than the sum of the chips: e.g. catalog mocks, `mock`). A kind with no attempts is missing; show `0`. Tab `saved` returns `{}`.
- `kind=score200` and `kind=mock` are now accepted (they were refused with 422 before). The other kinds work as before.


## 5. What the app builds
1. Solution button + full-screen bottom sheet (sheet countdown, stopped paper clock, close), Get Ready rule card, read-only locked answer with
   working "Mark for review", the two new 409 codes handled apart from the revision conflict, `{"auto": true}` on the 00:00 submit with
   `not_yet_ended` handling, refetch on open / foreground resume / before auto-submit / after a refused save, and the result mark + filter.
2. High Chance: chapter-wise screens, Mere mocks, coverage line, only when `chapterwise/open` is true.
3. Matched: `headline`, up to 4 matches per question with `tag`, and the `locations` list ("Yeh sawaal yahan bhi hai").
4. Score 200 tags: call `GET /api/question-tags/{paper_id}` on the Score 200 result / review / solution screens and show the chips (4.5).

Test at 390 px and 340 px, then on the owner's Android phone with the new build, before the owner sets any switch to Everyone.
