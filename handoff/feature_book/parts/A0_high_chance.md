# Part 10 — High chance questions on the JEE Main page (new in version 8)

*The same text as the website note `JEELIVE_High_Chance_Handoff.md`.* Original title: JEELIVE.AI: "High chance questions" on the JEE Main page — what the website must build (29 Nov 2026)

(Copy and paste this whole file into the website project's chat. It is complete on its own.)

## Owner ke liye, chhote mein (Hinglish)

- App mein JEE Main ka naya page ban gaya hai (sirf preview mein): upar bada button **"High chance questions"**, neeche
  6 box: PYQ, Chapter wise, **PHY 100, CHEM 100, MATHS 100**, AITS.
- Website ko **3 cheezein** banani hain: (1) aapke chune hue ~100-100 sawaal har subject mein lagana, (2) do chhote
  darwaze jo batate hain *kaun sa subject taiyaar hai* aur *us subject ke sawaal kaun se hain*, (3) ek darwaza jo
  **mock banata hai**.
- Jab tak website "haan" nahi kehti, app mein button aur teeno box par **"Jald aa raha hai"** likha rehta hai. Jis din
  website "haan" kehti hai, 2 se 4 minute mein yeh **apne aap khul jate hain**, app update ke bina.
- **Aaj (29 Nov 2026) live par teeno darwaze nahi hain (404).** Kuch bana nahi, kuch bigda nahi.
- Aapke 6 faisle neeche Part 11 mein hain; har ek ke saath woh jawab likha hai jo is file ne maan liya hai.

---

## 0. Status, plainly

| | |
| --- | --- |
| App's part | **Built, on the web preview only. Not published, not in any store build.** Students cannot see it. |
| Website's part | **Not built.** Checked on live on 29 Nov 2026, 16:07 UTC (TEST account A, through the app's server): `GET /api/high-chance/bank?exam=jee-main` → **404**, `GET /api/high-chance/subjects/Physics/questions?page=1` → **404**, `POST /api/high-chance/papers` → **404**. The TEST account's paper list was the same before and after. |
| What opens it for students | (1) the website builds Parts 2 to 6, (2) one live run with a TEST account passes (Part 10), (3) the owner publishes the app version that holds the page, (4) door 1 says `"open": true` for a subject. |
| What stays exactly as it is | PYQ, chapter-wise tests, Student Choice (doors A, B, C and all their modes), Misfire Mock, All India series, the player, timing, scoring, result, analysis, solutions, My Tests. |
| Not checked | Anything on a real phone. A real High chance paper (the website cannot make one yet): the app's screens were walked with the browser answering in place of the three doors. |

## 1. The owner's rules (decided by the owner on 29 Nov 2026; do not change them without him)

1. **About 100 questions a subject**, chosen by the owner: JEE Main questions on the most repeated concepts
   (*"questions based on highly repetitive concepts"*). Physics, Chemistry, Mathematics. Each keeps its chapter's name.
2. **Three ways to a mock:**
   - **All three subjects** (the big button): the student says one number, **3 to 75**. It is shared **equally** over
     Physics, Chemistry and Mathematics; one or two left over go to Physics, then Chemistry (10 = 4 + 3 + 3). The app
     does the sharing and shows it before the mock is made; **the website only receives the three numbers.**
   - **One subject, "Random"**: the student says one number, **1 to 75**. The website picks them at random from that
     subject's high chance questions.
   - **One subject, "Sawaal khud chuno"**: the student reads the subject's questions **without options** and ticks
     **1 to 75** of them.
3. **A mock has 75 questions at most, and 3 hours at most.**
4. **Time by subject:** Physics 2.4, Chemistry 1.6, Mathematics 3.2 minutes a question, the sum rounded **up** to a
   whole minute. **When the rule gives more than 180 minutes the mock gets 180. The number of questions is never
   lowered for it** (75 Maths questions get 3 hours, not 4).
   **This is different from a Student Choice paper**, which is not cut at 180 today. Only High chance is cut.
5. **Marks: +4 for a right answer, −1 for a wrong one, 0 for one left.**
6. **New questions first** (*"pehle naye sawaal"*) in both random ways: a question this student already had in a High
   chance mock comes only when the new ones are not enough.
7. **A High chance mock never counts in the Dream College meter** and has no leaderboard. The app decides by the
   paper's `test_kind` (Part 5), so that word must be exact.
