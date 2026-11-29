# Part 8 — JEE Main · 2027 Jan Attempt: every shift as its own mock (new in version 6)

## 8.1 What a student sees

- **Home.** In COMEDK's place, a tile "JEE MAIN · 2027 JAN ATTEMPT" with the line "20 Jan se" and a red diagonal ribbon "COMING SOON". Once papers are out, the line says "1 paper ready" / "N papers ready" and the ribbon goes. The tile, its words and the ribbon come from the app's server (8.2), not from the website. If the tile is switched off, Home shows COMEDK's tile exactly as before.
- **The screen** (a tap on the tile). The session's days, 20–24 and 28 Jan 2027, with **two shifts a day: 12 cards from day one**, and a countdown to the first shift. Each card is in one of these states:

| Card state | What it shows |
| --- | --- |
| before the shift ends, no paper | "Paper shift ke baad aayega" |
| the shift is over, no paper yet | "Paper jald aa raha hai" |
| a memory-based paper, part of the real one | "MEMORY BASED · 62 / 75 sawaal", and Start |
| a memory-based paper, whole | "MEMORY BASED · 75 sawaal", and Start |
| NTA's official paper | "NTA OFFICIAL", and Start |
| started, not handed in | Resume |
| handed in | the score of the student's **first** attempt, its All India rank ("#123 / 4,560"; "Rank thodi der mein" until the rank is ready), Result and Re-attempt |
| Matched has questions of this shift | "18 matched": opens that shift in Matched (one way only) |

- **The paper** is an ordinary website paper: the same start screen, timer, answers, submit and result as every paper. Nothing of the start screen changes.
- **The result.** Under the analysis, the **Rank Card** of this paper: the All India rank of this mock, top %, how many students, the score, the day and the shift, "Memory based" or "NTA official", and a WhatsApp photo. For a **whole paper only (75 questions, 300 marks)** the card adds the **expected JEE Main percentile and rank** (the app's own estimate from 2026 data, never the website's) and a College predictor. Until the rank is ready: the score and one line ("Rank sabka time khatam hone par aayega").
- **My Tests** shows these results with "JEE Main · Shift paper"; **no rank in My Tests**.
- **The Dream College meter** counts a shift paper only when it is the whole paper (75 questions, 300 marks). A part paper (62 of 75) never counts.
- **From 1 March 2027** the same tile and screen carry "2027 APR ATTEMPT" (2–7 Apr 2027); January stays under its own pill.

