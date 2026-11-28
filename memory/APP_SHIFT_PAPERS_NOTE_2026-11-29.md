# App side ka note: 2027 Jan Attempt shift papers + Matched ke do naye point

Mila: 29 Nov 2026 (owner ne app project ka message yahan diya).

## Owner ka hukm (isi par chalna hai)
- "Isko padho, samjho, lekin iske liye kaam rok nahi dena."
- Yeh app ki MAANG hai website se, aur app ne kya bana liya uski khabar. Website ko yeh supply **sabse ant ke phase (Phase 3)** mein banani hai. Abhi Phase 1 Pocket 4 chalta rahega.
- Phone par June 2027 tak koi app update nahi jayega. Isliye app ki screen nahi badlegi; website ko EXACTLY yahi dena hai, aur jo bhi farq ho woh ABHI owner ko batana hai (app ka server naam aur shape adjust kar sakta hai).
- Jab website pehla test paper live par list kare, owner ko batana hai. Wahi pehli asli end-to-end jaanch hogi (TEST accounts se).
- Feature book v6, Part 8: `/app/handoff/feature_book/JEELIVE_Student_Choice_and_Matched_Book.pdf` (app project ka path; is project mein ho ya na ho, pehle dekh lena).

## Phase 3 mein banane se pehle yeh farq jaanch kar owner ko batane hain (abhi kuch nahi badla)
Yeh sirf yaad-dahani hai, code padh kar pakka karna hai, andaze se nahi:
1. List ka darwaza: app `GET /api/shift-papers` maangta hai (bina sign-in ke bhi jawab). Website par abhi Jan Attempt ka apna darwaza `GET /api/attempt-papers/jan-2027/status` hai. Path/shape alag ho to owner ko batana hai.
2. `test_kind` exactly `"shift"` (shift paper) aur exactly `"matched"` (Matched paper): paper page, attempt, result, My Tests rows, sab jagah.
3. Shift id `"2027-01-21-s1"`: Jan Attempt aur Matched dono mein WAHI id.
4. Part paper ka samay: Maths 3.2, Physics 2.4, Chemistry 1.6 minute prati sawaal, upar ki taraf round; poora paper 180 minute.
5. Published paper ke sawaal kabhi nahi badalte; zyada sawaal ya NTA paper = NAYA paper, nayi `set_id`. Purana list se hatta hai par result rehte hain, chalta attempt poora hota hai, naya start ek vaakya ke `error.message` se mana.
6. Key correction usi paper ko re-score karta hai.
7. Rank: `GET /api/attempts/<id>/leaderboard` maujooda shape mein; sirf pehla attempt ranked.
8. Matched paper Dream College meter mein kabhi nahi ginta (owner ka faisla; backlog mein pehle se hai).
9. Matched shift ki tasveerein: https link, bina sign-in, kabhi expire nahi.
10. Pehle asli shift se pehle: EK rehearsal shift, card band rakh kar; app side ko batana; jaanch ke baad wapas lena.
11. `tile`: `"on"` / `"off"` super admin ka switch. Home ka Matched card switch `"auto"` par rehne dena.

## App side ka poora message (jaisa mila, shabd-ba-shabd)

