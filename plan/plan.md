# Tags and cards that grow without an app update · Ruby-gold Report card · Light-and-fast pass

The super admin's AI tags a question once; every test that carries that question (All India, chapter-wise, Student Choice, Misfire Mock, shift paper) then shows those tags in its Analysis and Solutions, and new kinds of tags appear later with no app update.
Before the store build the Analysis Report card turns ruby and gold (the Rank Cards stay as they are) and Misfire's "Naya mock banao" grows twice as deep in blood red; the next phase is a no-risk pass that keeps the app light and fast. No app update is sent before July 2027.

## Who it's for
- **Students:** see level, chapter, topic and other tags, and the JEE Main question that matched, in the Analysis and Solutions of every test.
- **Owner:** hands the note in this plan to the website agent; decides the switch, Publish and the store build.
- **Website agent / super admin:** tags the questions and builds one small door to the note in this plan.

## Core features and experience

**1. The idea: one question, one set of tags, in every paper**
- All India papers and chapter-wise tests are made of the same questions. The website keeps the tags on the question itself, so every paper that carries the question gets the same tags.
- All reading, matching and tagging is done by the website's super admin. The app and its server read nothing and match nothing: they carry and draw.
- **Not all tags need to be known now.** The phone learns five shapes. Which tags exist, their names, words, colours and order come from the server and can change at any time.

**2. Level and chapter in the Analysis of a chapter-wise test**
- **Needs no app change and no store build.** The Analysis already draws Easy / Moderate / Tough and the chapter for any paper whose answer carries them. A chapter-wise test says "Not rated" and "chapter ka tag nahi hai" today because the website does not send them for that paper.
- The website's part is point B of the note below. The day it sends them, they show.

**3. The small phone pocket: five shapes for any tag**

| Shape | Where it shows | Limit |
| --- | --- | --- |
| Tag chip | on a question: Solutions, and Analysis → Qs by Qs | 6 a question (3 in Qs by Qs) |
| Tag table | Analysis → Performance, after the chapters: each row has questions, sahi / galat / chhode, accuracy, marks lost; a tap opens those questions | 6 tables, 40 rows each |
| Highlight card | Analysis → Overview, under the Score: a heading, one line, a button that opens its questions | 2 a paper |
| Note | Solutions, under the solution: a short heading and a few lines (maths allowed) | 3 a question |
| JEE Main question | Solutions, under our question: where it was asked, how close, the JEE question with its answer and solution | 2 a question |

- A tag table is counted on the phone from the student's own right and wrong answers.
- A tag that is the same on every question of the paper, or has more than 40 values, gives chips only.
- Applies to every paper: All India, chapter-wise, Student Choice, Misfire Mock, PYQ, shift papers.

**4. Example**
All India Day 12, Q7 (Physics). The AI tags it: chapter Kinematics, level Tough, topic "Projectile motion", type "Formula based", matched "JEE Main 22 Jan 2027 · Shift 1 · Q4 · Same concept". The same question is Q3 of the chapter-wise test "02 Kinematics". A student finishes that chapter test:
- **Analysis → Difficulty:** Easy / Moderate / Tough (today "Not rated").
- **Analysis → Performance:** a table "Topic-wise": "Projectile motion · 5 sawaal · 3 sahi · 2 galat · Accuracy 60%". A tap opens those five questions.
- **Solutions → Q3:** chips "Projectile motion" and "Formula based"; under the question "JEE MAIN 2027 MEIN AAYA · 22 Jan · Shift 1 · Q4 · Same concept" with the JEE question.
- **In March the AI starts a new tag** `ncert_line`: its chip and its table appear by themselves. The title can be reworded on the server.

**5. The owner's three questions**
- **Does the store build make the app bigger?** The build itself adds nothing. Weighed after building (29 Nov): the tags pocket is **8.3 KB of code on 5,370 KB (0.15%)**; pictures, fonts and sounds +0. No new package, picture, font or sound.
- **Does it show in the app?** Only for a paper whose tags the website has sent, and only after the switch is on. Until then every screen looks as it does today.
- **Can live students see a wrong analysis until then?** No. Without tags the Analysis says "Not rated" and "chapter ka tag nahi hai", as today: missing, not wrong. Tag tables come from the student's own result, so they cannot disagree with it. A badly formed tag is left out. What a tag says (a wrong topic, for example) is the website's content: corrected there, it reaches phones in about 5 minutes.

**6. Safety**
- **Switch on the app's server.** Off for students now. On in the preview with made-up samples, which never leave the preview. Turned on for students after one test paper has been checked on live with TEST accounts. That is a server change only.
- **A fault in the new part hides only the new part.** The Analysis section and the solution around it keep working.
- **Nothing new while a paper is being solved.** The test player, timing and scoring are not touched.