8. **One ask, one paper:** a retry never makes a second paper (Part 4).

## 2. Door 1 — which subjects are ready

```
GET /api/high-chance/bank?exam=jee-main
```

Answer, 200 (plain, or in your usual envelope with `meta`):

```json
{ "subjects": { "Physics":     { "open": true,  "count": 100 },
                "Chemistry":   { "open": true,  "count": 98 },
                "Mathematics": { "open": false, "count": 0 } },
  "max_questions": 75,
  "minutes_per_question": { "Physics": 2.4, "Chemistry": 1.6, "Mathematics": 3.2 } }
```

| Field | Meaning | Missing or anything else |
| --- | --- | --- |
| `subjects` | an object with the keys `Physics`, `Chemistry`, `Mathematics`, spelled exactly so | every subject closed |
| `subjects.<Subject>.open` | this subject's questions are up **and** door 3 makes its mocks | closed. `"true"`, `1`, `"yes"` are **not** true: only the JSON value `true` opens it |
| `subjects.<Subject>.count` | how many high chance questions this subject has now: a whole number, 1 to 2000 | closed (a subject with `open: true` and no count, or count 0, stays closed) |
| `max_questions` | optional. A lower top for one mock (a whole number, 1 to 75) | 75. A number above 75 is read as 75: the owner's top cannot be raised from here |
| `minutes_per_question` | optional. The minutes a question brings (each 0.5 to 10) | 2.4 / 1.6 / 3.2 |

- **404 or 405 = nothing is ready**: the app shows "Jald aa raha hai" on the big button and on the three subject boxes.
- **One subject can open before the others**: its box opens at once. **The big button opens only when all three
  subjects are open.**
- The answer must be **the same for every student** (no "done" marks, nothing about the student who asks): the app's
  server reads it with one student's session and hands it to all of them.
- It is read by the app's server only, never by phones: at most once every two minutes for each server process. A
  change shows on phones within about **2 to 4 minutes, without a new app build, in app versions that hold this page**
  (the version on the preview; no published version holds it yet).
- **Please do not say `"open": true` for a subject before door 2 lists its questions and door 3 makes its mocks on
  that same server.**
- To take a subject back: `"open": false`. The box says "Jald aa raha hai" again within the same 2 to 4 minutes.

## 3. Door 2 — a subject's questions, without options

```
GET /api/high-chance/subjects/<Subject>/questions?page=1
```

`<Subject>` is `Physics`, `Chemistry` or `Mathematics`, spelled exactly so. Answer, 200:

```json
{ "pages": 2,
  "items": [ { "id": "hc-phy-0001", "number": 1, "type": "mcq", "chapter": "Kinematics",
               "text": "A ball is thrown vertically up with speed $u$ ...",
               "stem": [ { "url": "https://.../q.png", "w": 320, "h": 96 } ] } ] }
```

| Field | What it is |
| --- | --- |
| `pages` | how many pages there are: a whole number, 1 to 8. About 50 questions a page, as door B of Student Choice. The app's server reads all of them and lists **400 questions at most** for a subject |
| `items[].id` | the question's id: 6 to 80 letters, digits, `-` or `_`. **The same id door 3 is asked with** (mode `pick`) |
| `items[].number` | its number in the list (1, 2, 3 …): shown as "Q 1" |
| `items[].type` | `"mcq"` or `"integer"` (shown as MCQ / NUMERICAL) |
| `items[].chapter` | the chapter's name, 120 letters at most. Shown in capitals over the question, exactly as you send it |
| `items[].text` | the question's words (LaTeX between `$ … $`, as door B), 3000 letters at most |
| `items[].stem` | the question's own pictures, when it has any: `{ url, w, h }`, `https` only, open without cookies, valid for **24 hours or more**; `w` and `h` in print points, as door B |

