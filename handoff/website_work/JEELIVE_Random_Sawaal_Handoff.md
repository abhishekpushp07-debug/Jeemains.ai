# JEELIVE.AI: Student Choice "Random sawaal" — what the website must build (29 Nov 2026)

(Copy and paste this whole file into the website project's chat. It is complete on its own.)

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
   no fixed share of single-correct and numerical.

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