**7. Two optional lines from the website on the 2027 Jan Attempt screen**
- The website's super admin may send one short line per shift card and one notice for the top of the screen. They show in the places the screen already has. A line set on the app's server wins over the website's.

**8. After the store build**
- **Can change on the server, no app update:** which tags show, their names, colours, order and table titles, the limits, the switch, and any difference in the names or shapes of what the website sends.
- **Cannot change until July:** a sixth shape (a new chart, a video, a new screen), the fixed words of the five shapes, anything inside the test player.

**9. Ruby and gold card (owner, 29 Nov: Report card only)**
- **Which card:** the Analysis "Report download" card, with a faint India Gate line drawing.
- **The Rank Cards stay exactly as they are** (JEE Main, BITSAT, COMEDK, the shift mock's Rank Card and their WhatsApp photos). The owner took back that step.
- **Look:** folder shape, deep ruby, thin gold lines, drawn in code, no picture files.
- **Unchanged:** every word, number and button on the card, and what it does.
- **Shown in the preview first.** If the owner does not want the look, that step alone is undone and today's card returns.

**10. Misfire's "Naya mock banao" button (owner, 29 Nov)**
- On the Misfire "Mock" and "Offline Misfire" tabs: twice as deep (106 points, was 50), blood red, glossy, with ruby, gold, white, rose and flame running round its edge, so it invites a tap. Same words and the same screen it opens; one short line under it: "Subject, chapter aur ginti chuno".

## What the website must do
This becomes a copy-and-paste note, and a new part of the hand-off book (version 7).

**A. Rules that keep every later change easy**
1. Add, never change: an existing door or field keeps its name and shape. New information is a new field or a new door.
2. One question, one set of tags: kept on the question, given by every paper that carries it.
3. Words students read come ready from the website. The phone invents none.
4. `updated_at` moves on every edit.
5. A value that is missing is left out or null, never another type. A list stays a list.
6. Nothing is deleted. Taking back means no longer listing.
7. A question's id inside a paper never changes after the paper is published.
8. Read doors never redirect and never answer with a web page.
9. First on a TEST paper, tell the app side, then students.

**B. Level and chapter, for every paper (existing Analysis fields; no app change)**
- For chapter-wise tests, Student Choice papers, Misfire Mocks, PYQ and shift papers as for All India: `question.topic`, `question.difficulty` with `difficulty_source: "paper"`, `performance.has_chapters`, the chapter lists and `weak`.
- `topic` is always the chapter's name, never a sub-topic. Sub-topics go in the tags of C.
- When tags are added after students have finished a paper, their saved analyses are built again.

**C. One new door: a paper's question tags.** Suggested `GET /api/question-tags/<set_id>` (another path is fine). It answers without sign-in. 404 means the paper has no tags to show yet.

```
{ "updated_at": 1800000000,
  "questions": [
    { "question_id": "<the question's id inside this paper>",
      "tags":    { "topic": "Projectile motion", "type": "Formula based", "skill": ["Calculation", "Graph"] },
      "notes":   [ { "title": "Common mistake", "text": "…" } ],
      "matched": [ { "shift": "2027-01-22-s1", "n": 4, "tag": "Same concept" } ] } ],
  "cards": [ { "title": "NCERT se seedhe", "text": "8 sawaal NCERT ki line se", "question_ids": ["…"] } ] }
```

| Field | Meaning |
| --- | --- |
| `tags` | any names, now or later. A value is a short text (up to 40 characters) or a list of up to 4. Numbers, true / false and nested data are ignored. Send only what students may read |
| `notes` | optional. `title` up to 40 characters, `text` up to 600, maths in `$…$` |
| `matched` | optional. The JEE Main question this one matched: the Matched shift's id and the question's number in that shift. The app's server takes the JEE question from Matched itself |
| `cards` | optional. A heading, one line, and the questions it is about |

- The names `subject`, `chapter`, `difficulty` and `level` are not drawn from this door: the Analysis shows them from B.
- A paper's tags are readable by anyone once listed, also by a student who has not taken that paper. For a paper that still gives a rank (an All India day), list them only after its result is released.
- The app's server reads this door for a paper when a student opens its result, at most once in 5 minutes for each paper.

**D. Matched:** its two doors stay as written. New: every matched item carries `n`, the question's number in the JEE paper (C's `matched` points to it).

**E. First run:** tags on one TEST paper on live, checked with TEST accounts, before the switch is turned on.

