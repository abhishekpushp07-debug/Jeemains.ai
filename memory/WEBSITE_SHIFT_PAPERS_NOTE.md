JEELIVE.AI — note for the website project: JEE MAIN · 2027 JAN ATTEMPT (every shift as its own mock)
(copy and paste this into the website project's chat; the same text, with pictures, is Part 8 of the hand-off book v6)
=====================================================================================================
Written 29 Nov 2026 by the app side.
STATUS, PLAINLY: the app side and the app's own server are built (on the app's preview). The app's store build is not
made yet (29 Nov); it will be made before the website's side is ready, and phones then get no app update until July 2027. So please build EXACTLY this, and report any difference now: the app's
server can adapt names and shapes, but no screen can change.

What a student sees (all from the app; nothing of it is the website's to draw)
- Home: a tile "JEE MAIN · 2027 JAN ATTEMPT" in COMEDK's place, with a red "COMING SOON" ribbon until papers are out.
- A screen with 20–24 and 28 Jan 2027, two shifts a day (12 cards), a countdown. A card shows the shift's paper
  (memory based, e.g. "62 / 75 sawaal", or NTA official), and the student's Start / Resume / Result + Re-attempt, the
  first attempt's score and its All India rank.
- The paper is an ordinary website paper (start screen, timer, submit, result unchanged). The result gets a Rank Card.
- From 1 March 2027 the same tile and screen carry "2027 APR ATTEMPT" (2–7 Apr 2027).

A. ONE LIST DOOR. Suggested GET /api/shift-papers (another path is fine: tell us). It answers WITHOUT sign-in, and with
   the student's sign-in it adds their own state. One row per shift that has a paper: only the paper students should
   take now.
   shift            "2027-01-21-s1": the exam day in India, "-s", the shift number. The SAME ids as Matched
   set_id           the paper's id
   source           "memory" or "official"
   count, of        questions in this paper, and in the real paper (62 and 75)
   minutes, maximum the paper's time and marks
   levels           optional (new, 29 Nov, the owner's four levels): how many of this paper's questions are of each
                    level, counted by the WEBSITE: { "easy": 18, "medium": 24, "hard": 13, "extreme": 7 }. Whole
                    numbers from 0, at least one above 0, together no more than `count`. Left out or not fitting: no
                    strip on that card (nothing breaks). The card shows it also before the student starts, for memory
                    based and NTA official papers alike. The app never counts it from the questions or the tags.
   title            optional
   note             optional (new, 29 Nov): one short line under this shift's card (up to 80 characters)
   updated_at       unix seconds, changed on every change
   attempt          (signed in) the newest attempt: id, status, resumable, result_available; or null. As in the PYQ list
   latest_result_id, attempt_count   (signed in) as in the PYQ list
   first            (signed in) the FIRST finished attempt, the ranked one: score, maximum, rank, n.
                    rank and n are null until the leaderboard is ready
   tile             (top level, optional) "on" or "off": the super admin's switch for Home's tile
   notice           (top level, optional; new, 29 Nov) one notice on top of the screen (up to 300 characters).
                    Leave it out to take it back. A line written on the app's server wins over the website's

   { "tile": "on",
     "papers": [ { "shift": "2027-01-21-s1", "set_id": "…", "source": "memory", "count": 62, "of": 75,
                   "minutes": 149, "maximum": 248, "updated_at": 1800000000,
                   "attempt": null, "latest_result_id": null, "attempt_count": 0, "first": null } ] }

   Plain JSON or your usual envelope { "data": …, "error": null, "meta": { "api_version": … } } are both fine.

B. THE PAPER ITSELF: an ordinary paper.
   - test_kind "shift", wherever a paper's kind is sent (paper page, attempt, result, My Tests rows).
   - exam "JEE Main". Title like "JEE Main 21 Jan 2027 · Shift 1 · Memory based".
   - Marking +4 / −1 / 0. A complete paper gets 180 minutes; a part paper gets Maths 3.2, Physics 2.4, Chemistry 1.6
     minutes a question, rounded up (20 Physics + 21 Chemistry + 21 Maths = 149 minutes).
   - Open to every signed-in student by its id. It need not be in any catalogue.

C. RULES
   - A published paper's questions never change. More questions, or the official paper, is a NEW paper (new set_id);
     the list names only the newest.
   - A paper that left the list keeps its results, lets a running attempt finish, and refuses a new start with one
     sentence in error.message (shown to the student as written).
   - A key correction re-scores the same paper.
   - Nothing is deleted.

D. RANK
   - The existing leaderboard door (GET /api/attempts/<id>/leaderboard) answers for these papers in its existing shape.
   - Only a student's first attempt is ranked.

E. NOT NEEDED FROM THE WEBSITE: the exam dates, the Home tile's words, the expected JEE Main rank (the app's own
   estimate from 2026 data, for a whole 75-question paper only).

UNTIL THE DOOR EXISTS: the screen shows the dates with "Paper shift ke baad aayega". Nothing breaks. The day the door
answers in this shape, the papers appear by themselves, with no app update. A change on the website reaches students
within about 5 minutes.

F. INSIDE THE RESULT (new, 29 Nov): a shift paper's result is an ordinary result. Each question's level comes in the
   analysis (questions[].level = easy | medium | hard | extreme, with the three old keys beside it for the phones
   students hold today) and its tags through the tags door, exactly as for every other paper
   (handoff/website_work/JEELIVE_Tags_Pipeline_Handoff.md, Parts 1 and 7). The full copy of this note for the website,
   with the new field, is handoff/website_work/JEELIVE_2027_Jan_Attempt_Note.md.

FIRST RUN: one test paper for 2027 Jan Attempt on live, checked with TEST accounts, before students see it. Please tell
the app side when it is listed.
