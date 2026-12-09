# 03. Super Admin: every screen, what it does, and the NeetLive parity check

**The owner's rule:** NeetLive's Super Admin is "as powerful as yours, not a bit less in any of the feature or look". This page is the list that makes it checkable. For every screen: the JeeLive picture, what the screen is for, what is on it, and what changes for NEET. The table at the end is ticked at G7 and G8, with a NeetLive picture beside each JeeLive one.

**About the pictures:**
- They are JeeLive's **preview**, taken on 9 Dec 2026 from a disposable copy of the preview's content, signed in as a TEST owner. No real student is in any picture; phone numbers of the TEST accounts are blurred.
- **Switch states in the pictures are the preview's state, not a recommendation.** NeetLive starts with every student-exposure switch Off.
- Counts (222 tests, 3,750 cards...) are the preview's content. NeetLive starts at zero.
- Pictures are 1440 px wide; long screens are cut at 3,000 px.

**How Super Admin is reached:** staff sign in at `/owner-login` (email + password); the owner's home is `/super-admin`. The top block (Super Admin · Master) and its tab row are on every Super Admin screen. Reviewers (Team) see only the Review screens.

---

## 1. Master (the home of Super Admin)

![Super Admin home](screens/sa01_home.jpg)

`/super-admin` · `features/admin/master/MasterHome.js`

**What it is:** the owner's home. From here every other screen opens.

**On it:**
- **The tab row:** Library, Students, Team, Student Choice, High chance, Solution button, Matched, Score 200, Level aur Tags, Final check, Guides, and the **Storage badge** (which store pictures go to, with a red dot when something needs a look).
- **"Aaj" strip:** "20 mock fix karne hain" (mocks that need fixing), "24 Live ke liye taiyaar" (ready to go Live), "0 student report".
- **Owner switches, each with its own explanation in the owner's Hinglish:**
  - "Android par App-first" (Off),
  - "Rapid Fire: ek hi sign-in" (Off until the app team says their half is live),
  - "Google pages: JEE Main PYQ" with two switches ("Google pages", "PYQ pages"), the count of questions ready, the "Roke gaye sawaal" list, the IndexNow status and an "Abhi bhejo" button,
  - "Search se students" (new students from Google / Bing in 7 / 30 / 90 days, counts only, never a name or number).
- **Exam cards** (further down): one card per exam (`master-exam-<slug>`), and the unplaced content.

**NEET changes:** one exam card, NEET UG. "Google pages: NEET UG PYQ". Everything else the same.

---

## 2. Exam › mock types