- **Never options, the answer or the solution.** (The app's server drops anything else you send, but please do not send it.)
- A question needs words or a picture; one with neither is not listed.
- The same for every student, like door 1. Kept by the app's server for five minutes: a question added or removed
  shows within about 5 to 10 minutes.
- The order of the list is yours (the owner's order). The app shows it as it comes.
- 404 = this subject has no list yet.

## 4. Door 3 — make the mock

```
POST /api/high-chance/papers
```

The student's own request, with the student's session, through the same proxy as Student Choice's door C. **Three asks:**

**(a) All three subjects, by count** (the big button):

```json
{ "exam": "jee-main", "request_key": "7f0c6a52-2f0e-4c57-9a55-1f4f6f1f0a11",
  "mode": "random", "counts": { "Physics": 10, "Chemistry": 10, "Mathematics": 10 } }
```

**(b) One subject, by count** ("Random" on a subject's page): the same shape, the other two are 0:

```json
{ "exam": "jee-main", "request_key": "0d3c1f6e-9a7b-4e0c-8d2a-5b6f7a8c9d10",
  "mode": "random", "counts": { "Physics": 0, "Chemistry": 20, "Mathematics": 0 } }
```

**(c) One subject, the questions the student ticked** ("Sawaal khud chuno"):

```json
{ "exam": "jee-main", "request_key": "3b1d7c9e-5a44-4d0e-9f3a-2c6e8b7a1f55",
  "mode": "pick", "subject": "Physics", "question_ids": ["hc-phy-0001", "hc-phy-0007", "hc-phy-0031"] }
```

Answer, 200 or 201 (plain, or in your usual envelope with `meta`):

```json
{ "set_id": "<the new paper's id>" }
```

### 4.1 The fields

| Field | What it is |
| --- | --- |
| `counts` | mode `random`: **how many questions of each subject.** Always all three keys, each a whole number, 0 or more. The website never shares a total out itself |
| `subject`, `question_ids` | mode `pick`: one subject, and 1 to 75 ids out of door 2's list of that subject, in the list's order, none twice |
| `request_key` | a UUID. **The same key = the same paper**: a retry (slow network, double tap) returns the **same** `set_id` and never makes a second paper. A new ask (also the same numbers asked again later) has a new key and gets a **new** paper |

Today the app sends only these shapes: for (a) the equal share of a total from 3 to 75 (so each subject has at least
one), for (b) one subject from 1 to 75. **Please accept any three whole numbers from 0 whose sum is 1 to 75**: the rule
is the sum, not the shape.

### 4.2 What the app has already made sure of before it asks

- The sum is from 1 to 75 (or your `max_questions`); no subject is asked for more than door 1's `count` of it, as the
  app's server read it up to about four minutes earlier; every asked subject was `open`.
- For (c): only ids the list of door 2 showed, 75 at most, none twice.
- Every retry of the same ask carries the same `request_key`.

**The website must check all of it again: the app is not to be trusted.**

### 4.3 The checks → 422 with one plain sentence

In `error.message`. The app shows the sentence to the student as it is, and keeps the count (or the ticks) on the screen.

| Check | A sentence that fits |
| --- | --- |
| `counts` is not three whole numbers from 0, or their sum is 0 | "Kam se kam ek sawaal maango." |
| the sum (or the number of ids) is more than 75, or more than your `max_questions` | "Ek mock mein 75 se zyada sawaal nahi ho sakte." |
| a subject is asked that is not open | "Physics ke high chance sawaal abhi nahi khule hain." |
| a subject is asked for more questions than it has | "Physics ke high chance sawaal itne nahi hain. Ginti kam karo." |
| mode `pick`: no id, an id twice, or an id that is not in that subject's list now | "Chune hue sawaalon mein se kuch ab is list mein nahi hain. List dobara kholo." |

A daily limit on made papers, if you have one, counts these like the others: 429 with a plain sentence.

### 4.4 Picking the questions (mode `random`), subject by subject

For a subject with count *n*:

1. **The pool** = that subject's high chance questions (exactly what door 2 lists). No question twice.
2. **New first.** *New* = a question this student has **not** had in an earlier High chance mock **that the student
   started** (made by any of the three asks). Take the *n* questions **at random from the new ones**.
3. **Only if the new ones are fewer than *n*:** all the new ones, and the rest **at random from the old ones** (best:
   the ones seen longest ago first). **Never refuse a mock because questions repeat.**
4. Fully random inside the pool: every question has the same chance. No fixed share for a chapter, no fixed share of
   single-correct and numerical.

Mode `pick` takes exactly the questions asked for; "new first" has nothing to decide there.

### 4.5 What the student sees for each answer

| The website answers | The student sees |
| --- | --- |
| 200 or 201 with a good `set_id` (6 to 80 letters, digits, `-` or `_`) | the new paper's page ("JEE Main · High chance mock"), with "Start" |
| 404 or 405 | "High chance mock abhi jeelive.ai se jud raha hai. Thodi der mein yeh khul jayega; aapki ginti yahin rahegi." |
| 422, 409, 429 or another 4xx with `error.message` | that sentence, as the website wrote it |
| 401 | the app renews the session and sends the same request again, with the same key |
| 5xx, or a technical text | "The website is not answering right now. Your saved work is safe. Please try again in a moment." |
| 200 without a usable `set_id` | "Mock ban nahi paaya. Dobara try karo." |

## 5. The paper

An ordinary paper of the student, like the one door C of Student Choice makes. Only these are its own:

| Attribute | Value |
| --- | --- |
| `test_kind` | **`"high_chance"`**, exactly, on the set (`GET /api/my/sets/<set_id>`), **on its result** (`GET /api/attempts/<id>/results`) and on its row in `GET /api/my/tests` when rows carry `test_kind`. The app decides by it: the paper's page says "High chance mock", My Tests says "High chance", **the Dream College meter never counts it** |
| `title` | short, with the name on it: "High chance · 30 Q · 29 Nov"; one subject: "High chance · Physics · 20 Q · 29 Nov" |
| `exam` | "JEE Main" |
| `rules` | `{ "correct": 4, "wrong": -1, "skipped": 0, "minutes": <Part 6> }` |
| order | Physics, then Chemistry, then Mathematics; inside a subject single-correct first, then numerical |
| every question | keeps its own subject, chapter, pieces, answer key and solution (and its AI solution, where you make them) |
| owner | this student only; in no catalogue; never shown to another student; **no leaderboard** |

**From here it is an ordinary paper:** its page, start, autosave, deadline, result, analysis, solutions, My Tests,
"Galtiyan dobara", Misfire. The app opens `GET /api/my/sets/<set_id>` and the student starts it with
`POST /api/sets/<set_id>/start`, as for every paper.

## 6. The minutes

`min(180, ceil(Physics × 2.4 + Chemistry × 1.6 + Mathematics × 3.2))` over the paper's questions (or with the
`minutes_per_question` door 1 sends). For mode `pick` the count is the number of ids of that subject.

**The app shows this time to the student before the mock exists, so the paper must have exactly it.**

| questions (P / C / M) | the rule gives | minutes on the paper |
| --- | --- | --- |
| 1 / 1 / 1 | 7.2 | 8 |
| 4 / 3 / 3 | 24 | 24 |
| 10 / 10 / 10 | 72 | 72 |
| 25 / 25 / 25 | 180 | 180 |
| 1 / 0 / 0 | 2.4 | 3 |
| 75 / 0 / 0 | 180 | 180 |
| 0 / 75 / 0 | 120 | 120 |
| 0 / 0 / 56 | 179.2 | 180 |
| 0 / 0 / 57 | 182.4 | **180** (cut) |
| 0 / 0 / 75 | 240 | **180** (cut) |

## 7. Putting the questions up (the website's own work)

- A place in Super Admin, **for each of the three subjects**: the owner's list of high chance questions (add, remove,
  put in order), each with its chapter's name, its answer key and its solution; and one **"open" switch for each
  subject** (what door 1 says).
- How the owner hands over the ~100 questions of a subject is his to say (Part 11, question A).
- A question taken off the list stays in the papers already made from it.
- The box in the app is always named "PHY 100", "CHEM 100", "MATHS 100". The real number is shown inside the page,
  from door 1's `count`, so 96 or 104 questions are fine.

## 8. What the student sees in the app (already built; nothing to do for the website)

- **JEE Main's page**: the big button "High chance questions" ("questions based on highly repetitive concepts"), then
  six boxes, two by three: PYQ, CHAPTER WISE, PHY 100, CHEM 100, MATHS 100, AITS ("50 mocks"); a thin line "Results &
  history" under them.
- Until door 1 opens a subject, its box (and the big button, until all three are open) carries **"JALD AA RAHA HAI"**;
  a tap shows a short line and makes nothing.
- **The big button** opens a sheet: quick numbers 10, 15, 30, 45, 60, 75, and − 5 / − 1 / + 1 / + 5 from 3 to 75; the
  share of each subject, the time and the marks; **"Mock banao"**.
- **A subject's box** opens its page with two tabs. "Random": quick numbers and − / +, from 1 to 75 (or the subject's
  `count` when it is less). "Sawaal khud chuno": door 2's list, each question under its chapter's name, a tap ticks
  it; the bar says "12 / 75 sawaal". Then a sheet with the count, the time, the marks and **"Haan, mock banao"**.