[[shots: y01_home_tile | Home before the first paper: the tile and its ribbon, in COMEDK's place ; y02_shift_screen | The screen: countdown, days and shift cards (made-up preview samples) ; y03_shift_cards | 21 and 22 Jan: an NTA official paper handed in (its rank not ready yet), a memory-based paper being taken, a paper to start, a shift still to come ; y04_rank_card | The Rank Card of a whole paper, with the expected JEE Main rank (a stand-in result)]]

The pictures show **made-up sample shifts that exist on the app's preview only**. Each points at a real 2026 PYQ paper, so that the states can be seen; they are never shown outside the app's own workspace (Part 2.12 says how).

## 8.2 What the app's server decides by itself (nothing for the website)

The app's store build is made **before** the website builds its side, and phones get no app update until July 2027. So the app's server is the adapter: whatever the website sends is shaped there into the one form the screens draw.

- **Lives on the app's server, changed with a Publish, no app update:** the dates and the shift slots (9 AM – 12 noon, 3 – 6 PM), the tile's name, chip and line, the ribbon, a notice on top of the screen and one short line under a shift (the website may send its own, 8.3; the app's server's wins), the words of each card state, the switches (the tile, the rank chip on a card, the expected rank on the Rank Card), and any difference in the names or shapes of what the website sends.
- **A slot that turns out to have no B.E./B.Tech paper** is removed on the app's server. **A paper for a shift not in the dates** adds that shift by itself (up to a week around the session's days).
- **Not needed from the website:** the exam dates, the Home tile's words, the expected JEE Main rank.
- **Bad or unknown data** is left out and never shown wrongly; it cannot break a screen.

## 8.3 What the website builds: one list door

Suggested `GET /api/shift-papers` (another path is fine: tell the app side). It answers **without sign-in**, and with the student's sign-in it adds **their own state**. One row per shift that has a paper: **only the paper students should take now**.

| Field | Meaning |
| --- | --- |
| `shift` | `2027-01-21-s1`: the exam day in India, `-s`, the shift number. **The same ids as Matched** |
| `set_id` | the paper's id (letters, digits, `-`, `_`; 6 to 80 of them) |
| `source` | `"memory"` or `"official"` |
| `count`, `of` | questions in this paper, and in the real paper (62 and 75). `of` may be left out for a whole paper |
| `minutes`, `maximum` | the paper's time and marks |
| `title` | optional: the paper's name |
| `note` | optional (new in version 7): one short line under this shift's card, up to 80 characters |
| `updated_at` | unix seconds, **changed on every change** |
| `attempt` (signed in) | the student's newest attempt: `id`, `status` (`active`, `expired`, `completed`, `grading`, `submitted`), `resumable`, `result_available`; or `null`. As in the PYQ list |
| `latest_result_id`, `attempt_count` (signed in) | as in the PYQ list |
| `first` (signed in) | the student's **first** finished attempt, the ranked one: `score`, `maximum`, `rank`, `n`. `rank` and `n` are `null` until the leaderboard is ready |
| `tile` (top level, optional) | `"on"` or `"off"`: the super admin's switch for Home's tile |
| `notice` (top level, optional) | new in version 7: one notice on top of the screen, up to 300 characters. Leave it out to take it back |

**Signed out** (what the app's server copies every 2 minutes):

{{file:examples/shift_papers_public.json}}

**Signed in** (read with the student's own session when the screen is opened):

{{file:examples/shift_papers_signed_in.json}}

Both examples were run through the app server's own code when this book was built (`backend/shift_papers.py`): the first row is drawn "MEMORY BASED · 62 / 75 sawaal", the second "NTA OFFICIAL"; the signed-in student sees Result and Re-attempt with "Score 172 / 248" and "#123 / 4,560" on the first card, and Start on the second.

**What the app's server accepts** (so that a small difference never hides a paper): plain JSON or the website's envelope; the list under `papers` (or `items`, or `shifts`, or a bare list); `shift_id` for `shift`; `"Memory"` for `"memory"`; a whole number written `62.0`. An answer with **no list at all** is taken as no answer (nothing changes). A row without a usable `shift`, `set_id`, `source` or `count` is left out. Two rows for one shift: the one with the newer `updated_at` is shown. At most 200 rows are read. A 401 or 403 to the signed-in read makes the app renew the student's session and ask once more.

## 8.4 The paper itself

An **ordinary paper** of the website:

- `test_kind` exactly **`"shift"`**, wherever a paper's kind is sent (the paper's page, the attempt, the result, My Tests rows).
- `exam` "JEE Main". A title like "JEE Main 21 Jan 2027 · Shift 1 · Memory based".
- Marking **+4 / −1 / 0**. A whole paper gets **180 minutes**; a part paper gets Maths 3.2, Physics 2.4, Chemistry 1.6 minutes a question, rounded **up** (the same rule as Part 0.4, point 5: 20 Physics + 21 Chemistry + 21 Maths = 149 minutes).
- Open to every signed-in student by its id. It need not be in any catalogue.

## 8.5 Rules

- **A published paper's questions never change.** More questions, or NTA's official paper, is **a new paper with a new `set_id`**; the list names only the newest. (The app's server remembers every paper a shift ever had, so the result of an older paper keeps its Rank Card.)
- **A paper that left the list** keeps its results, lets a running attempt finish, and refuses a new start with one sentence in `error.message` (the app shows it as written).
- **A key correction re-scores the same paper** (no new paper).
- **Nothing is deleted.** A shift the website stops listing is kept on the app's server as "not listed"; its card goes back to "Paper jald aa raha hai".

## 8.6 Rank

- The existing leaderboard door `GET /api/attempts/<id>/leaderboard` answers for these papers **in its existing shape** (Part 7.2). The Rank Card shows a rank only with `state` `"ready"`, a number `n`, and `you.rank` between 1 and `n`. Any other `state` shows its line, as on every paper.
- **Only a student's first attempt is ranked.** For a re-attempt the door answers what it answers for a re-attempt of any paper today (for example `state` `"none"`), and the card shows that line ("Is test par Rank nahi banta"). A mistake retry (only the wrong and left questions) gets no Rank Card at all. `first` in the list (8.3) is the first attempt.
- **A newer version of a paper has its own rank list** (it is another paper).

## 8.7 Until the door exists, and how fast a change arrives

- **Until the door exists** (today it answers 404), the screen shows the dates and every card says "Paper shift ke baad aayega", then "Paper jald aa raha hai". Nothing breaks. The day the door answers in this shape, the papers appear by themselves, **without an app update**.
- **A change on the website reaches students within about 5 minutes** (the app's server copies the list every 2 minutes; its answers are kept up to a minute). A student's own state (Start / Resume / Result) is read fresh when the screen is opened (kept 20 seconds).

## 8.8 Matched: what changes (29 Nov 2026)

The message sent to the website for Matched, repeated here so that it is in one book:

1. Keep as written (Part 2): shift id `2027-01-21-s1`; `updated_at` the same number in the list and in the shift, changed on every edit; `question_id` = the question's id inside the paper; the paper open to every signed-in student, +4 / −1; never delete a shift.
2. Pictures in a shift: https links that open without sign-in and never expire.
3. **New:** send `test_kind` **`"matched"`** on the paper's page, the attempt, the result and My Tests rows. The owner's decision: **a Matched paper never counts in the Dream College meter.** (With it, the JEE Main question under ours shows on every phone, also on one that never opened Matched.)
4. **New:** the 2027 Jan Attempt shift papers use **these same shift ids**.
5. Leave Home's card switch at `auto`.
6. Before the first real shift: publish **one rehearsal shift with the card switched off**, tell the app side, and take it back after the check.

## 8.9 The super admin, after every JEE Main shift

1. When the memory-based paper is ready: publish it as a paper (8.4) and list it in the door (8.3) with `source` `"memory"`, its `count` and `of`.
2. When more questions come in: a **new** paper with all of them, listed in place of the old one. Never add questions to a published paper.
3. When NTA's official paper is out: a **new** paper with `source` `"official"`, listed in place of the memory-based one. The earlier results stay in the students' My Tests.
4. A shift with no B.E./B.Tech paper: tell the app side; its card is removed on the app's server.
5. Home's tile can be switched off with `tile: "off"` (and on again with `"on"`).

## 8.10 What was checked, and what was not

**Checked on {{TODAY}}**, on the app's preview with made-up sample shifts and real 2026 papers standing in, TEST accounts only (nothing was written to a student's account or the Dream College meter): the tile and its ribbon (on, off, long words, at 390 and 340 px); the screen in every card state, the countdown reaching zero, the January / April pills; the Dream College rule and the My Tests label; the Rank Card (whole paper, part paper, rank not ready, a mistake retry, NTA official, at 390 and 340 px); Matched's JEE question under ours while a paper is being solved and in its solutions, on a phone that never opened Matched, a shift with pictures, sign-up from the sheet to the end, and the Home card turning on with the first shift. The app server's tests of this part (`backend/tests/test_shift_papers.py`): {{SHIFT_TESTS_LINE}}.

**Not checked**

- Anything on a real phone. The WhatsApp photo of the Rank Card is made by the phone; in a browser the card is shared as words.
- The website's door, its papers and its leaderboard for them: they do not exist yet. **The first paper the website lists on a test setup is the first true end-to-end run: tell the app side before students see it** (Part 0.4, rule 20).
