# 04. The student side: website and phone, screen by screen

Students reach NeetLive on the website (340 px phones to laptops) and in the Android app. The app shows the same papers, attempts and results through the same API (09). This page shows each JeeLive student screen and what changes for NEET.

**About the pictures:** JeeLive's preview on 9 Dec 2026, a disposable copy of the preview's content, signed in as a TEST student (the greeting says "test"). Laptop pictures are 1440 × 900; phone pictures are 390 × 844. Some sections are empty because the TEST student has no history.

---

## 1. On the phone (390 px)

| Landing | Home | All India series | Exam hub | Rank |
|---|---|---|---|---|
| ![](screens/ph01_landing.jpg) | ![](screens/ph02_home.jpg) | ![](screens/ph03_aits_hub.jpg) | ![](screens/ph04_exam_hub.jpg) | ![](screens/ph05_rank.jpg) |

Most students are on phones. **Every gate's walk is at 340 px and 390 px first**, then laptop. Nothing may scroll sideways, every tap target is at least 44 px (`--touch-target`), and the sticky header never covers content.

---

## 2. The way in

### Landing (signed out)
![Landing](screens/st01_landing.jpg)

`/` · `features/Landing.js`, `features/SeoPage.js`, `seo/*`

The header (logo, Log in, Start free); the series hero ("All India Series · Live now · Day 1 · 50 daily full mocks", the day count, questions, minutes, marking, "Start today's mock"); "Free JEE Main mock tests. Your next big step." and the sections below.

**NEET:** "All India NEET Test Series", "180 questions · 180 minutes · +4 / -1", "Free NEET mock tests." The copy is the owner's (OWNER DECIDES the words; the layout stays).

### Sign-up, sign-in, PIN
Phone + 4-digit PIN (`features/Auth.js`, `components/ChangePin.js`, `phone.py`); the sign-in pop-up when a signed-out visitor presses Start (`components/home/SignInPop.js`); forgot PIN; delete account (`features/DeleteAccount.js`). No email, no OTP. **NEET:** unchanged.

### Guides (public)
![Guides](screens/st08_guides.jpg)

`/guides` · the owner's articles, also served as no-JavaScript HTML for search engines. **NEET:** "NEET Guides".

---

## 3. Home

![Home](screens/st10_home.jpg)

`/home` · `features/Home.js`, `components/home/*`

"good morning, test." and "one focused step today."; **All India Series** card (live day, 50 daily full mocks, 75 questions, 180 minutes, +4 / -1, "9 Dec – 27 Jan · one mock a day", "100% Astra", "Start today's mock"); then practice cards (High Chance, Score 200, Student Choice, Matched when published, Rapid Fire when its switch is On).

**Start on Home opens the series page first** (`/series/all-india-jee`), and the mock starts from the pop-up there (changed 9 Dec 2026, app and website the same).

**NEET:** the NEET series card (180 questions); the NEET products' names.

---

## 4. The exam hub and its sections

### Exam hub
![Exam hub](screens/st03_exam_hub.jpg)

`/exams/jee-main` · `features/JeeMainHub.js`, `features/ExamHub.js`, `features/ExamSection.js`, `jee-hub.css`

The exam's page: the High chance banner ("questions based on highly repetitive concepts"), the sections (Mock Tests, Chapter-wise, PYQ Papers, All India series, the year's real paper), Score 200, Student Choice.

**NEET:** `/exams/neet-ug`. There is only one exam, so `/exams` (the exam list) goes straight to NEET UG.

### Mock Tests
![Mock Tests](screens/st04_mocks.jpg)

The type's mocks, filters, each mock's card with its state (new, started, done) and score.

### Chapter-wise
![Chapter-wise](screens/st05_chapters.jpg)

"Choose a subject", then the chapters, then the chapter's tests. **NEET:** 4 subjects, NEET chapters, the NEET minutes per question.

### PYQ Papers
![PYQ Papers](screens/st06_pyq.jpg)

"Real papers. Your next attempt." Year filters; each paper (JEE: date and shift). **NEET:** one paper a year: "NEET UG 2025", "NEET UG 2024", ...

### The year's real paper
![2027 Jan Attempt](screens/st23_jan_2027.jpg)

`/exams/jee-main/jan-2027` · "2027 JEE Main · Jan Attempt": the real papers shift by shift as they arrive. **NEET:** "NEET 2027 paper", one paper after the exam day.