```
JEELIVE.AI: note for the website project
JEE MAIN · 2027 JAN ATTEMPT (every shift as its own mock) + two new points for Matched
Written 29 Nov 2026 by the app side.

STATUS: The app side and the app's own server are built. The app's store build is being made now, and phones get
no app update until June 2027. So please build EXACTLY this, and report any difference now. The app's server can
adapt names and shapes, but no screen can change.

WHAT A STUDENT SEES (all drawn by the app; nothing for the website to draw)
- Home: a tile "JEE MAIN · 2027 JAN ATTEMPT" in COMEDK's place, with a "COMING SOON" ribbon until papers are out.
- A screen with 20–24 and 28 Jan 2027, two shifts a day (12 cards), and a countdown. Each card shows the shift's
  paper (memory based, e.g. "62 / 75 sawaal", or NTA official) and the student's Start / Resume / Result +
  Re-attempt, with the first attempt's score and All India rank.
- The paper is an ordinary website paper: start screen, timer, submit and result are unchanged. The result gets a
  Rank Card.
- From 1 March 2027 the same tile and screen carry "2027 APR ATTEMPT" (2–7 Apr 2027).

A. ONE LIST DOOR
   Suggested path: GET /api/shift-papers (another path is fine, but tell us).
   It answers WITHOUT sign-in. With the student's sign-in, it also adds that student's own state.
   One row per shift that has a paper, and only the paper students should take now.

   shift            "2027-01-21-s1": the exam day in India, "-s", then the shift number. The SAME ids as Matched
   set_id           the paper's id (letters, digits, - and _ only; 6 to 80 characters)
   source           "memory" or "official"
   count, of        questions in this paper, and in the real paper (e.g. 62 and 75)
   minutes, maximum the paper's time and marks
   title            optional
   updated_at       unix seconds, changed on every change
   attempt          (signed in) the newest attempt: id, status (active / expired / completed / grading /
                    submitted), resumable, result_available; or null. Same as in the PYQ list
   latest_result_id, attempt_count   (signed in) same as in the PYQ list
   first            (signed in) the FIRST finished attempt, which is the ranked one: score, maximum, rank, n.
                    rank and n are null until the leaderboard is ready
   tile             (top level, optional) "on" or "off": the super admin's switch for Home's tile

   Example (signed in):
   { "tile": "on",
     "papers": [
       { "shift": "2027-01-20-s1", "set_id": "jee-main-2027-01-20-s1-memory-a", "source": "memory",
         "count": 62, "of": 75, "minutes": 149, "maximum": 248, "updated_at": 1800432000,
         "title": "JEE Main 20 Jan 2027 · Shift 1 · Memory based",
         "attempt": { "id": "6f1c2a9e-4b7d-4e21-9c3a-1d2e3f4a5b6c", "status": "completed",
                      "resumable": false, "result_available": true },
         "latest_result_id": "6f1c2a9e-4b7d-4e21-9c3a-1d2e3f4a5b6c", "attempt_count": 2,
         "first": { "score": 172, "maximum": 248, "rank": 123, "n": 4560 } },
       { "shift": "2027-01-20-s2", "set_id": "jee-main-2027-01-20-s2-official", "source": "official",
         "count": 75, "of": 75, "minutes": 180, "maximum": 300, "updated_at": 1800950400,
         "title": "JEE Main 20 Jan 2027 · Shift 2 · NTA official",
         "attempt": null, "latest_result_id": null, "attempt_count": 0, "first": null } ] }

   Signed out: the same rows without attempt / latest_result_id / attempt_count / first.
   Plain JSON or your usual envelope { "data": …, "error": null, "meta": { "api_version": … } } are both fine.
   A 401/403 on the signed-in read makes the app renew the student's session and ask once more.

B. THE PAPER ITSELF: an ordinary paper
   - test_kind exactly "shift", wherever a paper's kind is sent (paper page, attempt, result, My Tests rows).
   - exam "JEE Main". Title like "JEE Main 21 Jan 2027 · Shift 1 · Memory based".
   - Marking +4 / −1 / 0.
   - Time: a complete paper gets 180 minutes. A part paper gets 3.2 minutes per Maths question, 2.4 per Physics
     question and 1.6 per Chemistry question, rounded UP (20 Physics + 21 Chemistry + 21 Maths = 149 minutes).
   - Open to every signed-in student by its id. It need not be in any catalogue.

C. RULES
   - A published paper's questions never change. More questions, or NTA's official paper, is a NEW paper with a new
     set_id. The list names only the newest; older results stay in the students' My Tests.
   - A paper that has left the list keeps its results and lets a running attempt finish, but refuses a new start
     with one sentence in error.message (the app shows it to the student as written).
   - A key correction re-scores the same paper (no new paper).
   - Nothing is ever deleted.

D. RANK
   - The existing leaderboard door GET /api/attempts/<id>/leaderboard answers for these papers in its existing
     shape: state "ready", n, you.rank (between 1 and n), you.score.
   - Only a student's first attempt is ranked. For a re-attempt, answer as you do for a re-attempt of any paper
     today (e.g. state "none").
   - A newer version of a paper has its own rank list (it is another paper).

E. NOT NEEDED FROM THE WEBSITE
   The exam dates, the Home tile's words and the expected JEE Main rank. The app makes its own estimate from 2026
   data, for a complete 75-question paper only.

UNTIL THE DOOR EXISTS (today it answers 404): the screen shows the dates and "Paper shift ke baad aayega", and
nothing breaks. The day the door answers in this shape, the papers appear by themselves, with no app update.
A change on the website reaches students within about 5 minutes.

SUPER ADMIN, AFTER EVERY JEE MAIN SHIFT
1. When the memory-based paper is ready: publish it as a paper (B) and list it (A) with source "memory", count
   and of.
2. When more questions come in: publish a NEW paper with all of them, listed in place of the old one. Never add
   questions to a published paper.
3. When NTA's official paper is out: publish a NEW paper with source "official", listed in place of the
   memory-based one.
4. If a slot has no B.E./B.Tech paper: tell the app side, and its card will be removed on the app's server.
5. Home's tile can be switched off with tile: "off" (and back on with "on").

MATCHED: please keep, plus two new points
1. Keep as before: shift id "2027-01-21-s1"; updated_at the same number in the list and in the shift, changed on
   every edit; question_id = the question's id inside the paper; the paper open to every signed-in student,
   +4 / −1; never delete a shift.
2. Pictures in a shift: https links that open without sign-in and never expire.
3. NEW: send test_kind exactly "matched" on the paper page, the attempt, the result and My Tests rows. Owner's
   decision: a Matched paper never counts in the Dream College meter.
4. NEW: the 2027 Jan Attempt shift papers use these SAME shift ids.
5. Leave Home's Matched card switch at "auto".
6. Before the first real shift: publish ONE rehearsal shift with the card switched off, tell the app side, and
   take it back after the check.

FIRST RUN: before students see anything, list one test paper for the 2027 Jan Attempt on live and tell the app
side. We will check it with TEST accounts.
```

App side ki do yaad-dahaniyan:
- Unka jawab: agar website path ya kisi field ka naam alag rakhe, to owner ko bata dena; app ka server adjust kar lega, phone par update nahi chahiye.
- Pehla test paper: jab website pehla test paper list kare, owner ko batana.
