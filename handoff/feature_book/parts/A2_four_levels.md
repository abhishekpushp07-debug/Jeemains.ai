# Part 12 — The four levels and the tags pipeline (new in version 8)

*The same text as the website note `JEELIVE_Tags_Pipeline_Handoff.md`.* Original title: JEELIVE.AI: the tags pipeline, what the website gives the app (29 Nov 2026)

(Owner: paste this whole file into the website project's chat, or attach it there.)

Written by the app side on 29 Nov 2026, in answer to the website's plan of the same day (the levels, the final tag
list, Phases 1 to 3). It covers the chapter-wise pipeline, Student Choice, the AITS to Matched pipeline, and the
Analysis of each. It adds to the tags note of 29 Nov (book version 7, Part 9); nothing in that note is taken back.

**Revised later on 29 Nov 2026: four levels in place of the seven bands.** The owner decided on four levels (Easy,
Medium, Hard, Extremely hard), and the website has put its own limits on them. **Part 1 is written anew** and says the
one thing the app needs: the three old level names stay for the phones students hold today, and the fourth level comes
in a new field. The other parts changed only where they spoke of bands. Whatever an earlier copy of this file said
about seven bands (`band`, `difficulty.bands`, `copy.bands`, `compare.by_band`, a `band` tag) is withdrawn: please do
not build it for the app.

## Owner ke liye, chhote mein (Hinglish)

- **Level ab 4 hain: Easy, Medium, Hard, Extremely hard.** Purane 7 band hat gaye. Level website tay karti hai (seema
  usne khud laga li hai); app sirf dikhata hai, app ko seema pata hone ki zaroorat nahi.
- **Purane phone (jo build abhi students ke paas hai) teen hi naam jaante hain.** Isliye website se maanga hai: purane
  teen level waise hi aate rahein (Extremely hard wale sawaal Hard mein gin kar), aur chautha level **ek naye field**
  (`level`) mein aaye. Naya phone naya field padhta hai aur chaaron level dikhata hai: Difficulty, Comparative, Qs by Qs
  aur Solutions mein.
- **Jis sawaal ka card nahi juda,** use website "Medium" bhejti hai (website ka faisla). "Not rated" tabhi dikhta hai
  jab website us sawaal ka level bilkul na bheje.
- **Aaj live par mila (TEST account, sirf padh kar):** chapter test ke Analysis mein na chapter aata hai na level;
  Student Choice paper mein chapter aata hai ("Biomolecules"); Misfire Mock mein number ke saath ("08 Redox Reactions").
  Ek hi naam hona chahiye (Part 4.4).
- **Aapke faisle Part 11 mein hain,** har ek ke saath default likha hai. (A) ab tay hai: phone chaar level dikhata hai.
  Website ke do sawaal (F: PYQ / BITSAT ka level, G: tag list final) ka jawab abhi aapne nahi diya hai; woh aap hi
  website ko denge.
- **App mein:** chaar level wali screens preview mein ban gayi hain aur agle store build mein jayengi; students ko abhi
  kuch naya nahi dikhta. Tags students ke liye band hain, jab tak ek TEST paper live par check na ho.

---

## Part 0. How to read this

- **Who owns what.** The website owns the questions, the cards (tags), the matching, the papers, the attempts and the
  analysis. The app and its server read nothing and match nothing: they carry what the website says and draw it.
- **Phones cannot change.** No app update is sent before **July 2027** (your message says June). By the app side's
  records the store build that carries the work of 29 Nov (the five tag shapes, the 2027 Jan Attempt, and now the four
  levels) has not been made yet. After it, a screen cannot change; the app's own server can, with the owner's Publish.
  **The build students hold today is older than all of that:** it reads the three old level keys only.