## User flow
1. The owner gives the note to the website agent.
2. The super admin uploads an All India paper. The AI tags each question once.
3. The website sends level and chapter in the Analysis of every paper that carries those questions, and the other tags through the new door.
4. One TEST paper is checked on live. The switch on the app's server is turned on.
5. A student finishes a chapter-wise test: the Analysis shows levels, the chapter and tag tables; the Solutions show chips, notes and the JEE Main question.
6. Later the AI adds a new tag. It appears by itself.

## UI/UX feel
- **Tags:** the app's existing chips, rows and cards, in its eight existing colours. A paper without tags looks exactly as today; nothing moves.
- **JEE Main question:** the flame-coloured block the Matched paper already uses.
- **Ruby and gold Report card:** a folder with a tab, deep ruby face, hairline gold border and rules. The India Gate drawing is a faint gold outline behind the card's words.
- **Everything else stays where it is.** The entry screen is not touched.

## Implementation phases
**Phase 1 (now).** Small pockets, each finished and checked alone before the next. Owner's order (29 Nov): first the Report card (7) and the Misfire button (10), then the tags pipeline (1 to 6). Pocket 8 (Rank Cards) is dropped.
1. The app is weighed as it is today (the new baseline).
2. The website note (A to E), also in the hand-off book.
3. The app's server: the tags door, its switch, preview samples. Students see nothing.
4. Phone: chips, notes and the JEE Main question in Solutions.
5. Phone: tag tables and highlight cards in Analysis, chips in Qs by Qs.
6. The app's server: the website's two optional lines for the 2027 Jan Attempt screen.
7. Ruby and gold: the Report download card.
8. ~~Ruby and gold: the Rank Cards~~ (dropped by the owner: the Rank Cards stay as they are).
9. Misfire's "Naya mock banao" button: twice as deep, blood red.

**Phase 2 (next, before the store build): light and fast, no-risk.**
- **Rule of the pass:** a step is done only if it cannot change what any screen shows or does, can be fully checked in the preview, and can be undone alone. Anything else goes to the July list.
- **Steps:** weigh again by feature and by library; count requests and time on every screen; remove code, pictures and sounds no screen uses any more; a request made twice at the same moment on one screen is made once; the new doors answer from the server's memory; a weight report.
- **Plain expectation:** the large savings (icon font about 1.2 MB, Android code shrinking) need a test build on a real phone, so by the owner's choice they wait for July. This pass is expected to save little size. Its worth is proof that nothing became heavy or slow, and the exact list for July.
- **Then, before the build:** the Student Choice live test on TEST accounts (**done 29 Nov: random mock 16/16, picked paper 8/8 on live**); the JLive Command check (**the app's own checks pass: tracker 39/39, server 12/12, CEO API 21/21; whether the dashboard itself now accepts the two Mission event names was not checked**); the January and April pills check of the 2027 Jan Attempt screen; health check, Play Store readiness report, Publish, one store build, a short check on a real Android phone.

**Phase 3 (after the store build; no app update until July 2027).**
- The website builds its sides. One test each on live with TEST accounts: a shift paper, a Matched shift, a tagged paper. Any mismatch is fixed on the app's server. The tags switch is turned on.
- July update: the large size savings with a test build; new shapes if the tags need them; tags in results kept on the phone.

## Assumptions
- **The phone pocket goes in before the store build:** the owner left this choice open; it is taken as yes.
- **The store build has not been made yet.** If one is already with the stores, pockets 4, 5, 7 and 9 reach students only with a new build.
- **Switch off for students until the first test passes.** The other way (on from day one, filling by itself) was not chosen.
- **Tags are not secret** once the website lists them.
- **An unknown tag name is shown** under its own name (underscores become spaces). The server can hide or rename it.
- **Tags need a line.** A result kept on the phone shows no tags without one.
- **The report PDF and the scorecard photo** are drawn by the website; tags inside them are its work.
- **No AI reading, matching or tagging on the app side.**
- **Size:** Phase 1 adds at most about 1% to the app's code. No new package, picture, sound or font.
- **Left as they are:** build settings, the second lock file (a warning only), packages, pictures, maths fonts, the icon font.
- **No new analytics event names.**
- **Tests:** TEST accounts only. The owner's account stays read-only. Nothing is deleted from any database.
- **"July 2027"** replaces "June 2027" in the notes to the website.
- **Untouched:** exam timing and scoring, the test player, normal attempts, Student Choice, Misfire, Rapid Fire, wallet, AITS, the Rank tab's tools, Dream College meter rules, the 2027 Jan Attempt and Matched screens, the entry screen.
