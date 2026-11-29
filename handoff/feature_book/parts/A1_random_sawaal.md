# Part 11 — Student Choice: Random sawaal, Zyada ×2 and a chapter's own count (new in version 8)

*The same text as the website note `JEELIVE_Random_Sawaal_Handoff.md`.* Original title: JEELIVE.AI: Student Choice "Random sawaal" — what the website must build (29 Nov 2026)

(Copy and paste this whole file into the website project's chat. It is complete on its own.)

**Added later on 29 Nov 2026: Part 10**, two more things on the same screen: **"Zyada ×2"** on a chapter and **a
chapter's own count**. Parts 1 to 9 are as they were and can be built first; Part 10 stands on them and has two
switches of its own.

**In one line:** in Student Choice the student already ticks chapters and then ticks questions one by one. The owner
wants a second, quicker way after ticking chapters: *"bas ginti batao"* — the student only says **how many questions**
(a total, or so many of Physics, Chemistry and Maths), and the website picks them **at random from the ticked
chapters** and makes the paper. The app's part is built and waits behind a switch. The website's part is two small
things: **one new word on door A, one new mode on door C.** Nothing else changes.

---

## 0. Status, plainly

| | |
| --- | --- |
| App's part | **Built, on the web preview only. Not published, not in any store build.** Students cannot see it. |
| Website's part | **Not built.** Checked on live on 29 Nov 2026 (TEST account A, nothing was made): door A answers `pick: true, random: true, misfire: true` and no `shuffle`; door C with `"mode": "shuffle"` answers **409 "Paper banana abhi band hai."** and the student's paper list is the same before and after. |
| What opens it for students | (1) the website builds parts 2 and 3 below, (2) one live run with a TEST account passes (part 7), (3) the owner publishes the app version that holds the screen, (4) door A says `"shuffle": true`. |
| What stays exactly as it is | "Sawaal khud chuno" (mode `pick`), "Random mock" (mode `random`), Misfire Mock (mode `misfire`), doors A and B, the chapter-wise tests, the player, timing, scoring, result, analysis, My Tests. |
| Part 10 ("Zyada ×2", a chapter's own count) | App's part: **built, on the web preview only.** Website's part: **not built.** Each opens with its own word on door A (10.2), only after Part 3 works. Until then the app asks door C exactly as Part 3 says. |
| Not checked | Anything on a real phone. A real paper of this kind (the website cannot make one yet): the app's screen was walked with the browser answering in place of door C. |

## 1. The owner's rules (decided by the owner on 29 Nov 2026; do not change them without him)

1. **The student says a number, nothing more.** Either one total, or a number for each subject. Both are on one
   screen; the student may use either, or start with the total and then change one subject.
2. **Only a total is given → it is shared out equally** over the subjects in which the student ticked a chapter
   (*"barabar baanto"*). The app does this sharing and shows it to the student **before** the paper is made (part 4).
3. **Inside a subject: fully random** over all the chapters the student ticked in that subject (*"poora random"*).
   No fixed share for each chapter. A chapter with more questions simply has more chances.
4. **New questions first** (*"pehle naye sawaal"*): a question this student has already had in a Student Choice paper
   comes only when the new ones are not enough.
5. The existing rules of a made paper stay: **75 questions at most; +4 / −1 / 0; time by subject**
   (Physics 2.4, Chemistry 1.6, Mathematics 3.2 minutes a question, the sum rounded **up** to a whole minute).

## 2. Door A — one new word

```
GET /api/choice/bank?exam=jee-main
```

Add `"shuffle"` beside what is there today:

```json
{ "pick": true, "random": true, "misfire": true, "shuffle": true,
  "max_questions": 75, "max_per_subject": null,
  "minutes_per_question": { "Physics": 2.4, "Chemistry": 1.6, "Mathematics": 3.2 } }
```

| Field | Meaning | Missing or anything but `true` |
| --- | --- | --- |
| `shuffle` | door C makes a paper for `"mode": "shuffle"` (part 3): the app opens "Random sawaal" | closed. `"true"`, `1`, `"yes"` are **not** true: only the JSON value `true` opens it |

- It does not depend on `pick` or `random`, and they do not depend on it. Send `false` (or leave it out) to close it.
- `max_questions`, `max_per_subject` and `minutes_per_question` are obeyed by "Random sawaal" exactly as by the other
  ways (a lower top for a paper, a top for one subject, the minutes a question brings).
- Nothing else about door A changes: it is read by the app's server only (at most once every two minutes for each
  server process), never by phones; a change shows on phones within about 2 to 4 minutes, **without a new app build
  for app versions that hold this screen** (the version on the preview; no published version holds it yet).
- **Please do not send `"shuffle": true` before part 3 works on that same server.**

## 3. Door C — one new mode

```
POST /api/choice/papers
```

The same door, the same session rules, the same `request_key` rule, the same answer as for `pick`, `random` and
`misfire`. Only the body is new:

```json
{ "exam": "jee-main",
  "request_key": "7f0c6a52-2f0e-4c57-9a55-1f4f6f1f0a11",
  "mode": "shuffle",
  "counts":   { "Physics": 10, "Chemistry": 10, "Mathematics": 10 },
  "chapters": { "Physics":     ["4b4ff9a5-85ba-5325-83cd-60f2994acc57", "<chapter test id>"],
                "Chemistry":   ["<chapter test id>"],
                "Mathematics": ["<chapter test id>", "<chapter test id>", "<chapter test id>"] } }
```

Answer, 200 or 201 (plain, or in your usual envelope with `meta`):

```json
{ "set_id": "<the new paper's id>" }
```

### 3.1 The fields

| Field | What it is |
| --- | --- |
| `counts` | **How many questions of each subject.** Always all three keys; each a whole number, 0 or more. The website **never shares a total out itself**: it is always told the number of each subject. |
| `chapters` | For **every subject whose count is more than 0**: the chapters the student ticked in that subject, as the **set ids of your JEE Main chapter-wise tests** (the `id` of the catalogue row, the same id door B is asked with). A subject whose count is 0 is not listed. |
| `request_key` | A UUID. **The same key = the same paper**: a retry (slow network, double tap) returns the **same** `set_id` and never makes a second paper. A new ask (also the same numbers asked again later) has a new key and gets a **new** random paper. |

### 3.2 What the app has already made sure of before it asks

- `counts`: three whole numbers from 0; their sum is from 1 to `max_questions` (75); no subject more than
  `max_per_subject` when you send one.
- No subject is asked for more questions than its ticked chapters hold, **by the `count` of your chapter-wise
  catalogue** as the app's server read it up to about four minutes earlier.
- `chapters`: only subjects with a count; each list has at least one id, no id twice, in the catalogue's order; at
  most all chapters of the subject (today Physics 30, Chemistry 24, Mathematics 27).
- Every retry of the same ask carries the same `request_key`.

**The website must check all of it again: the app is not to be trusted.**

### 3.3 What the website does

**Checks → 422 with one plain sentence** in `error.message` (the app shows it to the student as it is, and keeps the
ticked chapters and the numbers on the screen):

| Check | A sentence that fits |
| --- | --- |
| `counts` is not three whole numbers from 0, or their sum is 0 | "Kam se kam ek sawaal maango." |
| the sum is more than 75 (or your `max_questions`); a subject is over `max_per_subject` | "Ek paper mein 75 se zyada sawaal nahi ho sakte." |
| a subject has a count but no usable chapter (no list, an empty list, no id of a **published JEE Main chapter-wise test of that subject**) | "Physics ka koi chapter nahi chuna hai." |
| a subject is asked for more questions than its listed chapters hold | "Chune hue chapters mein Physics ke itne sawaal nahi hain. Ginti kam karo." |

An id in `chapters` that is not a published chapter-wise test of that subject: leave it out and go on with the rest
(then the checks above decide). A listed chapter under the wrong subject gives nothing.

**Picking the questions, subject by subject.** For a subject with count *n*:

1. **The pool** = every question of the chapter-wise tests listed for that subject (exactly the questions door B
   lists for those chapters). No question twice.
2. **New first.** *New* = a question this student has **not** had in an earlier Student Choice paper
   (`test_kind: "choice"`, made by any mode) **that the student started**. Take the *n* questions **at random from
   the new ones**.
3. **Only if the new ones are fewer than *n*:** take all the new ones, and the rest **at random from the old ones**
   (best: the ones seen longest ago first). **Never refuse a paper because questions repeat.**
4. **Fully random inside the pool:** every question of the pool has the same chance. No fixed share for a chapter,
   no fixed share of single-correct and numerical. (Part 10 adds the two things a student may ask for himself: twice
   the chance for a chapter, and a count of its own for a chapter. Without them, this rule stands as written.)

**The paper.** Exactly what door C makes today for `pick` (nothing new to invent):

| Attribute | Value |
| --- | --- |
| `test_kind` | **`"choice"`**, exactly, on the set **and** on its result (the app decides by it: the page says "Student Choice", the Dream College meter never counts it) |
| `title` | short, as today, for example "Student Choice · 30 Q · 29 Nov" |
| `exam` | "JEE Main" |
| `rules` | `{ "correct": 4, "wrong": -1, "skipped": 0, "minutes": <see below> }` |
| order | Physics, then Chemistry, then Mathematics; inside a subject single-correct first, then numerical (as for `pick`) |
| every question | keeps its own subject, pieces, answer key and solution, as in the chapter-wise test it came from |
| owner | this student only; in no catalogue; never shown to another student |

**The minutes.** `counts.Physics × 2.4 + counts.Chemistry × 1.6 + counts.Mathematics × 3.2` (or the
`minutes_per_question` door A sends), **rounded up to a whole minute**. No 180-minute cap on a made paper (unchanged
rule). **The app shows this time to the student before the paper exists, so the paper must have exactly it.**

| counts (P / C / M) | minutes |
| --- | --- |
| 10 / 10 / 10 | 72 |
| 25 / 25 / 25 | 180 |
| 5 / 10 / 0 | 28 |
| 6 / 0 / 5 | 31 (30.4 rounded up) |
| 0 / 0 / 75 | 240 |
| 1 / 0 / 0 | 3 (2.4 rounded up) |

**From here it is an ordinary paper:** its page, start, autosave, deadline, result, analysis, solutions, AI
solutions, My Tests, retry. The app opens `GET /api/my/sets/<set_id>` and the student starts it with
`POST /api/sets/<set_id>/start`, as for every paper.

### 3.4 What the student sees for each answer

| The website answers | The student sees |
| --- | --- |
| 200 or 201 with a good `set_id` (6 to 80 letters, digits, `-` or `_`) | the new paper's page. The ticked chapters stay ticked, so the next random paper from them is one tap away |
| 404 or 405 | "Random sawaal abhi jeelive.ai se jud raha hai. Thodi der mein yeh khul jayega; aapke chapters aur ginti yahin rahenge." |
| 422, 409, 429 or another 4xx with `error.message` | that sentence, as the website wrote it |
| 401 | the app renews the session and sends the same request again, with the same key |
| 5xx, or a technical text | "The website is not answering right now. Your saved work is safe. Please try again in a moment." |
| 200 without a usable `set_id` | "Paper ban nahi paaya. Dobara try karo." |

A daily limit on made papers, if you have one, counts these papers like the others (429 with a plain sentence).

## 4. How the app shares out a total (for your information: the website only receives `counts`)

The total is shared **equally over the subjects that have a ticked chapter**; one or two left over go to Physics,
then Chemistry (the same rule as the Random mock). A subject that cannot give its share gives what its ticked
chapters hold, and the others make up the rest.

| The student ticked chapters in | Total | `counts` sent (P / C / M) |
| --- | --- | --- |
| all three subjects | 30 | 10 / 10 / 10 |
| all three subjects | 10 | 4 / 3 / 3 |
| all three subjects | 11 | 4 / 4 / 3 |
| all three subjects | 75 | 25 / 25 / 25 |
| Physics and Maths only | 11 | 6 / 0 / 5 |
| Chemistry only | 10 | 0 / 10 / 0 |
| all three, but the ticked Physics chapter has only 7 questions | 30 | 7 / 12 / 11 |

The student may then change any subject with − 5, − 1, + 1, + 5 (for example 5 / 10 / 0); one subject may take the
whole paper (0 / 0 / 75). The app never lets a number pass what the ticked chapters hold, the top for a subject, or
the top for a paper.

## 5. What the student sees in the app (already built; nothing to do for the website)

- First screen of Student Choice: the card "Sawaal khud chuno" says "Subject, phir chapters. Phir sawaal khud chuno,
  ya bas ginti batao: unhi chapters se random sawaal aa jayenge."
- Step 1 "Chapters chuno" (unchanged): once a chapter is ticked, a second button appears above the bar:
  **"Random sawaal: bas ginti batao"**. The bar's own button "Sawaal chuno" (ticking questions one by one) is as before.
- Step 2 "Random sawaal":
  - a head: "Bas ginti batao.", how many chapters are ticked, and how many questions each subject's ticked chapters hold;
  - **"Poora paper · kitne sawaal"**: quick totals (5, 10, 15, 20, 25 a subject) and − 5 / − 1 / + 1 / + 5, with the
    paper's time and marks;
  - **one row for each subject that has a ticked chapter**, with its own − 5 / − 1 / + 1 / + 5 and its minutes;
  - a line for subjects without a ticked chapter ("… ka koi chapter nahi chuna hai, isliye wahan se sawaal nahi aayenge.");
  - the line: "Sawaal aapke chune chapters se random aate hain. Jo sawaal aap pehle kisi Student Choice paper mein kar
    chuke ho, woh tabhi aate hain jab naye kam padein." (written on the app's server; it can change without an app update);
  - the bar: "30 sawaal · 1 hr 12 min", "Phy 10 · Chem 10 · Maths 10", **"Paper banao"**.
- "Paper banao" opens the sheet "Aapka paper": the make-up subject by subject with its minutes, the marks, and
  **"Haan, paper banao"**. Only this button asks door C.
- No question is shown on this way: the paper is made straight away.

## 6. What our side does (for your information)

- App server (`backend/choice.py`): reads `shuffle` from door A and passes it to phones in `GET /api/choice/bank` as
  `"shuffle": true | false`, with the line of part 5. Nothing is stored. Door C goes to you as the student's own
  request, exactly like the other modes.
- Phones: the counting only (`frontend/src/choice/shuffle.ts`) and one screen (`frontend/app/choice/shuffle.tsx`).
  The ticked chapters are kept on the phone, as before. Nothing about a student's choice is stored on our server.
- For the owner's eyes only, the preview workspace can open the screen before your part exists; it then says
  "PREVIEW" on the screen. Students' servers never read that switch.

## 7. Before students: one live run with a TEST account

Please tell us when parts 2 and 3 answer on live (or on a test setup we can reach). We then run, with a TEST account
only: door A says `shuffle`; a total over three subjects; two subjects only; one subject only; a per-subject ask;
the same `request_key` twice = the same `set_id`; a 422 sentence shown as written; the paper's `test_kind`, order,
minutes; start, one answer, hand in, result, analysis, My Tests; a second paper from the same chapters brings new
questions first. Only after that run does the owner publish the app and you open `shuffle` for students.

## 8. Questions for the owner (each has the default this note is written with)

| | Question | Default used above |
| --- | --- | --- |
| A | Which earlier questions count as "already had"? | Those of a Student Choice paper the student **started**. A paper made and never started does not count. |
| B | Should questions the student did in a **whole chapter-wise test** also count as "already had"? | **No**: only Student Choice papers (the owner's words were about Student Choice). Saying yes is only a wider "old" list on your side; the app does not change. |
| C | When the new ones are not enough, which old ones first? | The ones seen longest ago. |

## 9. Checked on our side (29 Nov 2026)

- The counting: 34 of 34 checks (`tests/choice_shuffle_check.js`), among them every total from 0 to 80 on 36
  different sets of ticked chapters: the sum is right, no subject gives more than it has, the shares are as equal as
  the chapters allow.
- The app's server: 12 of 12 (`backend/tests/test_choice.py`): only an exact `true` opens it; `pick`, `random` and
  `misfire` do not move with it.
- The screen in the web preview, with the browser answering in place of door C (TEST account A; nothing written
  anywhere): 58 of 58 checks at 390 wide and 58 of 58 at 320 wide (`tests/choice_shuffle_look.py`): switch off =
  nothing new anywhere; switch on = the button, the screen, the totals, the tops, the sheet, one key for every retry,
  the 422 sentence shown as written, 404, and a made paper's page opening.
- The whole app walked once after the change, 22 screens at 390 and at 320 wide: all came up, none threw.
- The app's weight: + about 11 KB of code (+0.2 %), no new picture, font, sound or library.
- **Not checked:** a real paper of this kind (door C does not make one yet); new-first (it is the website's part); a real phone.

---

## 10. Two more things on the same screen: "Zyada ×2" and a chapter's own count (added 29 Nov 2026)

**In one line:** on the "Random sawaal" screen every ticked chapter is now in one of three states. The student
changes the state himself; the website only has to obey two optional fields of the same door C mode. **With neither
field sent, door C is asked exactly as in Part 3**, word for word.

### 10.1 The owner's rules (decided by the owner on 29 Nov 2026; do not change them without him)

| A ticked chapter is | What it means for the paper |
| --- | --- |
| **Random** (every chapter starts so) | its questions come by chance, in the part of the subject's count that is left after the fixed chapters |
| **"Zyada ×2"** | random, and **every question of this chapter has twice the chance** of a question of the subject's other random chapters. **The count is not promised**, and the app's screen says so |
| **A count of its own** ("pakki ginti") | **exactly so many questions from this chapter.** It gives none of the random ones, and "Zyada" cannot be put on it |

1. **A subject's count = its fixed chapters' counts + its random questions.** The app never lets a subject's count go
   below the sum of its fixed chapters. When every ticked chapter of a subject has its own count, the subject's count
   is exactly their sum.
2. **The random questions of a subject come only from its chapters that have no count of their own.**
3. **"Zyada" is weighed inside one subject only**, among its random chapters. When all random chapters of a subject
   are "Zyada", they are equal again (the same as none).
4. **"Pehle naye sawaal" (rule 4 of Part 1) holds in both:** in a fixed chapter's questions, and in the random ones.
5. Everything else is Part 1: 75 at most, +4 / −1 / 0, the time by subject from `counts`, the order of the paper.

### 10.2 Door A — two more words

```json
{ "pick": true, "random": true, "misfire": true,
  "shuffle": true, "shuffle_more": true, "shuffle_exact": true,
  "max_questions": 75, "max_per_subject": null,
  "minutes_per_question": { "Physics": 2.4, "Chemistry": 1.6, "Mathematics": 3.2 } }
```

| Field | Meaning | Missing or anything but `true` |
| --- | --- | --- |
| `shuffle_more` | door C obeys `more` (10.3): the app shows the "Zyada ×2" chip | no chip anywhere; `more` is never sent |
| `shuffle_exact` | door C obeys `exact` (10.3): the app shows − / + on every ticked chapter | no − / + on a chapter; `exact` is never sent |

- Both are read **only while `shuffle` is `true`**. Each can be opened without the other. Only the JSON value `true`
  opens one.
- **Please do not send either before 10.3 works on that same server.**
- The same clock as Part 2: a change shows on phones within about 2 to 4 minutes, without a new app build **for app
  versions that hold these screens** (the version on the preview; no published version holds them yet).

### 10.3 Door C — two optional fields of mode `"shuffle"`

```json
{ "exam": "jee-main",
  "request_key": "0d3c1f6e-9a7b-4e0c-8d2a-5b6f7a8c9d10",
  "mode": "shuffle",
  "counts":   { "Physics": 12, "Chemistry": 12, "Mathematics": 6 },
  "chapters": { "Physics":     ["<p1>", "<p2>", "<p3>"],
                "Chemistry":   ["<c1>", "<c2>", "<c3>"],
                "Mathematics": ["<m1>", "<m2>"] },
  "more":     { "Physics": ["<p2>", "<p3>"], "Mathematics": ["<m1>"] },
  "exact":    { "Physics": { "<p1>": 5 }, "Chemistry": { "<c2>": 2, "<c3>": 10 } } }
```

Read it so: Physics 12 = **5 from p1** + 7 random from p2 and p3 (both "Zyada", so equal). Chemistry 12 = **2 from
c2** + **10 from c3** + 0 random (c1 gives nothing). Mathematics 6 = 6 random from m1 and m2, with every question of
m1 at twice the chance of a question of m2.

| Field | What it is |
| --- | --- |
| `more` | optional. For a subject: the **"Zyada ×2" chapters**, a list of ids out of that subject's `chapters`. Left out when no chapter is marked |
| `exact` | optional. For a subject: **chapter id → its own count** (a whole number, 1 or more), ids out of that subject's `chapters`. Left out when no chapter has a count |
| `counts`, `chapters`, `request_key` | exactly as Part 3. `chapters` still lists **every** ticked chapter of a subject that gives a question, the fixed ones too. `counts` is still the whole count of the subject, fixed and random together |

**What the app has already made sure of before it asks** (the website must check it all again):

- every id in `more` and in `exact` is in that subject's `chapters`; **no chapter is in both**;
- an `exact` count is from 1 to the chapter's `count` in your catalogue (as the app's server read it up to about four
  minutes earlier);
- a subject's `exact` counts add up to **no more than its `counts`**; when all its chapters are in `exact`, exactly to it;
- a subject's random part (`counts` − its `exact` counts) is **no more than its random chapters hold**;
- `more` is sent for a subject only when it has a random part and at least two random chapters;
- the same marks and counts give the same body, and every retry carries the same `request_key`.

**Checks → 422 with one plain sentence** in `error.message` (shown to the student as written; the ticks, marks and
counts stay on the screen):

| Check | A sentence that fits |
| --- | --- |
| an `exact` count is not a whole number from 1, or is more than the chapter's questions | "Is chapter mein itne sawaal nahi hain. Ginti kam karo." (best with the chapter's name) |
| an `exact` chapter is not one of that subject's usable `chapters` | "Jis chapter ki ginti di hai woh chuna hua nahi hai." |
| a subject's `exact` counts add up to more than its `counts` | "Chapters ki ginti subject ki ginti se zyada hai." |
| a subject's random part is more than its random chapters hold (or it has a random part and no random chapter) | "Chune hue chapters mein Physics ke itne sawaal nahi hain. Ginti kam karo." |

**Not a refusal:**

- an id in `more` that is not one of the subject's `chapters`, or that also has a count in `exact`: **leave it out**
  and go on (the student loses nothing that was promised);
- all random chapters of a subject in `more`: equal chance, as if none were;
- `more` or `exact` for a subject whose count is 0: nothing to do.

**Picking, for a subject with count *n*:**

1. **Each fixed chapter** (`exact`: chapter → *k*): the pool is that chapter's questions. Take *k*: **at random from
   the new ones**; only if the new ones are fewer than *k*, all of them and the rest from the old ones (seen longest
   ago first), exactly as steps 2 and 3 of Part 3.3. Never refuse because questions repeat.
2. **The random part** *r* = *n* − the sum of the fixed counts: the pool is every question of the subject's listed
   chapters that have **no** count of their own. Take *r* by the weighted draw of 10.4, **new ones first**; only if
   the new ones are fewer than *r*, all of them and the rest from the old ones (seen longest ago first).
3. No question twice in a paper.

The paper itself (kind, title, rules, order, owner, minutes) is Part 3.3, unchanged: `test_kind` `"choice"`, minutes
from `counts`, Physics then Chemistry then Mathematics, single-correct first.

### 10.4 "Twice the chance", exactly

Give every question of the random pool a weight: **2** if its chapter is in `more`, **1** otherwise. Draw the
questions **one at a time, without putting one back**; at each draw a question's chance is its weight divided by the
sum of the weights still in the pool. (Any method with the same result is fine.)

| Physics, random part 10; new questions: chapter A 40, chapter B 60 | Share of A at the first draw | About how many of the 10 come from A |
| --- | --- | --- |
| nothing marked | 40 / 100 = 40 % | 4 |
| **A is "Zyada"** | 80 / 140 = 57 % | 5 to 6 |
| **B is "Zyada"** | 40 / 160 = 25 % | 2 to 3 |
| both marked | 40 % (equal again) | 4 |

It is a chance, so one paper can differ from these numbers. That is why the app says "Ginti pakki nahi hoti", and why
a student who wants a number uses a chapter's own count instead.

**"Zyada" and "new first":** new first wins. The weights choose **among the new questions**; an old question comes
only when the subject's new random questions are fewer than the random part (owner: 10.8, D).

### 10.5 How the app shares out a total when chapters have their own counts (for your information)

The website still only receives `counts`. The total is shared out equally as in Part 4, but **no subject gets less
than the sum of its fixed chapters**; a question or two left over go to Physics, then Chemistry, among the subjects
with the fewest.

| Fixed counts (sum by subject P / C / M) | Total | `counts` sent (P / C / M) |
| --- | --- | --- |
| 4 / 0 / 0 | 30 | 10 / 10 / 10 (the 4 are inside Physics' 10) |
| 20 / 0 / 0 | 30 | 20 / 5 / 5 |
| 10 / 0 / 0 | 15 | 10 / 3 / 2 |
| 4 / 2 / 1 | 3 (below the fixed 7) | 4 / 2 / 1 |

The student may then change a subject (never below its fixed sum) and any chapter's count. Fixing a chapter can lower
what its subject can give: a subject with a fixed chapter gives at most its fixed counts + what its **random**
chapters hold.

### 10.6 What the student sees in the app (already built; nothing to do for the website)

- Step 1 "Chapters chuno": when a subject has two or more random ticked chapters, each of them carries a chip
  **"Zyada ×2"** (a tap puts it on or off). A chapter that has its own count shows "Pakki ginti · 4" instead. One
  line says that "Zyada" works on Random sawaal only, not on questions chosen by hand.
- Step 2 "Random sawaal": under each subject's count a bar **"Chapters · 3 · 1 pakke · 1 Zyada ×2"**; a tap opens the
  subject's ticked chapters. Each row: the chapter, its questions, its state ("Random", the chip, or "Pakki ginti"),
  and − / + for its own count.
- The sheet "Aapka paper" names the chapters with their own counts ("Pakki ginti: Kinematics (5)") and the "Zyada ×2"
  chapters, before "Haan, paper banao".
- Ticks, marks and counts are kept on the phone only. Unticking a chapter takes its mark and its count away.
- "Sawaal khud chuno" (mode `pick`), "Random mock" and everything else are untouched.

### 10.7 Before students

One more live run with a TEST account, after the run of Part 7: door A says the two words; a paper with one fixed
chapter (its count is exact in the made paper); every chapter of a subject fixed; one "Zyada" chapter; a fixed and a
"Zyada" chapter together; a wrong id in `more` is left out; a too large `exact` count is refused with its sentence;
the same `request_key` twice = the same paper; new questions first in a fixed chapter.

**Twice the chance cannot be shown by one or two papers.** Please send your own count with it: for example 2,000
papers drawn in a test for one set of chapters, with the share of questions that came from the "Zyada" chapter beside
the share 10.4 expects.

### 10.8 Questions for the owner (each has the default this part is written with)

| | Question | Default used above |
| --- | --- | --- |
| D | "Zyada" against "pehle naye sawaal": which wins? | **New first wins.** "Zyada" chooses among the new questions; a chapter whose questions the student has all had gets no extra pull until the new ones run out. |
| E | A fixed chapter with fewer **new** questions than its count | The count is still exact: the old ones fill it (seen longest ago first). Never a refusal. |
| F | A wrong chapter id | In `more`: left out, the paper is made. In `exact`: refused with a sentence, because an exact count was promised. |

### 10.9 Checked on our side (29 Nov 2026)

- The reading of the marks, the limits and the words for door C: 92 of 92 checks (`tests/choice_plan_check.js`), among
  them 216 plans (tops, ticks, counts) whose floors fit their rooms, 4,320 random taps on 36 pools (every allowed +
  is kept whole, no other subject moves, the paper never passes its top), every total from 0 to 80 on those 216
  plans, and the old sharing-out compared with the new one on 14,200 totals without fixed counts: identical.
- The counting of Part 9 again: 34 of 34 (`tests/choice_shuffle_check.js`), unchanged.
- The app's server: 12 of 12 (`backend/tests/test_choice.py`): each word opens only with an exact `true` and only on
  an open `shuffle`; the two do not move each other.
- The screens in the web preview, with the browser answering in place of door C (TEST account A; nothing written
  anywhere): 91 of 91 checks at 390 wide and 91 of 91 at 320 wide (`tests/choice_marks_look.py`): both words off =
  nothing new anywhere and door C asked as before; "Zyada" only; counts only; both together; the sheet; `more` and
  `exact` as sent; one key for every retry; unticking; the marks kept after the page is opened again.
- The screens of Part 9 again: 58 of 58 at 390 and at 320 wide; the owner's preview look: 7 of 7.
- The app's weight, measured on the Android bundle after all of 29 Nov's work (this part, the four levels, the
  strip on a shift card, the new Misfire button): the code a phone loads is + 34.9 KB (+0.65 %) against the numbers
  kept on 28 Nov; no new picture, font, sound or library.
- **Not checked:** a real paper with `more` or `exact` (door C does not know them yet); the double chance itself (it
  is the website's draw); a real phone.