- **Your Phases 1 and 2 touch the app in one place only:** the level of a question in the analysis. Part 1 says what
  to send.
  **Parts 3 to 10 are your Phase 3** (the app's pipeline), written now so that nothing in Phases 1 and 2 has to be
  built twice.
- **"Run today"** = run on 29 Nov 2026 against the live website through the app's preview, TEST accounts only, reads
  only (a sign-in, then GETs). **"Read from the code"** = not run.

**Live today (29 Nov 2026), read only**

| Door | Answer |
| --- | --- |
| `GET /api/question-tags/<set_id>` | 404 (not built) |
| `GET /api/matched`, `GET /api/shift-papers` | 404 (not built) |
| `GET /api/choice/bank?exam=jee-main` (signed in) | 200: `pick` true, `random` true, `misfire` true, `max_questions` 75 |
| `GET /api/series/all-india-jee` | 200: 9 Dec 2026 to 27 Jan 2027, 50 days |
| chapter-wise catalogue, first page of each subject | every test still has `rules.minutes` 60 |

---

## Part 1. The four levels: what the website sends

**Short answer: keep the three old level keys exactly as they are, and add one new field, `level`, on every question.**
The phone knows no limits and decides no level: it writes the level the website sends, gives it a colour, and counts
the student's own right, wrong and left answers under it.

### 1.1 Two kinds of phone

| Phone | What it reads | What it draws |
| --- | --- | --- |
| **The build students hold today.** It cannot change | only the old keys `easy`, `moderate`, `tough`, `unrated` | three levels. A question that is Extremely hard is counted inside the third |
| **The next store build** (built, on the app's preview only; not published) | `questions[].level` first. A paper in which no question carries `level` is drawn from the old keys, exactly as today | four levels: Easy, Medium, Hard, Extremely hard |

### 1.2 What to send

| The website's level | Old key, as today | New field `questions[].level` |
| --- | --- | --- |
| Easy | `easy` | `"easy"` |
| Medium | `moderate` | `"medium"` |
| Hard | `tough` | `"hard"` |
| Extremely hard | `tough` | `"extreme"` |
| a question without a card | `moderate` (your decision of 29 Nov: it is Medium) | `"medium"` |
| no level at all | `unrated` | left out, or null |

1. **The old keys stay, in every answer of `GET /api/attempts/<id>/analysis`** (personal and comparative):
   - `questions[].difficulty` is `easy`, `moderate`, `tough` or `unrated`;
   - `difficulty.all` and every `difficulty.by_subject[].levels` carry those four keys, each with `count`, `correct`,
     `incorrect`, `skipped` (`all` also `attempted` and `accuracy`);
   - `compare.by_difficulty[].level` is one of them;
   - `copy.levels` has a name for each of the four.
   **Nothing may be sent under a fourth key there.** A key the old phone does not know is in no row and no bar, and no
   error is shown (run on 29 Nov with other keys: only the `easy` row was left).
2. **The names of the old keys become "Easy", "Medium", "Hard"** (`copy.levels.easy`, `.moderate`, `.tough`), and
   "Not rated" for `unrated`. The words Moderate and Tough go (the owner's decision). An old phone then shows three
   rows, Easy, Medium and Hard, and its Hard row holds the Hard and the Extremely hard questions together. Nothing
   wrong is shown; the fourth level is only not shown apart.
3. **The new field: `questions[].level`**, on every question of the same answers: `"easy"`, `"medium"`, `"hard"` or
   `"extreme"`, in small letters. (The phone also reads `"moderate"` as medium, `"tough"` as hard and
   `"extremely hard"` / `"extremely_hard"` as extreme; anything else is no level. Please send the four.)
   - **One question with a `level` makes the whole paper a four-level paper.** The new phone then makes the
     Difficulty rows itself: for each level, the questions that carry it and the student's own `outcome` (`correct`,
     `incorrect`, `skipped`), for the whole paper and for each subject. `difficulty.all` and
     `difficulty.by_subject[].levels` are not used for those rows (they stay for the old phones).
   - A question without `level` in such a paper takes the level of its old key (`easy` Easy, `moderate` Medium,
     `tough` Hard); with `unrated`, or with nothing, it is written "Not rated".
   - **So: `level` on every question of a paper, or on none.**
4. **Words** (optional): `copy.levels.medium`, `.hard`, `.extreme` (and `.easy`, `.unrated`, which both phones share),
   up to 24 characters each. Without them the new phone writes "Easy", "Medium", "Hard", "Extremely hard",
   "Not rated". Under a chart's bar a word for `extreme` longer than 9 characters is drawn "Ext. hard".
5. **Comparative: `compare.by_level`**, four rows in the shape of the old ones:
   `[ { "level": "easy" | "medium" | "hard" | "extreme", "you": <accuracy or null>, "them": <accuracy or null> } ]`.
   `compare.by_difficulty` stays, with the three old keys. Without `by_level` the new phone draws the three old rows
   in "Difficulty par Accuracy".
6. **Where the level came from.** For a question rated from its card: `questions[].difficulty_source` = `"paper"`, and
   `difficulty.sources` counts it under `paper` (both phones print "N sawaal paper ke tag se"). A new source needs its
   words in `copy.level_sources`; without them the phone prints the key itself.
7. **`difficulty.unlock` = `null` for a paper whose level comes from the card only.** Otherwise the old phone promises
   that students' results will rate the question later. (The new phone never prints that sentence on a four-level
   paper.) Run on 29 Nov: live sends `unlock` = `{ "have": …, "need": 10, "unrated": … }` on every chapter test,
   Student Choice paper and Misfire Mock that was opened.
8. **`difficulty.leak` and `difficulty.tough_solved` follow the old keys, for both phones:** the leak is about the
   questions sent as `easy` (it is shown when `difficulty.all.easy.count` is above 0); `tough_solved` lists the
   questions sent as `tough` that the student got right, which are the Hard and the Extremely hard ones. The new
   phone's heading over that list is "Hard aur Extremely hard sawaal jo aapne nikale".
9. **Ready-made sentences are yours.** `overview.verdict.text` and `overview.next3[].title` / `.detail` are printed as
   they come, so they may name any of the four levels. Their `section` must stay one of `overview`, `performance`,
   `potential`, `quality`, `time`, `difficulty`, `journey`, `qs` (or `questions`); any other word makes the button do
   nothing.
10. **The report PDF and the scorecard picture are drawn by the website.** The app only downloads them, so they can
    show the four levels from the first day, also for a student on an old phone.
11. `analysis_version` and `rules_version` are not read by the app. A new number alone changes nothing on a phone.

### 1.3 Place by place

| Place in the app | The phone students hold today | The next store build, on a paper with `level` |
| --- | --- | --- |
| Analysis → Difficulty: the table and the bar chart | `difficulty.all` (a subject open: `by_subject[].levels`); only the four old keys are drawn; a row's name is `copy.levels[key]` | one row for each of the four levels the paper has, counted on the phone; Easy green, Medium amber, Hard red, Extremely hard deep maroon |
| The small heading of that section | "EASY · MODERATE · TOUGH" (fixed in that phone) | the four words in capitals |
| "Leak: Easy sawaal" | `difficulty.leak`, when `difficulty.all.easy.count` is above 0 | the same |
| The solved hard questions | `difficulty.tough_solved`, under "Tough sawaal jo aapne nikale" (fixed in that phone) | the same list, under "Hard aur Extremely hard sawaal jo aapne nikale" |
| "N sawaal abhi Not rated hain. Jaise-jaise…" | whenever `difficulty.unlock` is there | never |
| Qs by Qs: the level beside the subject; Solutions: the line over a solution | `copy.levels[questions[].difficulty]` | the level's word from `questions[].level` |
| Comparative → "Difficulty par Accuracy" and the gap line | one row for every entry of `compare.by_difficulty[]` | `compare.by_level[]` (four rows); the three old rows when it is not sent |

**Words fixed in the phone students hold today** (they cannot change): the heading "EASY · MODERATE · TOUGH" and
"Easy, Moderate aur Tough sawaalon par aapka haal, aur Easy marks ka leak."; "Leak: Easy sawaal"; "Tough sawaal jo
aapne nikale. Yeh woh sawaal hain jo zyadatar students se nahi bane."; in Score Potential "Jo Tough sawaal class mein
bhi 25% se kam bane aur aapse galat hue" and "…chhode hue Easy sawaalon ko dete". With point 2 the rows under that
heading read Easy, Medium, Hard.

### 1.4 What was run

`tests/four_levels_check.py` in the app project: TEST account A opened its finished chapter test "08 Redox Reactions"
(16 questions); the website's real analysis answer was changed in the browser on its way to the app (nothing was
written anywhere). 54 of 54 checks at 390 wide and 54 of 54 at 320 wide.

