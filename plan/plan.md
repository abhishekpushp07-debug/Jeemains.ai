# JEE MAIN · 2027 JAN ATTEMPT and Matched: finished before the store build

On Home, COMEDK's tile gives its place to "JEE MAIN · 2027 JAN ATTEMPT": every shift of the January 2027 session as its own mock, memory based first and NTA official later, with an All India rank and a Rank Card.
The store build is made before the website builds its side, and no app update follows until June 2027. So this feature and Matched are both built to run from the app's own server, which can still be changed after the build.

## Who it's for
- **Students:** JEE Main students who want to sit the real January (and later April) shifts as mocks.
- **Owner:** hands the data notes to the website agent, and decides Publish and the store build.
- **Website agent:** builds the papers, ranks and Matched shifts to the notes in this plan.

## Core features and experience

**1. Home tile, in COMEDK's place**
- **Name:** "2027 JAN ATTEMPT", with a small "JEE MAIN" chip on the tile.
- **Ribbon:** a red diagonal band from corner to corner saying "COMING SOON", until the session's first paper is published. The tile still opens.
- **Line under the name:** "20 Jan se" before the session, then the number of shift papers ready.
- **From the day of Publish:** the tile shows at once, with the ribbon and the dates inside.
- **Switch:** on the app's server. Off means COMEDK's tile is back exactly as today. COMEDK stays under Explore ("comedk mocks") either way.

**2. The 2027 Jan Attempt screen**
- **Top:** "JEE Main · 2027 Jan Attempt", and a countdown to 20 Jan.
- **Dates:** 20, 21, 22, 23, 24 and 28 Jan, each with Shift 1 (9 AM–12 noon) and Shift 2 (3–6 PM). Today is highlighted.
- **Each shift card says where it is:**
  - "Paper shift ke baad aayega" (before the shift), or "Paper jald aa raha hai" (after it).
  - "MEMORY BASED · 62 / 75 sawaal" (part of the paper) or "MEMORY BASED · 75 sawaal".
  - "NTA OFFICIAL".
  - The student's own state: Start, Resume, Result, Re-attempt, with their score and All India rank.
  - "18 matched", when Matched has that shift. A tap opens it.
- **A paper opens as every paper does:** paper page, 60-second get-ready, timer, autosave, result, analysis, solutions, My Tests.
- **Owner's lines:** one notice on top of the screen and one short line per shift can be set from the server (for example "Paper raat 9 baje tak").
- **Signed-in students only.**

**3. Memory based → NTA official**
- The official paper takes the shift's place the moment it is published. The memory-based paper leaves the list.
- Results of the memory-based paper stay in My Tests.
- More recalled questions (62 → 70 → 75) arrive as a new paper for the same shift. A published paper's questions never change.
- A corrected answer key re-scores the same paper. The result shows the existing "revised scoring" note.

**4. All India rank of each shift mock**
- **In the result:** "Is paper ka leaderboard" for that mock, with the number of students.
- **On the shift card:** "#123 / 4,560" with the ranked score.
- **Rule:** only the first attempt is ranked. A re-attempt never changes the rank.
- **My Tests:** no rank chip there.

**5. Rank Card in Analysis**
- **Shows:** the All India rank in that mock, out of how many, the top percentage, the score, the date and shift, and "Memory based" or "NTA official".
- **Complete paper (75 questions, 300 marks):** also the expected JEE Main percentile and rank for that score, from the app's own Rank predictor (2026 data, normal paper, the student's saved category), with a button to the college predictor.
- **Part paper:** the mock rank only.
- **Before the rank is ready:** the score and one line saying when the rank appears.
- **WhatsApp:** the card can be sent as a photo.

**6. Dream College meter and My Tests**
- **Counts:** a complete memory-based paper and an NTA official paper.
- **Never counts:** a part paper (even 70 of 75), and a Matched paper.
- **My Tests label:** "JEE Main · Shift paper" for these, "JEE Main · Matched" for a Matched paper.

