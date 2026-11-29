# Part 9 — Question tags: tag a question once, every paper shows it (new in version 7)

## 9.1 The idea

- The super admin's AI tags a question **once**. The tags are kept **on the question**. Every paper that carries that question (an All India day, a chapter-wise test, a Student Choice paper, a Misfire Mock, a PYQ paper, a shift paper) then gives the same tags.
- **All reading, matching and tagging is the website's.** The app and its server read nothing and match nothing: they carry and draw.
- **Not all tags need to be decided now.** The phone knows **five shapes** (9.2) and nothing else. Which tags exist, their names, words, colours and order live on the website and on the app's server, and can change at any time. A tag the website starts sending in March shows by itself, with no app update (phones get none before July 2027).
- **Built in the app and on the app's server, and switched off for students** (9.8). Until the website's door answers and the switch is on, every screen looks exactly as it does today.

## 9.2 What a student sees: the five shapes

| Shape | Where it shows | Limit |
| --- | --- | --- |
| **Tag chip** | on a question: in Solutions, and in Analysis → Qs by Qs | 6 a question (3 in Qs by Qs) |
| **Tag table** | Analysis → Performance, after the chapters: one table per tag. Each row: questions, sahi / galat / chhode, accuracy, marks lost; a tap opens those questions | 6 tables, 40 rows each |
| **Highlight card** | Analysis → Overview, under the Score: a heading, one line, a button that opens its questions | 2 a paper |
| **Note** | Solutions, under the solution: a short heading and a few lines (maths in `$…$`) | 3 a question |
| **JEE Main question** | Solutions, under our question: where it was asked, how close, the JEE question with its answer and solution | 2 a question |

- **A tag table is counted on the phone from the student's own right and wrong answers**, so it can never disagree with the result. "Marks lost" is counted as the chapter table counts it: a wrong answer loses its marks and its negative, a left one its marks.
- A tag that is the same on every question of the paper, that has more than 40 different values, or whose every value sits on one question only, gives **chips only** (no table).
- With a subject open in Performance, the tables count that subject's questions.
- Nothing new is shown while a paper is being solved. The test player is not touched.