| The answer played | What the next store build drew |
| --- | --- |
| The real answer, as it is today | exactly what the phone draws today (compared with a copy kept before the change): one row "Not rated (16 sawaal)" |
| Three levels in the old keys, no `level` | exactly what the phone draws today: three rows under the website's own words |
| `level` on the questions (one question without it), the old keys beside it, `compare.by_level` | four rows in order with the four colours; every cell is the student's own count; the chart with "Ext. hard"; Qs by Qs, Solutions and Comparative with the four names; the question without `level` took its old key's level (Medium); the words Moderate and Tough nowhere |
| The same, with the website's own word for a level in `copy.levels` | that word everywhere |

**Not run:** a real answer of the website with `level` (it does not send one yet). The first TEST paper is the first
true run (Part 10).

---

## Part 2. Four names of the analysis that already mean something

Your pipeline uses the words tag, topic, type and level. In the analysis the app reads, they are taken:

| Field | What it is today | Rule |
| --- | --- | --- |
| `questions[].tag`, `copy.tags` | the **Attempt Quality** tag of a question (`perfect`, `slow_correct`, `wasted`, `concept_gap`, `costly_overtime`, `confused`, `smart_skip`, `not_seen`, `no_score`) and its words | never used for the AI's tags. A known key missing from `copy.tags` breaks every section that shows it (a short note takes the section's place) |
| `questions[].topic` | the **chapter's** name. Chapter rows open the questions whose `topic` equals the row's `name`; Misfire reads it as the chapter | never a topic or a sub-topic (Part 4.3) |
| `questions[].type` | `mcq` or `integer` | never the question's style (that is a tag, Part 3) |
| `questions[].difficulty` | `easy`, `moderate`, `tough`, `unrated` | stays as it is, for the phones students hold today (Part 1.2) |

`questions[].level` is the one **new** name the app reads (Part 1.2). The AI's topic, sub-topic and style are new
fields of your own choosing for your pages, and tags of the door for the app.

---

## Part 3. The final tag list, and where each tag can appear in the app

The list is saved as you wrote it (`memory/WEBSITE_REPLY_7BANDS_TAGS_29NOV.md` in the app project). The app never
reads the Excel or a card: it shows only what the analysis and the tags door send.

**What the phone can show:** a short text (a chip, and a table when questions share it), a note (a heading and a few
lines), a highlight card, and the JEE Main question a question matched. **Numbers are not drawn:** the door ignores a
number, so a score reaches a student only as a word you make from it.

