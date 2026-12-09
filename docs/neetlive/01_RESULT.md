# 01. The result: what NeetLive must be when it is done

NeetLive.ai is **JeeLive.ai for NEET UG**. A student preparing for NEET gets everything a JeeLive student gets. The owner gets everything the JeeLive owner gets. The only differences:
- **Content:** NEET papers, NEET chapters, NEET rules. The owner uploads all of it through Super Admin, from an empty start.
- **Brand:** the NeetLive logo, with baby pink and royal blue as the main colours, and orange and royal red as accents.

"Done" means every line of this page is true. Each line can be checked, and 07_GATES.md says how.

## 1. The owner's side (Super Admin): not a bit less than JeeLive

Every screen of JeeLive's Super Admin exists in NeetLive. Each has the same controls, states, switches, safety holds and look (in the NeetLive colours). Screens and their pictures are in 03_SUPER_ADMIN.md. The full list:

| Area | Screen | Must do in NeetLive |
|---|---|---|
| Master | Super Admin home | Exam cards, "Aaj" strip (mocks to fix, ready for Live, student reports), owner switches (App-first, Rapid Fire sign-in, Google PYQ pages, ...), storage badge |
| Master | Exam › mock type › mock | Exam › type › mock lists with the five states (Draft, Live, Scheduled, Off, Library); write a mock by hand; fix list; student reports |
| PDF Engine | Upload, pages, cuts, Picture badlo | Upload a book PDF in 6 MB parts. It is read page by page, cut into question and option pictures without AI, checked, kept as a Draft, previewed like a student, then published. Picture proof runs before Live |
| PDF Engine | Chapter-wise PDFs | Split a PDF into chapters, rename, pick subjects, mark starts |
| Library | Library | Tests taken away from students, every old score kept, restorable, downloadable |
| People | Students | Student list, test accounts ("Test account", "Aage ke AITS"), resets, QA cleanup, "Search se students" |
| People | Team | Staff roles and access |
| Practice | Student Choice | The student makes his own paper; random, weightage and Misfire modes; owner switches |
| Practice | High Chance | The owner's ~300 most-repeated-concept questions per subject: upload, "Machine se kaato", "Poori PDF, AI se", tags sheet, Tag Bank, chapter gaps, chapter-wise switch (Off / test account / all), "Theek karo" |
| Practice | Solution button | Solution during a paper: rules, which papers, the owner's controls; "Sirf mera hal dikhao" (Off at first) |
| Practice | Score 200 (NEET name: OWNER DECIDES) | The owner's series question banks (JeeLive: Bloodline, Wing Fire): upload, DNA join, crop, original mocks, the student's own weightage paper |
| Engine | Matched | Upload, 50 Mocks, Jaanch, Cards, Real papers, Students tak, Yaad, Poora database, January din (NEET: the real paper day), Exams, Issues, Settings. Paid reading only when the owner presses; publication Off by default |
| Engine | Level aur Tags | Where a question's level comes from, class 11 / 12 per chapter, the owner's switches |
| Ops | Final check | The owner's steps before `deploy`, each with what the server holds now (reads only) |
| Ops | Storage, machine, integrity | Storage health and badge, stuck uploads, failed work, integrity checks (counts only) |
| Content | Guides | Upload articles (.md / .txt / .docx or pasted); published ones are public pages |
| Ops | CEO dashboard API | Read-only numbers for the owner's separate dashboard (its own key) |

**Parity rule:** if a JeeLive Super Admin screen has a button, a filter, a state, a count, an undo, a warning or a switch, NeetLive has it too. If it doesn't fit NEET (for example JEE's numerical answer box), it is kept and hidden, never deleted, because the machine is shared.

## 2. The student's side

Screens and pictures are in 04_STUDENT_SIDE.md.