[[shots: z01_tag_cards | Analysis → Overview: two highlight cards under the Score (made-up preview sample) ; z02_tag_table | Analysis → Performance: the table of one tag, counted from this student's answers ; z03_tag_chips | Analysis → Qs by Qs: chips on every question ; z04_tag_jee | Solutions: the JEE Main question our question matched, with its answer and solution]]

The pictures show **made-up sample tags that exist on the app's preview only**, on a real chapter test ("08 Redox Reactions") finished by a TEST account. They are never shown outside the app's own workspace (Part 2.12 says how).

## 9.3 Level and chapter, for every paper (no new door, no app change)

Today the Analysis of a chapter-wise test says "Not rated" and "Is paper ke sawaalon par chapter ka tag nahi hai": the analysis the website builds for that paper (`GET /attempts/<id>/analysis`) does not carry them. **The app already draws them whenever they are there**, as it does for an All India paper. Please send, for chapter-wise tests, Student Choice papers, Misfire Mocks, PYQ and shift papers exactly as for All India:

| Field of the analysis | What it must carry |
| --- | --- |
| `questions[].topic` | the **chapter's** name. Never a sub-topic: sub-topics go in the tags of 9.4 |
| `questions[].difficulty`, `difficulty_source` | `"easy"`, `"moderate"` or `"tough"`, with `"paper"` as the source; `"unrated"` only when truly unknown |
| `performance.has_chapters` | `true` |
| `performance.subjects[].chapters[]` | `name`, `count`, `correct`, `incorrect`, `skipped`, `accuracy`, `lost`, `label` |
| `performance.weak[]` | `subject`, `name`, `wrong`, `skipped`, `lost`, `questions` |
| `difficulty` | `all`, `by_subject`, `sources`, `leak`, `tough_solved`: as for an All India paper |

When tags are added after students have finished a paper, their saved analyses are built again.

## 9.4 What the website builds: one new door

Suggested `GET /api/question-tags/<set_id>` (another path is fine: tell the app side). It answers **without sign-in**. **404 = this paper has no tags to show yet**; the app then shows nothing new.

{{file:examples/question_tags.json}}

| Field | Meaning |
| --- | --- |
| `question_id` | the id the paper's result gives the question (letters, digits, `-`, `_`; 6 to 80 of them) |
| `tags` | **any names, now or later.** A name is lower-case letters, digits and `_` (up to 30), like `ncert_line`. A value is a short text (up to 40 characters) or a list of up to 4 such texts. Numbers, true / false and nested data are ignored. **Send only what students may read** |
| `notes` | optional, up to 3. `title` up to 40 characters, `text` up to 600, maths in `$…$` |
| `matched` | optional, up to 2. The JEE Main question this one matched: the Matched shift's id (`shift`) and the question's number in that shift (`n`). The app's server takes the JEE question from Matched itself. **Or** send the JEE question along as `jee` (the shape of `jee` inside a Matched shift, Part 2.4c); then Matched need not have that shift. `tag` (optional, up to 40) says how close: "Same concept" |
| `cards` | optional, up to 2. `title` (up to 40), `text` (up to 120), `question_ids` (the questions it is about) |
| `updated_at` | unix seconds, moved on every edit |

The example was run through the app server's own code when this book was built (`backend/question_tags.py`), with the Matched example of Part 2.4c as the shift it points to. The phone receives: on the first question the chips "Projectile motion", "Formula based", "Calculation", "Graph", the note "Common mistake" and the JEE question under "JEE MAIN 2027 MEIN AAYA · 25 Jan · Shift 1 · Q12 · SAME CONCEPT"; the tables "Topic-wise" (2 rows), "Sawaal ka type" (2 rows) and "Ncert line-wise" (1 row; "skill" gives chips only, each value sits on one question); and the card "NCERT se seedhe" with its 2 questions.

- The names `subject`, `chapter`, `difficulty` and `level` are **not** drawn from this door: the Analysis shows them from 9.3.
- Up to 300 questions a paper. Plain JSON or the website's envelope `{ "data": …, "error": null, "meta": … }` are both fine.
- **A paper's tags are readable by anyone once listed**, also by a student who has not taken that paper. For a paper that still gives a rank (an All India day), list them only after its result is released.
- A paper made of questions that carry tags (a Student Choice paper, a Misfire Mock) answers under its own `set_id`, with its own `question_id`s.

## 9.5 What the app's server decides (nothing for the website)

- **The words and the order.** These names have ready words on the app's server, in this order: `topic` (table "Topic-wise"), `subtopic`, `concept`, `type` ("Sawaal ka type"), `skill`, `source`. **Any other name is shown under its own name** (`ncert_line` → chip and table "Ncert line") after these, until the app side gives it words. The app's server can also hide a name, give it a colour, or give it no table.
- **The limits** of 9.2, the small heading and line of every table, the words over a JEE question, and **the switch** (9.8).
- **Adapting.** A difference in the names or shapes of what the website sends is taken up on the app's server. Bad or unknown data is left out; it cannot break a screen, and a fault in the new part hides only the new part.
- **How often.** The app's server reads the door for a paper when a student opens a result of it, **at most once in 5 minutes for each paper**, and keeps the answer in its memory only. A 404 is kept the same way. While the door is busy or down, students see what the server last had, or nothing; never an error.

## 9.6 Rules that keep every later change easy

1. **Add, never change.** An existing door or field keeps its name and shape. New information is a new field or a new door.
2. **One question, one set of tags**: kept on the question, given by every paper that carries it.
3. **Words students read come ready from the website.** The phone invents none.
4. `updated_at` moves on every edit.
5. A value that is missing is left out or `null`, never another type. A list stays a list.
6. Nothing is deleted. Taking back means no longer listing.
7. A question's id inside a paper never changes after the paper is published.
8. Read doors never redirect and never answer with a web page (Part 0.4, rule 25).
9. First on a TEST paper, tell the app side, then students.

## 9.7 Two small things in other doors

- **Matched** (Part 2.4c): its two doors stay as written. New: every matched item carries `n`, the question's number in the JEE paper; 9.4's `matched` points to it.
- **2027 Jan Attempt** (Part 8.3): two optional lines. `note` on a paper's row is one short line under that shift's card (up to 80 characters); `notice` at the top level is one notice on top of the screen (up to 300; leave it out to take it back). A line written on the app's server wins over the website's.

## 9.8 The switch, the first run, and how fast a change arrives

- **The switch is on the app's server and is off for students.** Off: no phone asks for tags. On the app's preview it is on, with made-up samples that never leave the preview.
- **First run:** tags on **one TEST paper on live**, checked with TEST accounts; tell the app side when it is listed. Then the switch is turned on: a change on the app's server only, no app update.
- **A change on the website reaches students within about 6 minutes** (5 on the app's server, 1 on the way).
- **Without tags nothing is wrong, only missing:** the Analysis says "Not rated" and "chapter ka tag nahi hai" as today. What a tag says (a wrong topic, for example) is the website's content: corrected there, it reaches phones by itself.

## 9.9 What was checked, and what was not

**Checked on {{TODAY}}**, on the app's preview, TEST account only, nothing written to the website: the server's shaping (`backend/tests/test_question_tags.py`: {{TAGS_TESTS_LINE}}), the example of 9.4 through the same code, and the five shapes in a finished chapter test at 390 and 340 px (`tests/tags_check.py`, 28 checks each): cards under the Score and the questions they open; four tables in the server's order with numbers equal to the student's own answers; chips in Qs by Qs and Solutions; a note; the JEE question with its answer and solution. And that **nothing shows and nothing breaks** with the switch off (the door is then never asked), with a paper without tags, when the door fails, answers a web page, or answers with fields of the wrong kind.

**Not checked**

- The website's door: it does not exist yet (today it answers 404 for every paper). The first tagged TEST paper on live is the first true end-to-end run.
- 9.3 (level and chapter in a chapter-wise test's analysis): the app's Analysis draws them today for papers that carry them; a chapter-wise test that carries them has not been seen yet.
- That "marks lost" in a tag table equals the website's own `lost` of a chapter row: the rule is the one the app's words already describe (a wrong answer's marks and negative, a left one's marks); no finished paper with chapter rows was at hand to compare the two numbers.
- A real phone. On a phone the maths in a note and in a JEE question is typeset; the web preview shows it in plain signs.