| Your group | Tag | For students? | How it reaches the phone |
| --- | --- | --- | --- |
| Pehchaan | AITS ID, Mock, Question | as words only | door: `source`, for example "AITS Day 12 · Q 7" (the wording of Matched). A chip. **Never for a paper that is not released yet** (Part 11, E) |
| | Subject | already there | analysis and result: `subject`, exactly `Physics`, `Chemistry`, `Mathematics` |
| | MCQ / numerical | already there | `type`: `mcq` / `integer` |
| | Printed answer | already there | the paper's own key; not through tags |
| Raaste | Primary chapter | yes | analysis **and result**: `questions[].topic` (Part 4) |
| | Primary topic | yes | door: `topic` → chip, table "Topic-wise" |
| | Primary subtopic | yes | door: `subtopic` → chip, table "Sub-topic-wise" |
| | Secondary and Third (chapter, topic, subtopic) | optional | door: one more name of your choice, a list of up to 4 short texts → chips. Putting them into `topic` as a list counts the question in every one of those rows; do that only if you mean it |
| Level ke 6 score | Concept depth, Reasoning load, Execution load, Recall demand, Interpretation, Trap risk | not as numbers | optional word, for example `skill` = the heaviest load ("Concept", "Reasoning", "Calculation", "Recall", "Interpretation") → chip, table "Skill-wise" |
| Level | Difficulty /100 | no | not drawn |
| | Level (4) | yes | analysis: `questions[].level`, with the old keys beside it (Part 1.2). **Not through the door** |
| 15 aur score | Numerical emphasis, Graph presence, Visual presence, Graph reasoning, Directness, Time demand, Shortcut value, Chapter integration, Historical chapter significance, Internal repeat strength, Precision and constraints, Numerical entry | optional | each only as a word under a name of your choice ("Graph based", "Lengthy", "Multi-chapter"…). Every new name is a chip, and a table when shared |
| | Taxonomy evidence, Printed key alignment, Search evidence completeness | no | checks of the card itself; keep them on the website |
| Sawaal ki jaankari | Question style | yes | door: `type` → chip, table "Sawaal ka type" |
| | visual type | optional | a second value of `type`, or its own name |
| | estimated seconds | no | not drawn. If it ever becomes the Par time, read the caution below |
| | page number | no | |
| Hal ke saboot | decisive concept | yes | door: `concept` (up to 40 characters) → chip, table "Concept-wise"; or a note |
| | traps, shortcut, decisive step, solution route, kya maanga, di hui cheezein | optional | door: `notes`, up to 3 a question (heading up to 40 characters, text up to 600, maths in `$…$`), shown under the solution |
| | stem, options, poora solution | no | they are the question and its solution: the paper's own content, not tags |

**The budget on a phone, per question and per paper**

- **6 chips** on a question in Solutions, **3** in Qs by Qs. Order: `topic`, `subtopic`, `concept`, `type`, `skill`,
  `source`, then any other name in the order it first appears in the paper's answer. A seventh tag on a question is
  not drawn. The order is a line on the app's server: say which chips matter most (Part 11, D).
- **6 tables** a paper, 40 rows each, in the same order. A tag gives a table only when at least two questions share a
  value, not every question has the same value, and there are at most 40 values. Otherwise chips only.
- **3 notes** and **2 JEE Main questions** a question; **2 highlight cards** a paper.
- A tag's value: a text of up to 40 characters, or a list of up to 4 such texts.
- **Send only what students may read.** The door is public (Part 7).

**Caution, Par time.** The phone knows two sources of a question's Par time: `par_source` `"solvers"`, and everything
else, which it calls "paper standard" (`quality.par_from.solvers` and `.standard`). If the card's estimated seconds are
ever used as Par, tell the app side first.

---

## Part 4. The chapter pipeline (chapter-wise tests)

### 4.1 Today, on live (run today, TEST accounts)

| Paper | `questions[].topic` in the analysis | `performance.has_chapters` | Level |
| --- | --- | --- | --- |
| chapter-wise test ("12 Parabola", "01 Sets and Relations", "08 Redox Reactions") | `""`; the result's questions have no `topic` at all | false | every question `unrated`, source `none` |
| Student Choice paper (`test_kind` "choice") | the chapter without its number: "Biomolecules", "Current Electricity" | true | `unrated` |
| Misfire Mock (`test_kind` "misfire") | the chapter with its number: "10 Surface Tension", "08 Redox Reactions" | true | `unrated` |
| JEE Main PYQ paper (seen 27 Nov) | "Previous-year paper" | true | `unrated` |

So a student who finishes a chapter test reads "Not rated" and "Is paper ke sawaalon par chapter ka tag nahi hai" in
the app today.

### 4.2 What to send for a chapter-wise test (no app change, no new door)

1. **The chapter, for every question, from the set itself.** A chapter-wise test knows its chapter without any card:
   - `questions[].topic` = the chapter's name, in the **analysis and in the result** (`GET /attempts/<id>/results`; the
     app's Misfire pages and Offline Misfire read the chapter from the result);
   - `performance.has_chapters` = true;
   - `performance.subjects[].chapters[]`: `name`, `count`, `correct`, `incorrect`, `skipped`, `accuracy`, `lost`,
     `label` (`strong`, `steady`, `weak`, or null under 3 questions). `name` is letter for letter the `topic`;
   - `performance.weak[]`: `subject`, `name`, `wrong`, `skipped`, `lost`, `questions`.
2. **The level of every question** (through your link, "Jod"): Part 1.2. A question without a card is Medium (your
   decision of 29 Nov): `moderate` in the old key, `"medium"` in `level`. `unrated` only for a question you give no
   level at all.
3. **Saved analyses are built again** when a chapter or a level is added after students have finished the paper.
   Otherwise they keep reading "Not rated". With a line, the phone asks for the analysis again every time a result is
   opened.
4. Speed: the analysis answered in 450 to 950 ms through the app's server when it was measured on 28 Nov (23 to 46 KB
   for 75 questions; not measured again today). Please keep it under 1 s with the new fields.

### 4.3 Topic and sub-topic: through the tags door only

The analysis has no field for a topic that the phone draws, and `questions[].topic` is the chapter (Part 2). So in a
chapter-wise test the AI's topic and sub-topic reach the phone as the tags `topic` and `subtopic` of the door (Part 7):
chips on the question, and the tables "Topic-wise" and "Sub-topic-wise" in Performance. **Your pocket 5 can write them
into new analysis fields for the website's own pages; the app needs the door.** In a chapter test the chapter is the
same on every question, so the topic tables are the ones that say something.

### 4.4 One chapter, one name