![An exam's mock types](screens/sa02_exam.jpg)

`/super-admin/exam/<slug>` · `MasterExam.js`

**What it is:** the exam's sections (mock types) in the order students see them.

**On it:** the exam's subjects; "Student ki tarah dekho" (see it as a student); "Mock type jodo" (add a type); for each type: its kind, number of mocks, how many Live, minutes, marking; move up / down, settings, hide, "Kholo". A type shows to students only when it has at least one Live mock. "Results" (always shown to students).

JeeLive's types: PYQ Papers, Mock Tests, Chapter-wise Tests, All India Test Series, 2027 Jan Attempt.

**NEET changes:** NEET UG's subjects (Physics · Chemistry · Botany · Zoology); types PYQ Papers, Mock Tests, Chapter-wise Tests, All India NEET Test Series, NEET 2027 paper. Minutes and marking from `EXAM_RULES` (180 min, +4 / -1).

---

## 3. Exam › type › mocks

![A mock type's mocks](screens/sa03_exam_type.jpg)

`MasterType.js`

**What it is:** every mock of one type, with its state.

**On it:** "Upload PDF", "Write" (a mock by hand, `WriteEditor.js`), "Phone preview link"; the path students see ("Website aur App: Home › JEE Main › PYQ Papers"); "Sab chuno" (select all) for bulk actions; for each mock: number, title, year, questions, minutes, its kind (Verified PYQ), warnings (for example "75 sawaal is section mein pehle se hain", a duplicate warning), the Live switch, the **status** menu (Draft, Live, Scheduled, Off, Library) and the eye (preview).

**NEET changes:** titles like "NEET UG PYQ · 2025"; 180 questions per paper; the duplicate warnings work the same.

---

## 4. Library

![Library](screens/sa04_library.jpg)

`/super-admin/library` · `AdminLibrary.js`, `library.py`

**What it is:** the recycle bin for tests. Students see nothing here; their old scores stay; one click puts a test back where it was.

**On it:** counts (tests in the Library, student attempts kept, uploads never Live); "Library kaise kaam karti hai" (how it works, in the owner's words), "Fresh start" notes with links; filters by exam and type; search; per group: ZIP download, "Restore all", "Delete all" (only for what never reached students); "Sab ZIP mein download karo".

**NEET changes:** NEET UG only. The same rules.

---

## 5. Students

![Students](screens/sa05_students.jpg)

`/super-admin/students` · `AdminStudents.js`

**What it is:** registered students' mobile numbers, seen only by the owner. PIN reset, removing a name from leaderboards, closing or opening an account.

**On it:** search by mobile number; per student: "Test account lagao" (a test account is left out of other students' leaderboards, the series rank and the CEO's counts; it still sees itself), "Store review account" (for the Play Store reviewers), "PIN reset", "Naam hatao" (where a display name exists), "Band karo" (close). "Wapas lao" brings back a deleted account inside 30 days.

**NEET changes:** none.

---

## 6. Team

![Team](screens/sa06_team.jpg)

`/super-admin/team` · `AdminTeam.js`

**What it is:** staff access. A reviewer sees only Review: held mocks, question reports, solution checks. Upload, Live, exams, students and team stay with the owner.

**On it:** reviewers list; "Review access do" (give review access by staff email).

**NEET changes:** none.

---

## 7. Student Choice

![Student Choice](screens/sa07_choice.jpg)

`/super-admin/choice` · `AdminChoice.js`, `choice.py`

**What it is:** students build their own paper from the Live chapter-wise questions. With both main switches Off, the website and app work exactly as before.

**On it:** today's and all-time counts (papers, makers, students, chosen questions, random mocks, random questions, started); the switches "Sawaal khud chunna", "Random mock", "Random sawaal (chune chapters se)", "Chapter weightage (Zyada ×2)", "Chapter ki pakki ginti"; limits ("Most questions in a paper", "Top per subject", papers a day: no limit); minutes a question per subject; the sum line ("25 + 25 + 25 = 180 min ..."); Save with its revision; **Misfire Mock** settings below.

**NEET changes:** 4 subjects; most questions in a paper 180; minutes per subject (OWNER DECIDES, 05 §2); the sum line with 4 subjects.

---

## 8. High chance

![High chance](screens/sa08_high_chance.jpg)

`/super-admin/high-chance` · `AdminHighChance.js`, `high_chance.py`, `hc_*.py`

**What it is:** per subject about 300 questions of the most-repeated concepts; a High Chance mock is up to 75 questions and 180 minutes, +4 / -1 / 0; no rank, leaderboard or Dream College meter.

**On it:** counts (today's mocks, all mocks, makers); per subject "khula" switches (Off at start; once open, the box shows on website and app within 2 to 4 minutes; all open = the big button); Save with revision; **Chapter-wise** switch (Off / Sirf test account / Sab students); "AI se PDF padhna" with its daily page limit; per-subject tabs with the list; **"Poori PDF upload"** (up to 100 MB) with two ways: **"Machine se kaato"** (free, instant, by the PHY-001 labels) and **"AI se padho"** (paid, from the AI balance); tags sheet, Tag Bank, chapter gaps, "Theek karo", Refresh.

**NEET changes:** 4 subjects (Physics, Chemistry, Botany, Zoology khula); a NEET High Chance mock size (OWNER DECIDES: JEE's 75 of 75; NEET's natural size is 180, or a shorter practice paper); labels like BOT-001 / ZOO-001 for the machine cut; syllabus gaps against the NMC NEET syllabus.

---

## 9. Solution button (during a paper)

![Solution button](screens/sa09_solution.jpg)

`/super-admin/solution` · `AdminSolution.js`, `solution_rules.py`, `solution_live.py`, `OneSolution.js`

**What it is:** opening a solution during a paper locks that question's answer, stops the paper's clock, gives 10 minutes per question, and the total time is capped at 5 hours minus the paper time. Never in AITS, live exams or competition papers.

**On it:** counts (today, total); per paper kind Off / Sirf test accounts / Sab students: Chapter-wise tests, Owner ke mocks, PYQ aur 2027 Jan Attempt, Student Choice aur High Chance, Bloodline aur Wing Fire (Score 200), Misfire Mock, Matched papers, Galtiyan dobara, Baaki practice tests; "Save (N badlav)"; "Sabse zyada khule solution"; **"Sirf mera hal dikhao"** (where a question has the owner's own solution, students see only that one; Off at first).

**NEET changes:** "PYQ aur NEET 2027 paper"; Score 200's NEET name. Same rules.

---

## 10. Score 200

![Score 200](screens/sa10_score200.jpg)

`/super-admin/score-200` · `features/admin/score200/*`, `t200_*.py`

**What it is:** the owner's series banks. Each series: 1,800 questions, 24 original mocks (75 questions, 180 minutes, +4 / -1 / 0, numerical with minus and 0 too), original mock and the fresh (weightage) paper. No rank and no Dream Meter yet.

**On it:** the two series tabs ("Bloodline · Push to 160", "Wing Fire · Fly to 200"); counts (bank version, Live mocks, crop pass, fresh papers, pictures); switches "Series students ko dikhe" and "Fresh paper (weightage) chalu" (Off); three tabs: **PDF aur Dry run** (bank PDF + DNA Excel, "Dry run chalao"), **Mocks aur Crop**, **Recipe aur Samples**.

**NEET changes:** the product's NEET name and the series' names (OWNER DECIDES); NEET bank sizes and mock size (180 questions); MCQ only.

---

## 11. Level aur Tags

![Level aur Tags](screens/sa11_levels.jpg)

`/super-admin/levels` · `features/admin/levels/*`, `levels.py`, `class_levels.py`

**What it is:** every question's level comes from its "home". With a section's switch On, the analysis of that section shows the level from the question's card: Easy, Medium, Hard, Extremely hard. Score, rank, papers and attempts never change; Off brings back the old analysis.

**On it:** the four level bands with counts (Easy 0 to 37, Medium 38 to 50, Hard 51 to 59, Extremely hard 60 to 100); when the Excel was applied (Source A and Source B); the join ("Jod") and its "Aap dekhiye" list; "Chapter ke naam" switch; per section: AITS, Chapter-wise, High chance, Student Choice / Misfire Mock (no switch: follows its source), 2027 Jan Attempt, each with its source and its On / Off and who changed it last; class 11 / 12 per chapter (`ClassLevels.js`).

**NEET changes:** sections renamed; NEET chapters' class 11 / 12; level bands from `neet-ug.json` (copied from JEE until NEET data exists).

---

## 12. Final check

![Final check](screens/sa12_final_check.jpg)

`/super-admin/final-check` · `FinalCheck.js`, `final_check.py`

**What it is:** the owner's steps before `deploy`, in order. The page only reads: nothing changes, no AI runs, no secret shows.

**On it:** "N / 10 ho gaye", "Dobara dekho"; each step with its state (Ho gaya, Dekhiye, Baaki), what the server holds now, and "Kholo" to its screen. JeeLive's steps: the Matched upload; the 4-level counts; "Level A vs B" issues; the AITS join; chapter names in AITS analysis; Level aur Tags switches; the TEST account; a TEST paper start to end (the app's part); the steps after each real JEE Main shift; publishing to students.

**NEET changes:** the same steps with NEET names; "after the real NEET paper" instead of "after each shift".

---

## 13. Guides

![Guides](screens/sa13_guides.jpg)

`/super-admin/guides` · `AdminGuides.js`, `guides.py`

**What it is:** the owner's articles. Published ones show on the website at `/guides`; on the next deploy they also go into the no-JavaScript HTML pages and `sitemap.xml`.

**On it:** published and draft counts; "Articles daalo" (files .md / .txt / .docx, many at once, or paste); "Save karte hi publish karo".

**NEET changes:** "NEET Guides".

---

## 14. Student reports

![Student reports](screens/sa14_reports.jpg)

`/super-admin/reports` · `ReportsPage.js`, `question_reports.py`

**What it is:** questions students marked as wrong. Scores change only when the owner corrects a key (a separate, authorised action; a report never changes a key or a mark).

**On it:** "Content health · report priorities"; tabs Open, Reviewing, Reviewed, All; reports grouped by paper version and source; how they're counted (distinct profiles first, repeats across retakes count once).

**NEET changes:** none.

---

## 15. Fix karne wale mock

![Mocks to fix](screens/sa15_fix.jpg)

`/super-admin/fix` · `FixList.js`, `FixMock.js`

**What it is:** mocks where some answers must be matched by eye against the source picture. No AI.

**On it:** tabs "Fix karna hai" and "Live ke liye taiyaar"; for each mock: exam › type, what needs checking ("8+ check karne hain"), the first problem ("Page 5: Q1: crop boundary crosses text or a diagram; adjust the hissa") and "Fix".

**NEET changes:** none (the problems are about cuts, not the exam).

---

## 16. Matched (the engine), twelve tabs

`/super-admin/matched?tab=<tab>` · `features/admin/matched/*`, `matched_*.py`, `bank_*.py`, `yaad_*.py`, `exam_cards.py`, `card_join.py`. The full record of how it works: JeeLive's `memory/hc900/MATCHED_ENGINE.md`.

The top of the Matched screen (above the tabs) shows the summary: the cards' four levels and the state of each step.

### Upload
![Matched › Upload](screens/sm01_matched_upload.jpg)

Source A workbook (tags), Source B workbook (tag cards), Engine Pack (.zip), Question Atlas PDF, Tag Cards PDF, each with its limit, the file kept ("Rakhi gayi") and "Nayi file"; **"Dry runs aur imports"**: each source's dry run (ready, waiting for paper, review, rejected; new, changed, same) and "Lagao" to apply.

### 50 Mocks
![Matched › 50 Mocks](screens/sm02_matched_mocks.jpg)

The bar (default 60 %): each mock needs its aim of pairs (45, at least 40); fewer lowers only that mock's bar by 10 (50, 40, 30, 20 %), never below 20; no pair's % ever changes. Each mock's card: pairs of 75, its state, its bar, the AI checks. "Excel report".

### Jaanch (check)
![Matched › Jaanch](screens/sm03_matched_review.jpg)

Every pair, highest % first; filters (mocks, shifts, subjects, % from-to, pairs, "Bina jodi wale real sawaal"); "60% se upar sab pass"; a removed ("Hatao") pair is never counted; "Khud jodo" (join by hand by AITS id; AI checks it once).

### Cards
![Matched › Cards](screens/sm04_matched_cards.jpg)

Every card: AITS id, subject, chapter · topic, difficulty, level, website state, AI state; filters and search; "Do Excel, alag chapter" (where the two workbooks disagree); "Sheet (CSV) utaaro".

### Real papers
![Matched › Real papers](screens/sm05_matched_papers.jpg)

The real papers of the year's attempt (arrive by themselves when a Master paper is made Live, Scheduled or Off); "2025 aur 2026 ke PYQ: hamara database"; **"Ek paper padho (trial)"**: AI reads one paper (question, options, solution, chapter), with its price shown first (about $0.12 and 20 seconds a question; about $9 and 30 minutes for 75); it stops itself after 3 bad answers in a row.

### Students tak (to students)
![Matched › Students tak](screens/sm06_matched_students.jpg)

Students see only what the owner publishes here: passed pairs, above the bar, and only AITS days whose result is out. "Wapas lo" hides; nothing is deleted. "Home ka card" (auto); shifts; **Matched mock** ("Mock banao": up to 75 questions, 25 a subject, each question once).

### Yaad (the whole database's cards)
![Matched › Yaad](screens/sm07_matched_yaad.jpg)

"Padhai chalao" (paid reading), "Taaza karo"; per section (AITS, PYQ, High Chance, Chapter-wise, Bloodline, Wing Fire, Mocks) cards read; today's AI calls; per shift min / max matches (38, 51) and Yaad's daily AI calls (600); **"Card ke khaane"** (the pack, `Card banao (bina paisa)`: fills cards with no AI), the table of empty fields per section, where tags / level / chapter come from; **"Database ki padhai · paisa lagta hai, sirf aapke kehne par"**: the reader model and price per card, the daily limit, **"100 ka namoona padho"** (the sample first). Below: the card list, edit and undo, the Excel round-trip, "Ek sawaal, do bhasha" joins.

### Poora database (whole database)
![Matched › Poora database](screens/sm08_matched_bank.jpg)

"Naya Matched students ko: Off / On karo": with Off nothing new reaches students by itself; the owner can still publish each shift. "Hataye hue dekho": every removed match and paper with its undo.

### January din (the real paper's day)
![Matched › January din](screens/sm09_matched_january.jpg)

Before the session: three things (Yaad fully read, Yaad running, PYQs in the database); then the four steps of each shift's day (upload the real paper, matching runs itself, five checks in Jaanch, publish in Students tak), each with "Kholo"; the real paper's live counts. It only reads; no AI and no switch runs from here.

### Exams
![Matched › Exams](screens/sm10_matched_exams.jpg)

Each exam's own pack and own database ("an exam's question never meets another exam's"): subjects, question kinds, shifts, sections, level bands, card fields (10 tags, 21 scores), chapters; its own cards, the website's tests counted; "Card banao" (no AI, no money). **NEET UG is already here:** pack v1, Physics · Chemistry · Botany · Zoology, MCQ, single shift, 82 chapters (Physics 29, Chemistry 21, Botany 17, Zoology 15). Its reading is paused until the owner starts it.

### Issues
![Matched › Issues](screens/sm11_matched_issues.jpg)

Every open issue (for example "Printed book mein do options aadhe kate hain"), its kind and state, a note, and "Sahi hai", "Vivaad", "Theek ho gaya".

### Settings
![Matched › Settings](screens/sm12_matched_settings.jpg)

"Har mock mein kitne match": Bar (%), Aim per mock, minimum, Matched's own daily AI calls (separate from students' AI); switches "AI apne aap padhe", "Kam wale mock ki extra jaanch" (paid), "Doosra AI checker (Claude)" (paid; two companies' models must agree, or it goes to Issues); the AI's state and "AI chalao".

**NEET changes for Matched:**
- "January din" → the NEET paper's day (one paper, no shifts).
- 50 Mocks → the NEET series' mocks; per-mock aim with 180 questions (OWNER DECIDES the aim: JEE's 45 of 75 is 60 %; the same 60 % of 180 is 108).
- Students tak: Matched mock up to 180 questions, 45 a subject.
- Real papers: the NEET paper (memory-based first, NTA's later) instead of shift papers.
- The packs: NEET UG becomes the main exam; JEE Main and BITSAT are not seeded.

---

## 17. Screens not pictured here (open them in the code)

| Screen | Where | What |
|---|---|---|
| PDF Engine upload, pages and cuts | Master › type › "Upload PDF"; `features/StudioImport.js`, `features/ChapterBookStudio.js`, `features/BookPublishing.js`, `components/studio/*`, `book_*.py` | Upload in 6 MB parts; each page; each cut with its reason; "Picture badlo" |
| Chapter split | `master/ChapterSplit.js` | Split a chapter-wise PDF into chapters, rename, subjects, starts |
| Write a mock | `master/WriteEditor.js`, `written.py` | Questions one by one or a pasted paper split into questions |
| Draft preview | `draft_preview.py` | Take a Draft like a student |
| Series admin | Master › exam › All India Test Series; `series_admin.py` | Days, dates, open and last start times, the Home banner |
| Storage | the badge; `storage_health.py`, `storage_move.py` | Where pictures go, stuck moves, the move to Supabase |
| Machine and integrity | `machine.py`, `integrity.py` | Failed work, stuck uploads, counts-only checks and safe repairs |
| Removed matches | Matched › Poora database › "Hataye hue dekho"; `BankRemoved.js` | Every removed match and paper, with undo |

---

## 18. The parity table (tick at G7 and G8)

Each line: the NeetLive screen exists, has every control in this page, shows the same states, its switches start where JeeLive's start, its test passes, and a NeetLive picture is beside JeeLive's.

| # | Screen | Exists | Controls | States | Switches start Off | Test | Picture |
|---|---|---|---|---|---|---|---|
| 1 | Master home | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 2 | Exam › mock types | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 3 | Exam › type › mocks | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 4 | Library | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 5 | Students | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 6 | Team | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 7 | Student Choice | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 8 | High chance | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 9 | Solution button | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 10 | Score 200 (NEET name) | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 11 | Level aur Tags | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 12 | Final check | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 13 | Guides | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 14 | Student reports | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 15 | Fix karne wale mock | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 16 | Matched › Upload | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 17 | Matched › 50 Mocks | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 18 | Matched › Jaanch | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 19 | Matched › Cards | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 20 | Matched › Real papers | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 21 | Matched › Students tak | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 22 | Matched › Yaad | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 23 | Matched › Poora database | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 24 | Matched › January din (NEET day) | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 25 | Matched › Exams | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 26 | Matched › Issues | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 27 | Matched › Settings | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 28 | PDF Engine upload, pages, cuts | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 29 | Chapter split | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 30 | Write a mock | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 31 | Draft preview | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 32 | Series admin | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 33 | Storage badge and moves | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 34 | Machine and integrity | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
| 35 | Removed matches | ☐ | ☐ | ☐ | n/a | ☐ | ☐ |