**7. Matched: changes in the app before the freeze**
- **Dream College meter:** a Matched paper never counts (decided now; this was the open point).
- **JEE question under ours:** shows on every phone, also one that never opened Matched.
- **Checks never run so far, run now:** the JEE question under ours while a paper is being solved, a shift with pictures, sign-up from the sheet to the end, and the card turning on with the first shift.
- **Nothing else in Matched changes.**

**8. What can and cannot change after the build**
- **Can change on the server, no app update:** dates and shift slots, the tile's name, chip and line, the ribbon, the notices, every switch (tile, rank chip, expected rank on the Rank Card, Matched's Home card), and any difference in the names or shapes of what the website sends.
- **Cannot change until June:** the look and words of the screens, the card states, the buttons, and anything the screens were not built to draw.
- **Bad or unknown data:** left out and never shown wrongly; it cannot break a screen.
- **April session (2–7 Apr 2027):** the same tile and screen carry it from 1 March as "2027 APR ATTEMPT", with January under its own pill.

## What the website must send for 2027 Jan Attempt
This becomes a copy-and-paste note, and a part of the feature book, at the end of the build.

**A. One list door.** Suggested `GET /api/shift-papers` (another path is fine). It answers without sign-in, and with the student's sign-in it adds their own state. One row per shift that has a paper: only the paper students should take now.

| Field | Meaning |
| --- | --- |
| `shift` | `2027-01-21-s1`: the exam day in India, `-s`, the shift number. The same ids as Matched |
| `set_id` | the paper's id |
| `source` | `"memory"` or `"official"` |
| `count`, `of` | questions in this paper, and in the real paper (62 and 75) |
| `minutes`, `maximum` | the paper's time and marks |
| `updated_at` | unix seconds, changed on every change |
| `attempt` (signed in) | the student's newest attempt: `id`, `status`, `resumable`, `result_available`; or null. As in the PYQ list |
| `latest_result_id`, `attempt_count` (signed in) | as in the PYQ list |
| `first` (signed in) | the student's first finished attempt, the ranked one: `score`, `maximum`, `rank`, `n`. `rank` and `n` are null until the leaderboard is ready |
| `tile` (top level, optional) | `"on"` or `"off"`: the super admin's switch for Home's tile |

```
{ "tile": "on",
  "papers": [ { "shift": "2027-01-21-s1", "set_id": "…", "source": "memory", "count": 62, "of": 75,
                "minutes": 149, "maximum": 248, "updated_at": 1800000000,
                "attempt": null, "latest_result_id": null, "attempt_count": 0, "first": null } ] }
```

**B. The paper itself:** an ordinary paper.
- `test_kind` `"shift"`, wherever a paper's kind is sent (paper page, attempt, result, My Tests rows).
- `exam` "JEE Main". Title like "JEE Main 21 Jan 2027 · Shift 1 · Memory based".
- Marking +4 / −1 / 0. A complete paper gets 180 minutes; a part paper gets Maths 3.2, Physics 2.4, Chemistry 1.6 minutes a question, rounded up.
- Open to every signed-in student by its id. It need not be in any catalogue.

**C. Rules**
- A published paper's questions never change. More questions, or the official paper, is a new paper; the list names only the newest.
- A paper that left the list keeps its results, lets a running attempt finish, and refuses a new start with one sentence (shown as written).
- A key correction re-scores the same paper.
- Nothing is deleted.

**D. Rank**
- The existing leaderboard door (`GET /api/attempts/<id>/leaderboard`) answers for these papers in its existing shape.
- Only a student's first attempt is ranked.

**E. Not needed from the website:** the exam dates, the Home tile's words, the expected JEE Main rank.

**Until the door exists:** the screen shows the dates with "Paper shift ke baad aayega". A change on the website reaches students within about 5 minutes.

## What to tell the website about Matched now
```
App → Website (Matched, 29 Nov 2026). The app's store build is frozen now; phones get no update until June 2027.
Please build Matched exactly as in the feature book, Part 2, and report any difference now: the app's server can
adapt names and shapes, but no screen can change.
1. Keep as written: shift id 2027-01-21-s1; updated_at the same number in the list and in the shift, changed on
   every edit; question_id = the question's id inside the paper; paper open to every signed-in student, +4 / −1;
   never delete a shift.
2. Pictures in a shift: https links that open without sign-in and never expire.
3. NEW: send test_kind "matched" on the paper's page, the attempt, the result and My Tests rows. Owner's decision:
   a Matched paper never counts in the Dream College meter.
4. NEW: the 2027 Jan Attempt shift papers will use these same shift ids (their note follows after the app build).
5. Leave Home's card switch at auto.
6. Before the first real shift: publish one rehearsal shift with the card switched off, tell the app side, and
   take it back after the check.
```