The table of 4.1 shows two spellings of one chapter today ("Redox Reactions" in a Student Choice paper would be "08
Redox Reactions" in a Misfire Mock). The app prints what it gets. What must hold:

- Inside one analysis, a chapter row's `name` equals the `topic` of its questions (the row's tap finds them by it).
- Across papers, one chapter has **one** name: in the analysis, in the result, in Misfire's lists
  (`GET /my/misfire`, `GET /my/chapters`) and in the `chapters` a Misfire Mock is asked with. Otherwise one chapter
  becomes two rows.
- The AI's "Primary chapter" is mapped to that one list. A name outside it shows as a chapter of its own.
- "Previous-year paper" and "Uncategorised" are never listed as chapters by the app.
- Which spelling: Part 11, B. The app side's default is the name **without the number** ("Redox Reactions"), because
  All India, shift and PYQ papers have no chapter-test number.

### 4.5 What the student then sees in a chapter test's result

- Difficulty: on the phone students hold today, the rows Easy, Medium and Hard (Part 1.2, point 2); on the next
  store build, Easy, Medium, Hard and Extremely hard.
- Performance: the chapter's row and "Marks kis chapter se gaye"; with the door (next store build): "Topic-wise",
  "Sub-topic-wise".
- Qs by Qs and Solutions: the level, the chapter, the chips; under a solution the notes; under the question the JEE
  Main question it matched.

### 4.6 Still open from the earlier notes (not part of the tags pipeline)

- **Time of a whole chapter test:** Physics 2.4, Chemistry 1.6, Mathematics 3.2 minutes a question, rounded up, 180 at
  most (book Part 1.8). Today every test seen has 60.
- `class_level` (11 / 12) on the catalogue's chapter rows (note of 27 Nov): optional; not there today.

---

## Part 5. Student Choice

### 5.1 Today, on live

- Door A: `pick` true, `random` true, `misfire` true, `max_questions` 75 (run today).
- Checked through the app on 29 Nov with TEST account B: a random mock was made (door C), started, answered and
  submitted, and its result, Analysis and My Tests row were opened; `test_kind` "choice" on the result and in My Tests;
  the same `request_key` gave the same paper. A paper of picked questions was made too; its attempt was not started.
- A made paper's analysis has chapter names already (4.1), and no level.

### 5.2 What the pipeline adds for a made paper (and for a Misfire Mock: the same)

1. **Analysis: the level** of every question (Part 1.2), and the chapter in the one spelling (4.4). Same fields as
   4.2.
2. **The tags door answers under the made paper's own `set_id`,** with the ids its own result gives the questions
   (`questions[].id` of the analysis and of the result; run today: the two lists are the same ids).
3. **Tags live on the question, not in the paper.** A paper made last week shows the tags its questions have today.
   Nothing is copied into a paper when it is made.
4. **A made paper belongs to one student, and the door is public.** Its `set_id` is the only key; that is fine for a
   long random id. If you want the door closed for such papers, say so: opening it with a key is a change on the
   app's server only.
5. **Load.** The app's server asks the door once for a paper when a student opens a result of it, at most once in 5
   minutes for each paper and at most 240 times a minute for each server process. Thousands of made papers mean
   thousands of different papers asked once each: please keep the door cheap (it is the same lookup for every paper).
6. `test_kind` stays `"choice"` (`"misfire"`) on the set, the result and My Tests. The Dream College meter never
   counts them.

### 5.3 What the pipeline must not change