- **Way in:** landing page (signed out), phone + PIN sign-up and sign-in, sign-in pop-up, forgot PIN, delete account, privacy, contact, accessibility.
- **Home:** greeting, the All India NEET series card ("Start" opens the series page; the mock starts from a pop-up there), practice cards, Rapid Fire button (when the app side is live).
- **Exam hub (NEET UG only):** Mock tests, Chapter-wise tests, PYQ papers, All India series, the year's real paper (JeeLive's "2027 Jan Attempt"; NEET: "NEET 2027 paper"), High Chance, Score 200 (NEET name), Student Choice, Matched (when the owner publishes).
- **Taking a paper:** instructions, get-ready countdown, the player:
  - 180 questions in four subject parts,
  - free navigation, mark for review,
  - autosave that survives a lost connection,
  - timer,
  - confidence estimate,
  - review and submit.
- **After a paper:**
  - result, with a score ledger that can never be changed and score corrections as new versions,
  - solutions: the owner's own solution first,
  - analysis by subject and chapter, accuracy and time, class average and topper, weak spots,
  - the A4 PDF report and share picture,
  - Misfire (every wrong or skipped question) and the Misfire Mock,
  - Compare with a friend, question reports.
- **All India series:** day map, today's paper, the day window (open to 23:59; the last start leaves the full 180 minutes; every starter keeps the full time), marks, streak, whole-series leaderboard, rank journey, insights, display name, rank and streak share with the student's own link.
- **Also:**
  - My Tests (saved papers, history, kinds) and Saved drafts,
  - Mission (invite friends, the student's own link),
  - Rank (NEET rank and college tools, from the app server),
  - Profile (preferences, marketing consent, "Meri details"),
  - Competitions, Book series, Test pass, Guides.
- **Search:** public NEET PYQ pages (question, options, key, the owner's solution where "Sirf mera hal" is On), Guides pages, sitemap, IndexNow once an hour.
- **Devices:** works at 340 px, 390 px, tablet and laptop; light and dark; Android App-first switch (Off until the owner turns it On).

## 3. What must stay exactly as JeeLive does it

These are the machine. They are not content, so they don't change:
- **Scoring:** one exact score ledger per attempt, frozen at submit. Corrections are new versions, never edits. Unknown marking policies fail closed.
- **Answers:** saved atomically with a receipt, in sequence, and they survive reloads and a lost network.
- **Pictures:**
  - proven in storage before a paper goes Live,
  - sent as signed, cache-friendly parts,
  - WebP copies for the app,
  - ETag / 304 answers.
- **Request safety:**
  - every API route has a contract (`route_contracts.py`: who may call it, its tier, its body limit),
  - JSON size limits,
  - rate limits on sign-in and phone.
- **Jobs:** durable jobs and the 15-minute maintenance cron. Expired attempts are finished. Stuck PDF steps are let go and retried.
- **PDF reading:** untrusted PDFs are read only inside the sealed worker sandbox.
- **AI spending:** every paid AI action waits for the owner's press. Student-side automatic AI solving stays paused, as in JeeLive (the endpoint answers 410).
- **Switches:** every student-exposure switch that is Off in JeeLive starts Off in NeetLive.
- **Speed:** a short-lived cache for public data only, never personal data, with MongoDB as the fallback when Redis is slow.

## 4. What NeetLive must never do

- Read or write JeeLive's database, storage bucket, Redis keys, app server or domain.
- Show the words JEE, JeeLive, IIT, JoSAA, BITSAT, COMEDK, Mathematics, "numerical" or "shift" to a NEET student. Appendix A1 lists every place they live today.
- Copy any JeeLive student, attempt, score, audit or phone number. NeetLive starts with no students.
- Spend money on AI without the owner pressing for it.
- Deploy without the owner writing `deploy`.

## 5. How the owner will know it is done

1. Every gate in 07_GATES.md is closed, each with its proof written in the NeetLive project's memory.
2. Appendix A1, re-generated in the NeetLive copy, shows no JEE word on any student path. Anything left is in a JeeLive-only module, listed and explained.
3. The parity table at the end of 03_SUPER_ADMIN.md is ticked line by line, with a NeetLive screenshot beside each JeeLive one.
4. A real NEET paper, uploaded by the owner through Super Admin, has been taken end to end by a test student at 390 px and laptop: result, analysis, PDF report and leaderboard.
5. JeeLive was checked after NeetLive's launch and is unchanged.