---

## 5. Taking a paper

### Instructions
![Instructions](screens/st30_test_instructions.jpg)

`/sets/<id>` · `features/SetDetail.js`

Breadcrumb back; the paper's kind ("JEE Main · Independent practice"); title; "Save for later"; questions, minutes, maximum marks; marking (+4 correct, -1 incorrect, 0 unanswered); "How it works" (press Start test; read 6 quick rules for 60 seconds while the whole paper loads; press Begin now, or wait: the clock starts only then); **Start test** (`set-preflight-start-button`).

### Get ready
![Get ready](screens/st31_get_ready.jpg)

The countdown screen (`get-ready-screen`): the rules, the paper loading with its percent (`get-ready-load-percent`), "Begin now" (`get-ready-begin`). The clock starts only when the student begins.

### The player
![The player](screens/st32_player.jpg)

`features/Player.js`

- Top bar: the paper's name, "Original source pages", the timer.
- "Leave test", "All responses saved", "3 / 30 saved answers".
- Question palette with the legend: Not visited, Visited · blank, Answered, For review, Answered + review, Pending save; **Review & submit**.
- The question and its four options (pictures from the PDF cut, or text), "Clear response", "Report as wrong", "Add confidence (optional)", Previous / Next.
- Keyboard: arrows move, A to D answer, M marks for review.
- "Free navigation · original order preserved · skipped questions receive 0 marks."

**NEET:** 180 questions in four subject parts (the palette grouped by subject, so a phone scrolls one part at a time); every question MCQ, so the numerical answer box never shows. **Prove on 340 px** that the 180-question palette fits and stays usable.

### Result
![Result](screens/st33_results.jpg)

`features/Results.js`

Back; "JEE Main · Completed practice"; title; **"Your submitted answers are sealed. Review notes won't change your score."**; "Revise in Rapid Fire"; the score card (score / maximum, the percent, "not a percentile", the marking line); Correct, Incorrect, Skipped with their notes; tabs **Analysis, Progress, Confidence, Rank, Solutions**; "Aapka Analysis taiyaar hai" with "Analysis dekho"; the **submission receipt** (id, time, "Submitted by you", content version). Grading can be pending for a moment (`results-grading-pending`).

![Result, full page](screens/st34_results_full.jpg)

**NEET:** score out of 720; the subject split in four; Rank tab = NEET rank tools when the app server has them.

### Analysis, solutions, report
- Analysis by subject and chapter, accuracy and time, class average and topper, weak spots, the three next steps (`analysis_*.py`, `components/analysis/*`).
- Solutions: the owner's own solution first ("Sirf mera hal dikhao"), then saved ones.
- The A4 PDF report and the share picture (`analysis_pdf.py`).
- Misfire (every wrong or skipped question) and the Misfire Mock; Compare with a friend.

---

## 6. The All India series

### Series hub
![Series hub](screens/st11_aits_hub.jpg)

`/series/all-india-jee` · `features/SeriesPage.js`, `components/series/*`

"50 days · full syllabus"; "All India Series"; "100% Astra · Score 200+ · Created by Astra"; the streak card (days done of 50, current streak, best, skipped, milestones 7d, 15d, 30d, 45d, 50d), **Today's marks: Start** and **Analysis**; "Today": "Live 12:01 AM – 11:59 PM IST", "Aaj ka paper ready hai"; the day cards (Day 1 · Live today · Mock 1 · 75 Q · 180 min · +4 / -1); the start pop-up (StartSheet); the leaderboard, rank journey, insights, share.

### Series analysis
![Series analysis](screens/st12_aits_analysis.jpg)

`/series/all-india-jee/analysis`: subject trends, accuracy and time across days, class average and topper per day (empty here: the TEST student has no attempt).

**NEET:** `/series/all-india-neet`; "All India NEET Test Series"; 180 Q; the owner's days and dates.

---

## 7. Practice products