- **Door B (a chapter's questions for picking) never carries tags, options, answers or solutions.** The picking screen
  cannot draw a tag before July 2027, and the app's server drops every field it does not know.
- **Door C:** the split of a random mock by subject, its time by the ratio, 75 at most, +4 / −1 / 0, and the same
  `request_key` = the same paper (book Part 1.6). The app shows the split and the time to the student before the paper
  exists.
- **Inside those rules the website is free:** a random mock may be picked with the cards (a mix of levels, fewer
  repeats). The app cannot see how a question was picked. Settle the mix with the owner.
- **A whole chapter test taken from Student Choice is the same set as in Chapter-wise:** Part 4 covers it.

### 5.4 Not possible before July 2027

Filtering or sorting the picking list by topic or level; a level on the paper's page before it starts; tags in the
test player.

---

## Part 6. The AITS to Matched pipeline, and the analysis of each paper in it

### 6.1 The chain, and what leaves the website for the app

Your side: the real JEE Main paper is read (3 routes, the identity fields; with your suggestion also the 6 scores);
each question is paired with ours (the named pair, match %, the bar); the review desk passes, removes or joins by
hand. **The app sees none of that.** It sees four things:

| # | What | Where the phone shows it | Contract |
| --- | --- | --- | --- |
| 1 | **The Matched shift**: the JEE questions that matched, each with ours | the public Matched pages; Home's card | `GET /api/matched`, `GET /api/matched/<shift id>` (book Part 2.4c) |
| 2 | **The Matched paper**: one real paper of all of ours in the shift | "Attempt all matched"; the JEE question under ours in the player and in Solutions | an ordinary paper, `test_kind` `"matched"` (book Parts 2.4b and 8.8) |
| 3 | **Pointers on the question**: "this question matched JEE Main 22 Jan · Shift 1 · Q4" | the JEE Main question under ours in Solutions of **every other paper that carries it**: the All India day, a chapter-wise test, a Student Choice paper, a Misfire Mock | the tags door: `matched` (Part 7) |
| 4 | **A highlight card**: "Is paper ke 4 sawaal JEE Main 2027 mein aaye" | Analysis → Overview, under the Score; its button opens those questions | the tags door: `cards` |

### 6.2 Rules that tie the four together

- **One shift id everywhere:** `2027-01-22-s1` (the exam day in India, `-s`, the shift number 1 to 9) in Matched, in
  the 2027 Jan Attempt list (`GET /api/shift-papers`) and in a pointer's `shift`.
- **Every matched item carries `n`,** the question's number in the JEE paper. A pointer names `shift` and `n`; the
  app's server then takes the JEE question from its copy of that Matched shift. No `n`, or a shift that is not
  published: the pointer is left out, in silence. (Or send the JEE question along in the pointer as `jee`, in the shape
  of `jee` inside a Matched shift; then Matched need not have that shift.)
- **`question_id` on each of ours** = that question's id inside the Matched paper. Without it: no button, and no JEE
  question under ours in that paper.
- **Wording, the same on every shift.** `source` (where ours was asked, up to 80 characters): "AITS Day 12 · Q 7",
  "Chapter test · Kinematics · Q 14". `tag` (how close, up to 40 characters): "Same question", "Same concept". The app
  prints both as written (the tag in capitals). Your match % can be part of the tag's words if students should read
  it; the app does not use the number.
- **The Matched paper's own tags carry no pointers:** it shows the JEE questions already, so the app's server leaves
  them out of that paper's tags (that shaping was run today). Its chips, tables, notes and cards work as for any paper.
- **A question matched while its mock is not on the website** (your pocket 3) can be listed in a shift as one of ours
  (question, answer, solution, `source`, `tag`) without a `question_id`. It is then not in the Matched paper. See 6.5.
- `updated_at` moves on every edit, and the list and the shift carry the same number (book rule 12). Nothing is
  deleted; a shift is taken back by unpublishing it.

### 6.3 The analysis of each paper in the chain

| Paper | Chapter (`topic`) | Level | Tags door |
| --- | --- | --- | --- |
| **All India day** (`series`) | from the card, in the one spelling | from the card (Part 1.2); source `paper`; `unlock` null. From the first student: nothing waits for other students' attempts | **listed only after the day's result is released** (a paper's tags are open to anyone once listed) |
| **Matched paper** | as its questions have it | as its questions have it | any time; no pointers needed |
| **Shift paper**, the real JEE paper as a mock (`shift`) | the AI's primary chapter, in the one spelling | as Part 1.2 once its questions have a level; and the shift's row carries how many questions are of each level (6.6) | optional; its topics as for any paper |
| **Chapter-wise test, Student Choice paper, Misfire Mock** that carry a matched question | Parts 4 and 5 | Parts 4 and 5 | pointers and the card show here |
| **PYQ, BITSAT** | as today | your decision 1 (Part 11, F) | none: no cards |

For the All India series the earlier asks still stand (note of 28 Nov): the analysis under 1 s at the peak. While
`class.state` is `preparing` the app asks again for about 12 seconds; after that it shows the analysis without class
numbers and a Retry button, so the class numbers should be ready inside that time, also at the peak.

### 6.4 After every JEE Main shift: what is added to the super admin's runbook (book Part 2.8)

1. Publish the Matched shift, every item with `n`, every one of ours with `source`, `tag` and, in the paper, its
   `question_id`.
2. Make the Matched paper; check it as a test student; publish.
3. On the cards of the questions of ours that matched: the pointer (`shift`, `n`, `tag`). From then every paper that
   carries the question answers with it in the tags door.
4. Optional: the highlight card on the papers that carry those questions.
5. Look in the app within about 6 minutes: the shift, the paper, and the JEE question under ours in the Solutions of
   one chapter test that carries a matched question.

### 6.5 Three cautions

- **A question of an All India day that has not been held yet.** JEE Main's January shifts (20 to 24 and 28 Jan 2027)
  fall inside the series (to 27 Jan). If such a question is published as one of ours in a Matched shift, or named in a
  `source` chip or a pointer, students read it, with its answer and solution, before the ranked day. Owner: Part 11, E.
- **Pictures in a Matched shift** are plain https links that open without sign-in and never expire (book rule 13).
- **The first real shift is not the test.** One rehearsal shift with Home's card switched off comes first (book Part
  8.8).

### 6.6 The 2027 Jan Attempt card: how many questions of each level

The next store build draws a thin strip on a shift's card (memory based and NTA official alike), also before the
student starts: "20 Easy · 30 Medium · 15 Hard · 10 Ext. hard". **The website counts; the app does not.** A paper's
row in `GET /api/shift-papers` carries one more optional field:

```json
"levels": { "easy": 20, "medium": 30, "hard": 15, "extreme": 10 }
```

Whole numbers from 0, at least one above 0, together no more than the row's `count`. Left out, or anything else: no
strip on that card. `updated_at` moves when the numbers change. The full note for that door is the separate file
"JEELIVE_2027_Jan_Attempt_Note.md".

---

## Part 7. The tags door, complete (so this file stands alone)

`GET /api/question-tags/<set_id>` (another path is fine: say so). **No sign-in:** the app's server sends no cookie.
**404 = this paper has no tags to show yet.** Plain JSON or your envelope `{ "data": …, "error": null, "meta": … }`.
Never a redirect, never a web page.

```json
{ "updated_at": 1801000000,
  "questions": [
    { "question_id": "<the question's id inside this paper>",
      "tags":    { "topic": "Projectile motion", "subtopic": "Range and time of flight",
                   "concept": "Time of flight symmetry", "type": "Formula based", "skill": "Calculation",
                   "source": "AITS Day 12 · Q 7" },
      "notes":   [ { "title": "Decisive concept", "text": "Time of flight sirf $u\\sin\\theta$ par nirbhar hai." },
                   { "title": "Trap", "text": "Angle vertical se diya hai, horizontal se nahi." },
                   { "title": "Shortcut", "text": "$R = u^2 \\sin 2\\theta / g$ seedha lagao." } ],
      "matched": [ { "shift": "2027-01-25-s1", "n": 12, "tag": "Same concept" } ] } ],
  "cards": [ { "title": "JEE Main 2027 mein aaya", "text": "Is test ka 1 sawaal 25 Jan · Shift 1 mein aaya",
               "question_ids": ["<question id>"] } ] }
```

| Field | Rule |
| --- | --- |
| `question_id` | the id the paper's result and analysis give the question; letters, digits, `-`, `_`; 6 to 80. Up to 300 questions a paper |
| `tags` | any names, now or later. A name: lower-case letters, digits, `_`, up to 30 ("NCERT line" is read as `ncert_line`). A value: a text of up to 40 characters, or a list of up to 4. Numbers, true / false and nested data are ignored. `subject`, `chapter`, `difficulty`, `level` are never drawn from this door: a question's level reaches the phone through the analysis only (Part 1.2) |
| `notes` | optional, up to 3. `title` up to 40, `text` up to 600, maths in `$…$` |
| `matched` | optional, up to 2. `shift`, `n`, optional `tag` (up to 40); or `jee` sent along. At most 60 JEE questions are carried for one paper, from at most 12 shifts |
| `cards` | optional, up to 2. `title` up to 40, `text` up to 120, `question_ids` |
| `updated_at` | unix seconds, moved on every edit of any card in the paper |

**Rules**

1. One question, one set of tags: kept on the question, given by every paper that carries it.
2. Add, never change: a door or a field keeps its name and shape. New information is a new field, a new tag or a new
   door.
3. Words students read come ready from the website. The phone invents none.
4. A missing value is left out or null, never another type. A list stays a list.
5. Nothing is deleted. Taking back means no longer listing.
6. A question's id inside a paper never changes after the paper is published.
7. Once listed, a paper's tags are open to anyone who knows its `set_id`. For a paper that still gives a rank, list
   them only after its result is released.
8. First on a TEST paper, tell the app side, then students (Part 10).
9. A name the app's server has no words for is shown under its own name (`ncert_line` → "Ncert line", table "Ncert
   line-wise") until the app side words it.
10. Anything that does not fit is left out. It cannot break a screen, and nobody is told: check with Part 10.

---

## Part 8. One example, run through the app server's own code today

A chapter-wise test of five questions. `q-kin-0003` is the question of Part 7's box (six tags, three notes, one
pointer to the Matched example of the book, shift `2027-01-25-s1`, question 12). The other four:

| `question_id` | `topic` | `subtopic` | `type` | `skill` |
| --- | --- | --- | --- | --- |
| `q-kin-0004` | Projectile motion | Maximum height | Direct | Recall |
| `q-kin-0005` | Relative motion | River and boat | Formula based | Calculation |
| `q-kin-0006` | Relative motion | Rain and man | Graph based | Interpretation |
| `q-kin-0007` | Motion in a straight line | Graphs | Graph based | Interpretation |

**What the phone receives** (`backend/question_tags.py`, run again on 29 Nov 2026 without a `band` tag):

- **Tables, in this order:** "Topic-wise" (Projectile motion 2, Relative motion 2, Motion in a straight line 1);
  "Sawaal ka type" (Formula based 2, Graph based 2, Direct 1); "Skill-wise" (Calculation 2, Interpretation 2, Recall
  1). No table for `subtopic`, `concept` or `source`: every value sits on one question.
- **Chips of `q-kin-0003`:** Projectile motion, Range and time of flight, Time of flight symmetry, Formula based,
  Calculation, AITS Day 12 · Q 7 (six, the most a question shows).
- **Chips of the others:** topic, sub-topic, type, skill (four each).
- **Notes of `q-kin-0003`:** three. **Its JEE question** (when the Matched shift of the pointer is published): "JEE
  MAIN 2027 MEIN AAYA · 25 Jan · Shift 1 · Q12 · Same concept", with the question, its answer and its solution from
  the Matched shift.
- **Card:** "JEE Main 2027 mein aaya", one question.
- **The level is not in this answer.** It is in the analysis (Part 1.2).

---

## Part 9. What the app's server does, and what can still change without an app update

**What it does today**

- Reads the door for a paper when a student opens a result of it: at most once in 5 minutes for each paper, at most
  240 reads a minute for each server process, the answers of up to 400 papers kept in memory only. A 404 is kept the
  same way. No answer, an error or a web page: the last copy, else nothing, and the door is asked again after 30
  seconds. A student never sees an error for tags.
- A change on the website reaches students within about 6 minutes.
- **The switch is off for students.** Off: no phone asks for tags. On the app's preview it is always on, and it reads
  your live door: that is how a TEST paper is checked before students.
- Nothing is shown while a paper is being solved. A result read without a line shows no tags.

**What the app side can change on its server, with the owner's Publish and no app update**