## User flow
1. Home shows "2027 JAN ATTEMPT" with the "COMING SOON" ribbon. A tap opens the dates, shifts and countdown.
2. On an exam day the shift's memory-based paper appears on its card. The student takes it and sees the result, the analysis, the All India rank and the Rank Card.
3. NTA's official paper later takes that card. The earlier result stays in My Tests.
4. "18 matched" on a card opens that shift in Matched.

## UI/UX feel
- **Home tile:** the same calm tile as its neighbours. The one bold touch is the red diagonal ribbon with white spaced capitals.
- **Screen:** a clean date timeline. Shift cards in the look of today's PYQ cards, JEE Main red accents, today softly lit.
- **Rank Card:** the Rank tab's card family. It turns ruby and gold with the other Rank Cards in the colour-cards task.
- **Nothing around these moves.** The start screen is not touched.

## Implementation phases
**Phase 1 (now, MVP).** Small pockets, each finished and checked alone before the next:
1. The app server's side: dates, the website's door, switches. Students see nothing.
2. The Home tile and ribbon.
3. The 2027 Jan Attempt screen, every card state.
4. All India rank, Dream College meter rule, My Tests label.
5. The Rank Card and its WhatsApp photo.
6. Matched: the changes of point 7.
7. The website note for 2027 Jan Attempt, added to the feature book.

**Phase 2 (before the store build).**
- **Ruby and gold cards, asked again first:** the Analysis "Report download" card with a faint India Gate line drawing, and the Rank Card family (JEE Main, BITSAT, COMEDK) with its WhatsApp photo. Folder shape, thin gold lines, no pictures. After the build this waits until June.
- **Student Choice live test on TEST accounts:** agreed earlier, not run yet. Only Misfire Mock was tested on live.
- **JLive Command:** independent check of the move to tribeapp.pro. Mission events are checked once the dashboard redeploys.
- **Release:** health check, Play Store readiness report, Publish, one store build, a short check on a real Android phone.

**Phase 3 (after the build, no app update).**
- The website builds both sides. One rehearsal shift for Matched and one test paper for 2027 Jan Attempt are run on live with TEST accounts.
- Any mismatch is fixed on the app's server.
- AITS and Analysis get their own plan.

## Assumptions
- **Build first:** the owner's choice. A fault in a phone screen found after the build stays until June; only the server side can be corrected.
- **All 12 shift slots show from day one.** NTA has not said which shifts are B.E./B.Tech. A slot that turns out to have no B.E./B.Tech paper is removed on the server.
- **Dates:** 20–24 and 28 Jan 2027, and 2–7 Apr 2027, from NTA's notice of 24 Oct 2026. They live on the app's server.
- **A paper the website publishes for a shift not in the dates** adds that shift by itself.
- **Only Paper 1 (B.E./B.Tech).**
- **Expected JEE Main rank:** an estimate from 2026 data for a normal paper. It can be switched off on the server.
- **A student who took the memory-based paper** finds that result in My Tests; the shift card then shows the official paper as new.
- **Rank per paper:** a newer version of a paper has its own rank list.
- **Matched link:** one way only, from a shift card to Matched. The Matched screens get no new button.
- **Preview only:** made-up sample shifts, pointing at real papers, let the owner see every state. They never reach students.
- **Tests:** TEST accounts only. The owner's account stays read-only, and nothing is written to the Dream meter.
- **No new analytics event names**, so the dashboard needs no change.
- **Wrong and left questions of these mocks** go to Misfire as for every paper, by the website's own rule.
- **Untouched:** exam timing, scoring, Student Choice, Misfire, Rapid Fire, AITS, the Rank tab's tools, the start screen.