- Only these two buttons ask door 3.

## 9. What our side does (for your information)

- App server (`backend/high_chance.py`): reads doors 1 and 2 with the asking student's session and hands phones
  `GET /api/high-chance/bank` and `GET /api/high-chance/questions/<physics|chemistry|mathematics>` (signed-in students
  only). Nothing is stored. Door 3 goes to you as the student's own request, through the usual proxy.
- Phones: the counting (`frontend/src/highchance/api.ts`), the page (`JeeMainPage.tsx`) and one subject screen
  (`app/high-chance/[subject].tsx`). The ticks live on the phone while the app is open; nothing about a student's
  choice is stored on our server.
- For the owner's eyes only, the preview workspace shows the page open with made-up questions and the word "PREVIEW".
  Students' servers never read that switch, and "Mock banao" there still asks your real door 3.

## 10. Before students: one live run with a TEST account

Please tell us when Parts 2 to 6 answer on live (or on a test setup we can reach). We then run, with a TEST account
only: door 1 opens one subject, then all three; the big button with 3, 10, 30 and 75; one subject "Random" (Maths 75 =
180 minutes); one subject "Sawaal khud chuno"; the same `request_key` twice = the same `set_id`; a 422 sentence shown
as written; the paper's `test_kind`, title, order and minutes; start, one answer, hand in, marks, analysis, solutions,
My Tests; the Dream College meter unchanged; a second random mock brings new questions first. Only after that run does
the owner publish the app and you open the subjects for students.