| Screen | Picture | What | NEET |
|---|---|---|---|
| High Chance | ![](screens/st14_high_chance.jpg) | the subject boxes that the owner opened; build a mock; coverage | 4 subjects |
| Score 200 | ![](screens/st15_score200.jpg) | the series (Bloodline, Wing Fire), their mocks, the fresh paper | NEET product name (OWNER DECIDES) |
| Matched | ![](screens/st16_matched.jpg) | which real-paper questions the student had practised | the NEET paper |
| Student Choice | ![](screens/st20_choice.jpg) | "Apna paper, apni marzi": choose chapters and questions; result, analysis and solutions like any paper | 4 subjects, up to 180 questions |
| Competitions | ![](screens/st22_competitions.jpg) | "One paper. A shared challenge." | same |

---

## 8. Rank, Mission, My Tests

### Rank
![Rank](screens/st13_rank.jpg)

`/rank` · from the app server (09 §2). JeeLive: "Rank & college predictor" (JoSAA, CSAB, JAC Delhi, BITSAT, COMEDK, JEE Advanced, WBJEE, 2026 cut-offs); "Add details"; Rank predictor, Cut off, Target marks, College predictor, College compare, Dream college, JEE Adv · WBJEE.

**NEET:** "NEET rank & college predictor": marks → All India Rank; MCC (All India Quota) and state counselling; MBBS, BDS, AYUSH; Dream college. Built by the app team from official data only.

### Mission
![Mission](screens/st17_mission.jpg)

`/mission` · "Ek share, kisi ki free taiyari": the owner's story card, "Please share karo" (WhatsApp, other apps), "Poori baat" (100% free, PYQ DNA, target, Rapid Fire, Rank + College predictor, more coming). The share link is the student's own.

**NEET:** the owner's NEET story and points (OWNER DECIDES the words).

### My Tests
![My Tests](screens/st18_my_tests.jpg)

`/my-tests`: saved papers, history, filters by kind, Saved drafts.

---

## 9. The student-side checklist (tick at G5 to G7)

| # | Screen | 340 px | 390 px | Laptop | Dark | No JEE word |
|---|---|---|---|---|---|---|
| 1 | Landing | ☐ | ☐ | ☐ | ☐ | ☐ |
| 2 | Sign-up / sign-in / PIN / delete | ☐ | ☐ | ☐ | ☐ | ☐ |
| 3 | Home | ☐ | ☐ | ☐ | ☐ | ☐ |
| 4 | NEET UG hub | ☐ | ☐ | ☐ | ☐ | ☐ |
| 5 | Mock Tests | ☐ | ☐ | ☐ | ☐ | ☐ |
| 6 | Chapter-wise | ☐ | ☐ | ☐ | ☐ | ☐ |
| 7 | PYQ Papers | ☐ | ☐ | ☐ | ☐ | ☐ |
| 8 | NEET 2027 paper | ☐ | ☐ | ☐ | ☐ | ☐ |
| 9 | Instructions, get ready | ☐ | ☐ | ☐ | ☐ | ☐ |
| 10 | Player (180 questions) | ☐ | ☐ | ☐ | ☐ | ☐ |
| 11 | Result | ☐ | ☐ | ☐ | ☐ | ☐ |
| 12 | Analysis, solutions, PDF, share | ☐ | ☐ | ☐ | ☐ | ☐ |
| 13 | Misfire, Misfire Mock, Compare | ☐ | ☐ | ☐ | ☐ | ☐ |
| 14 | Series hub, start pop-up, leaderboard | ☐ | ☐ | ☐ | ☐ | ☐ |
| 15 | Series analysis | ☐ | ☐ | ☐ | ☐ | ☐ |
| 16 | High Chance | ☐ | ☐ | ☐ | ☐ | ☐ |
| 17 | Score 200 (NEET name) | ☐ | ☐ | ☐ | ☐ | ☐ |
| 18 | Matched | ☐ | ☐ | ☐ | ☐ | ☐ |
| 19 | Student Choice | ☐ | ☐ | ☐ | ☐ | ☐ |
| 20 | Competitions | ☐ | ☐ | ☐ | ☐ | ☐ |
| 21 | Rank | ☐ | ☐ | ☐ | ☐ | ☐ |
| 22 | Mission | ☐ | ☐ | ☐ | ☐ | ☐ |
| 23 | My Tests, Saved drafts | ☐ | ☐ | ☐ | ☐ | ☐ |
| 24 | Profile | ☐ | ☐ | ☐ | ☐ | ☐ |
| 25 | Guides, Contact, Privacy, Accessibility | ☐ | ☐ | ☐ | ☐ | ☐ |