- the words, colour, place and table heading of any tag name; hiding a name; a name without a table;
- the limits of Part 3, the words over a JEE question, the switch;
- taking up a difference in the names or shapes of what you send.

**What cannot change before July 2027**

- a sixth shape: a score as a bar or a dial, a chart of the 6 scores, a video;
- a fifth level, or a level drawn in another place than those of Part 1.3 (the limits themselves are the website's
  and can change any day: the phone only writes the level it is sent);
- the fixed words of Part 1.2; anything in the test player; tags in Student Choice's picking list; tags in a result
  kept on the phone.

---

## Part 10. The first live run, and checks for the website agent

**Order** (TEST papers and TEST accounts only; tell the app side at each step; students see nothing):

1. **Analysis, one TEST chapter-wise test:** chapter and level as Parts 1.2 and 4.2. The app side opens that result on
   the app's preview (four levels) and on the build students hold today (three): Difficulty rows, the chapter row,
   Qs by Qs.
2. **The door, for the same paper:** the app side checks the five shapes.
3. **One Student Choice paper** made by a TEST account from tagged chapters: its analysis and its tags.
4. **One rehearsal Matched shift** with the card switched off, its paper, and one pointer on a question that is also
   in the TEST chapter test.
5. The owner turns the tags switch on (the app's server, one Publish).

**Checks**

- `curl -s https://<website>/api/question-tags/<set_id>` with no cookies → 200 and JSON; every `question_id` is a
  question of that paper; a paper without tags → 404.
- As a signed-in test student, `GET /api/attempts/<id>/analysis?mode=personal&compare=topper&score_version=original`:
  the keys of `difficulty.all` are exactly `easy`, `moderate`, `tough`, `unrated`, and their counts add up to the
  number of questions; every `questions[].difficulty` is one of the four; **every `questions[].level` is `easy`,
  `medium`, `hard` or `extreme`, and it agrees with the old key beside it** (`easy` with `easy`, `medium` with
  `moderate`, `hard` and `extreme` with `tough`); `copy.levels` names the old keys "Easy", "Medium", "Hard"; every
  chapter row's `name` is the `topic` of `count` questions; `unlock` is null for a paper rated from cards.
- The same call with `mode=comparative`: `compare.by_difficulty[].level` is one of the four old keys, and
  `compare.by_level[].level` one of the four levels.
- `GET /api/attempts/<id>/results`: `questions[].topic` is the same chapter name as in the analysis; `test_kind` is
  unchanged.
- Through the app's preview server, 6 minutes later: `curl -s https://<app preview>/api/tags/paper/<set_id>` →
  `"on": true`, with `questions`, `tables`, `cards`. Fewer chips or rows than you sent: something did not fit (Part 7,
  rule 10).

---

## Part 11. For the owner: decisions, each with the default that applies if nothing is said

**A is decided (29 Nov). B to E have not been answered by the owner yet:** their defaults are the app side's
proposals, not the owner's word. F and G are the website's own two questions (they hold only its pocket 6): the owner answers them to the
website; the app side has not answered for him.

| | Decision | Default |
| --- | --- | --- |
| **A** | The levels a student reads | **Decided by the owner, 29 Nov:** four levels, Easy, Medium, Hard, Extremely hard; the website sets their limits; a question without a card is Medium. Phones students hold today show three (Part 1.2) |
| **B** | One spelling for a chapter: "Redox Reactions" or "08 Redox Reactions" | without the number |
| **C** | Whether the solved hard questions are still sent when the level comes from the card (`tough_solved`; an empty list hides the block). On the phone students hold today its sentence speaks of students' results | the block stays |
| **D** | Which tags students may read, and which chips come first (6 on a question, 3 in Qs by Qs) | topic, sub-topic, concept, type, skill, source; notes: trap, shortcut, decisive step |
| **E** | May a question of an All India day that is not held yet appear in Matched, in a `source` chip or in a pointer? | **No**: only after that day's result is released |
| **F** | The website's decision 1, PYQ and BITSAT: (a) as today, or (b) "Not rated" until the AI reads them | **not answered yet.** The website suggests (a). For the app nothing changes either way |
| **G** | The website's decision 2, the tag list as final | **not answered yet.** Nothing in the app depends on the list; the app shows only what the door sends (Part 3) |

---

## Part 12. What was checked today, and what was not

**Checked on 29 Nov 2026** (reads only; TEST accounts A and B; nothing written to the website)

- The four answers of Part 1.4 in the app's preview at 390 and 320 wide (`tests/four_levels_check.py`, 54 of 54 at
  each), with the website's real analysis answer changed in the browser.
- The live answers of Parts 0, 1.2 (point 7), 4.1 and 5.1: the analysis and the result of four chapter tests, one
  Student Choice paper and eight Misfire Mocks; door A; the series' dates; the chapter-wise catalogue's minutes; the
  three doors that answer 404.
- The example of Part 8 through the app server's own code.

**Not checked**

- The website's tags door, the Matched doors and the shift-papers door: they do not exist yet. The first TEST paper is
  the first true end-to-end run.
- A chapter-wise test whose analysis carries a chapter and a level: none exists yet. The app draws both today for
  papers that carry them (checked on 28 Nov with built answers of 75 questions).
- The Comparative table with new level names: read from the code, not run.
- An All India day: the series begins on 9 Dec 2026.
- A real phone.
- The owner's Excel (Source A), the cards and the super admin page: the app side cannot see them.