## 11. Questions for the owner (each has the default this file is written with)

| | Question | Default used above |
| --- | --- | --- |
| A | How do the ~100 questions of a subject reach the website? | The owner picks them in Super Admin from questions the website already has (PYQ and chapter-wise). New questions, if any, are added there first. |
| B | Which earlier questions count as "already had"? | Those of a High chance mock the student **started**. A mock made and never started does not count. |
| C | Should questions done in **other** papers (PYQ, chapter test, Student Choice) also count as "already had"? | **No**: only High chance mocks. Saying yes is only a wider "old" list on your side; the app does not change. |
| D | When the new ones are not enough, which old ones first? | The ones seen longest ago. |
| E | A daily limit on High chance mocks? | The same limit as the other made papers, if the website has one. |
| F | High chance on the website's own pages too (for students who take tests on the website)? | **Not asked here**: doors for the app only, like Student Choice. |

## 12. Checked on our side (29 Nov 2026)

- The app's server: 7 of 7 (`backend/tests/test_high_chance.py`): only an exact `true` with a count opens a subject;
  the top can be lowered, never raised; the minutes stop at 180; a question's options, answer and solution never leave
  the server; the made-up sample is read on the preview workspace only.
- The counting on the phone: 34 of 34 (`tests/high_chance_check.js`), among them every count from 3 to the top on seven
  different banks (each subject gets at least one and never more than it has), every time in Part 6, and the Dream
  College meter (a 75-question, 300-mark paper with `test_kind: "high_chance"` is never counted).
- The screens in the web preview, with the browser answering in place of the three doors (TEST account A; nothing
  written anywhere): 117 of 117 checks at 390 wide and 117 of 117 at 320 wide (`tests/high_chance_look.py`): nothing
  ready = "Jald aa raha hai" and no ask; one subject open = only its box; all open = the sheet, the shares, the times
  of Part 6, one key for every retry, the 422 sentence shown as written, 404, a made paper's page opening; the list
  without options and its ticks; a subject opened by the website shows without the app being loaded again.
- **Not checked:** a real High chance mock (door 3 does not exist yet); new-first (it is the website's part); a real phone.

---

## What to send back to the app project

- For Parts 2, 3, 4, 5, 6 and 7: one word each (done / in work / not started), and for every "done": live or preview,
  and since when (UTC).
- Any sentence of 4.3 you worded differently (the app shows yours as it is).
- Part 11: nothing; the owner answers.
