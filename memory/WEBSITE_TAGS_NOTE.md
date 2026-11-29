JEELIVE.AI — note for the website project: QUESTION TAGS (tag a question once, every paper shows it)
(copy and paste this into the website project's chat; the same text, with pictures, is Part 9 of the hand-off book v7)
=====================================================================================================
Written 29 Nov 2026 by the app side.
STATUS, PLAINLY: the app side and the app's own server are built (on the app's preview), and SWITCHED OFF for students.
Phones get no app update until July 2027. The phone knows FIVE SHAPES and nothing else; which tags exist, their names,
words, colours and order can change at any time without an app update. So: build the door below in this shape, and
tell the app side of any difference now. The app's server can adapt names and shapes; no screen can change.

THE IDEA
- The super admin's AI tags a question ONCE. The tags are kept ON THE QUESTION. Every paper that carries that question
  (All India day, chapter-wise test, Student Choice paper, Misfire Mock, PYQ, shift paper) gives the same tags.
- All reading, matching and tagging is the website's (the super admin's). The app reads nothing and matches nothing.
- Not all tags need to be decided now. A tag you start sending in March shows by itself.

WHAT A STUDENT SEES (the five shapes; all drawn by the app)
1. Tag chip      on a question: in Solutions, and in Analysis > Qs by Qs.        6 a question (3 in Qs by Qs)
2. Tag table     Analysis > Performance, after the chapters: one table per tag; each row = questions, sahi / galat /
                 chhode, accuracy, marks lost; a tap opens those questions.      6 tables, 40 rows each
                 (counted on the phone from the student's own answers)
3. Highlight card  Analysis > Overview, under the Score: a heading, one line, a button that opens its questions. 2 a paper
4. Note          Solutions, under the solution: a short heading and a few lines (maths in $…$).   3 a question
5. JEE Main question  Solutions, under our question: where it was asked, how close, the JEE question with its answer
                 and solution.                                                   2 a question

A. RULES THAT KEEP EVERY LATER CHANGE EASY
 1. Add, never change: an existing door or field keeps its name and shape. New information = a new field or a new door.
 2. One question, one set of tags: kept on the question, given by every paper that carries it.
 3. Words students read come ready from the website. The phone invents none.
 4. updated_at moves on every edit.
 5. A value that is missing is left out or null, never another type. A list stays a list.
 6. Nothing is deleted. Taking back = no longer listing.
 7. A question's id inside a paper never changes after the paper is published.
 8. Read doors never redirect and never answer with a web page.
 9. First on a TEST paper, tell the app side, then students.

B. LEVEL AND CHAPTER, FOR EVERY PAPER (existing Analysis fields; NO app change, NO new door)
   Today the Analysis (GET /api/attempts/<id>/analysis) of a chapter-wise test says "Not rated" and "chapter ka tag nahi
   hai", because that paper's analysis does not carry them. The app already draws them whenever they are there. Please
   send, for chapter-wise tests, Student Choice papers, Misfire Mocks, PYQ and shift papers exactly as for All India:
   - questions[].topic                the CHAPTER's name (never a sub-topic; sub-topics go in the tags of C)
   - questions[].difficulty           "easy" | "moderate" | "tough"  (with difficulty_source "paper"; "unrated" only
                                      when truly unknown)
   - performance.has_chapters         true
   - performance.subjects[].chapters[]  name, count, correct, incorrect, skipped, accuracy, lost, label
   - performance.weak[]               subject, name, wrong, skipped, lost, questions
   - difficulty                       all, by_subject, sources, leak, tough_solved: as for an All India paper
   When tags are added after students have finished a paper, their saved analyses are built again.

C. ONE NEW DOOR: A PAPER'S QUESTION TAGS
   Suggested GET /api/question-tags/<set_id> (another path is fine: tell us). It answers WITHOUT sign-in.
   404 = this paper has no tags to show yet (the app then shows nothing new).

   { "updated_at": 1800000000,
     "questions": [
       { "question_id": "<the question's id inside this paper>",
         "tags":    { "topic": "Projectile motion", "type": "Formula based", "skill": ["Calculation", "Graph"] },
         "notes":   [ { "title": "Common mistake", "text": "…" } ],
         "matched": [ { "shift": "2027-01-22-s1", "n": 4, "tag": "Same concept" } ] } ],
     "cards": [ { "title": "NCERT se seedhe", "text": "8 sawaal NCERT ki line se", "question_ids": ["…"] } ] }

   question_id   the id the paper's result gives the question (6 to 80 letters, digits, - or _)
   tags          ANY names, now or later. A name is lower-case letters, digits and _ (up to 30), e.g. ncert_line.
                 A value is a short text (up to 40 characters) or a list of up to 4 such texts.
                 Numbers, true / false and nested data are ignored. Send only what students may read.
                 Known names get ready words on the app's server: topic, subtopic, concept, type, skill, source.
                 Any other name is shown under its own name ("ncert_line" -> "Ncert line") until the app side words it.
   notes         optional, up to 3. title up to 40 characters, text up to 600, maths in $…$
   matched       optional, up to 2. The JEE Main question this one matched: the Matched shift's id and the question's
                 number in that shift (n). The app's server takes the JEE question from Matched itself.
                 OR send the JEE question along as "jee" (the same shape as "jee" inside a Matched shift: text, options,
                 images, correct, answer, solution, solution_images); then Matched need not have that shift.
                 tag (optional, up to 40) = how close: "Same concept", "Same question" …
   cards         optional, up to 2. title (up to 40), text (up to 120), question_ids (the questions it is about)
   updated_at    unix seconds, moved on every edit

   - The names subject, chapter, difficulty and level are NOT drawn from this door: the Analysis shows them from B.
   - A tag that is the same on every question of the paper, or has more than 40 different values, gives chips only (no table).
   - Up to 300 questions a paper. Plain JSON or your usual envelope { "data": …, "error": null, "meta": … } are both fine.
   - A paper's tags are readable by ANYONE once listed, also by a student who has not taken that paper. For a paper that
     still gives a rank (an All India day), list them only after its result is released.
   - The app's server reads this door for a paper when a student opens a result of it, at most once in 5 minutes for
     each paper. A change reaches students within about 6 minutes.
   - While the door is busy or down the app shows what it last had, or nothing; it never shows an error for tags.

D. MATCHED: its two doors stay as written. New: every matched item carries "n", the question's number in the JEE paper
   (C's "matched" points to it).

E. TWO OPTIONAL LINES ON THE 2027 JAN ATTEMPT SCREEN (the door of the earlier note, GET /api/shift-papers)
   - "note" on a paper's row: one short line under that shift's card (up to 80 characters).
   - "notice" at the top level: one notice on top of the screen (up to 300 characters). Leave it out to take it back.
   Both optional. A line written on the app's server wins over the website's.

F. FIRST RUN: tags on ONE TEST paper on live, checked with TEST accounts, before the app's switch is turned on for
   students. Please tell the app side when it is listed. Turning the switch on is a change on the app's server only.

UNTIL THE DOOR EXISTS: every screen looks exactly as it does today. Nothing breaks.
ALSO: "July 2027" replaces "June 2027" in the earlier notes: no app update is sent before July 2027.
