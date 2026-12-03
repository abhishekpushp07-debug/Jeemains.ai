# 01 · Platform map: every JEELIVE pocket and its NEET action

Legend: **KEEP** = works for NEET as it is (only words / colours) · **CHANGE** = same machine, NEET rules or data ·
**REMOVE** = JEE-only, hide for NEET · **NEW** = NEET needs something JEELIVE does not have.
Back end: `backend/tejas/<module>.py` (FastAPI, every route under `/api`). Front end: `frontend/src/...` (React 19 CRA + Shadcn).
Pictures of each page: `03_SCREENS.md`. Stack, auth and test rules: `/app/memory/PRD.md`, `/app/memory/skills/HERE.md`.

## A. Students' website

| Pocket | What it does today (JEE) | Routes | Back end | Front end | NEET action |
|---|---|---|---|---|---|
| Landing | Public front page: series card, "Your exam. Your next big step.", Log in / Start free | `/` | `live_series` (schedule) | `features/Landing.js` | KEEP (NEET words) |
| Sign up / Log in / Forgot PIN / Owner login | Phone number + 4-6 digit PIN accounts; owner and staff sign in at `/owner-login` | `/signup` `/login` `/forgot-pin` `/owner-login` | `auth`, `phone`, `staff_credentials`, `admission` | `features/Auth.js`, `lib/auth.js` | KEEP. Separate database = separate accounts |
| Home | Greeting, All India series card, Practice grid (PYQ, Score 200, 2027, Choice + owner's exams), Misfire / Choice cards, For you, Dream college | `/home` | `structure`, `live_series`, `misfire`, `choice`, `dreams`, `app_connect` | `features/Home.js`, `components/home/*` | CHANGE (NEET grid: PYQ NEET, chapter-wise PCB, series, Choice) |
| All India series (AITS) | 50 daily full mocks (75 Q, 180 min, +4/-1), one a day 9 Dec → 27 Jan; tabs Live & schedule / Practice archive / My results / My analytics / Solutions; leaderboard; streak | `/series/all-india-jee` (+`?tab=`), `/series/:seriesId` | `live_series`, `series_admin` (any exam), `series_board`, `series_streak`, `series_insights`, `live_window` | `features/LiveSeries.js`, `SeriesPage.js`, `components/series/*` | CHANGE: a NEET series (180 Q, 180 min, PCB); `series_admin` already supports "any exam" |
| Series analysis | One attempted day or the whole series: overview, performance, score potential, compare | `/series/all-india-jee/analysis`, `.../analysis/:attemptId` | `analysis_api`, `analysis_build`, `analysis_rules`, `analysis_pdf`, `class_stats` | `features/SeriesAnalysis.js` | CHANGE: subjects PCB, 720 marks |
| Exams | Old list page; today `/exams` only opens Home (or `/exams/<slug>` when `?exam=` names one). Exams are chosen from Home's Practice grid | `/exams` | `structure` | `features/Exams.js` | KEEP (redirect) |
| Exam hub + sections | One exam: its sections (PYQ, mocks, chapter-wise, results), High Chance strip | `/exams/:examSlug`, `/mocks`, `/chapters`, `/results`, `/:sectionSlug` | `structure`, `catalog`, `exam_navigation`, `chapter_time` (JEE ratio P 2.4 / C 1.6 / M 3.2 min a question) | `features/ExamHub.js`, `ExamSection.js` | CHANGE: NEET time ratio, Biology |
| PYQ | JEE Main previous papers by year, Start / Resume / Result | `/exams/jee-main/pyq` | `pyq`, `pyq_import` | `features/PyqCatalogue.js` | CHANGE: NEET PYQ (one paper a year, 2013→) |
| 2027 Jan Attempt | The real JEE Main 2027 Jan shift papers (memory-based or NTA) | `/exams/jee-main/jan-2027` | `attempt_papers`, `shift_papers` | `features/AttemptPapers.js` | CHANGE → "NEET 2027 paper" (one paper, no shifts) or REMOVE |
| Paper page + Player | Before-start rules, get-ready screen, the timed player (options, mark for review, palette, numerical box, autosave, submit) | `/sets/:id`, `/attempts/:id` | `attempts`, `answers`, `timeline`, `scoring`, `media`, `packs`, `papers` | `features/SetDetail.js`, `Player.js`, `components/player/*` | CHANGE: MCQ only (no numerical box), Biology section, 180 Q navigation |
| Results + solutions | Score, rank in class, per-question review, solutions, performance, compare | `/results/:id` | `attempts`, `class_stats`, `analysis_*`, `mock_solutions`, `ai_solutions`, `question_reports` | `features/Results.js`, `components/results/*` | CHANGE: subjects, 720 |
| My Tests (profile) | In progress / Completed / Saved / Progress tabs, PIN change, invite friends, privacy | `/profile` (`/my-tests` redirects) | `my_tests`, `learning_progress`, `me_prefs`, `names` | `features/Profile.js` | KEEP |
| Saved drafts | Papers saved for later | `/saved-drafts` | `my_tests` | `features/SavedDrafts.js` | KEEP |
| Rank & college predictor | JoSAA, CSAB, JAC Delhi, BITSAT, COMEDK, JEE Advanced, WBJEE tools (marks → rank → colleges), Dream college | `/rank` (`?tool=`) | `app_connect` (the app server), `rank_details`, `bitsat_branches`, `historical_rank`, `dreams` | `features/Rank.js`, `components/rank/*` | **NEW for NEET**: MCC AIQ + state quota, MBBS/BDS colleges; JEE tools REMOVE |
| Mission | Daily goal / streak, invite friends from contacts | `/mission` | `app_connect`, `contacts`, `series_streak` | `features/Mission.js` | KEEP |
| Misfire | Every wrong / left question in one list (by subject, chapter), "Samajh gaya", chapter report, Misfire Mock | `/misfire` | `misfire`, `misfire_mock` | `features/Misfire.js`, `components/misfire/*` | CHANGE: subject list PCB |
| Student Choice | Student builds a paper from live chapter-wise questions (pick / random / shuffle doors) | `/choice` | `choice`, `choice_shuffle` | `features/StudentChoice.js`, `components/choice/*` | CHANGE: PCB, NEET chapters |
| High Chance | Owner's ~100 questions a subject on the most repeated concepts; chapter-wise and mock-wise | `/high-chance` | `high_chance` | `features/HighChance.js`, `components/highchance/*` | CHANGE: PCB banks |
| Score 200 | Bloodline (Push to 160) + Wing Fire (Fly to 200): 24 original mocks each, 1,800-question JEE banks, "Make my paper" weightage mocks | `/score-200`, `/score-200/:series` | `t200_*` | `features/score200/*` | CHANGE only if the owner has NEET banks (else REMOVE) |
| Matched | Which AITS questions matched the real 2027 Jan shift papers (pairs with %) | `/matched`, `/matched/:sid` | `matched_*` | `features/Matched.js` | REMOVE for NEET year 1 (built on JEE shifts); maybe later "matched NEET 2027" |
| Aage ke AITS (test pass) | Owner's test phone opens future series days as private TEST copies | `/test-pass` | `test_pass`, `test_accounts` | `features/TestPass.js` | KEEP |
| Competitions | Scheduled shared challenges with a cohort (older; the list page is pictured, a competition's own page is not, no sample data) | `/competitions/*` | `competitions`, `cohorts` | `features/Competitions.js` | KEEP (optional) |
| Rapid Fire / QUIZ | Bottom-bar button and header mark that open the Play Store app | (Play Store link) | none | `components/BottomTabs.js` | CHANGE: NEET app's Play Store id |
| App-first (Android) | Owner switch: signed-out Android sees a Home glimpse; inner taps open Play Store; iPhone Rapid Fire says "abhi sirf Android par" | all | `app_first` | `components/AppFirst.js`, `lib/appFirst.js` | KEEP (NEET app id) |
| Privacy / Delete account / Accessibility | Store-required pages; account delete | `/privacy`, `/delete-account`, `/accessibility` | `account_delete` | `features/Info.js`, `DeleteAccount.js` | KEEP (NEET name) |
| Section preview link | Owner shares a private preview of a section | `/preview/s/:token` | `draft_preview` | `features/SectionPreview.js` | KEEP |

## B. Super Admin (owner and staff; `/super-admin/*`, `/studio/chapter-books/:id`, `/studio/imports/:id`)

| Pocket | What it does | Route | Back end | NEET action |
|---|---|---|---|---|
| Master (home) | Exams › types › mocks with five states (Draft, Live, Scheduled, Off, Library); storage badge; App-first switch | `/super-admin` | `master`, `structure`, `storage_health`, `app_first` | KEEP |
| Upload machine (PDF Engine 2.0) | Upload a PDF (mock-wise or chapter-wise) → read → cut every question into pictures (question + 4 options) → Draft → Fix list → Live | `/super-admin/exam/:slug/:sid`, `/super-admin/upload?book=` | `book_imports`, `book_reader`, `book_cutter`, `book_cuts`, `book_worker`, `book_publish`, `chapter_reader`, `chapter_split`, `jee_chapter_parser`, `smart_*`, `sandbox` | CHANGE: subject detection (Biology / Botany / Zoology), NEET chapter list, MCQ-only answer keys |
| Write a mock | Type a question or paste a whole paper | `/super-admin/write/:id` | `written` | KEEP |
| Fix list | Every cut problem to fix, per mock and question; "Picture badlo" | `/super-admin/fix`, `/fix/:bookId/:mockId` | `book_replace`, `picture_hold`, `picture_proof` | KEEP |
| Library | Tests taken away from students, restorable | `/super-admin/library` | `library` | KEEP |
| Reports | Question reports from students | `/super-admin/reports` | `question_reports`, `reports` | KEEP |
| Students / Team | Student accounts, test accounts, Aage ke AITS pass; staff | `/super-admin/students`, `/team` | `students`, `test_accounts`, `test_pass`, `staff_credentials` | KEEP |
| Student Choice settings | Doors on/off, limits | `/super-admin/choice` | `choice` | KEEP |
| High Chance admin | Private uploads through the main machine, "List mein jodo" | `/super-admin/high-chance` | `high_chance`, `book_imports` | CHANGE (PCB) |
| Matched admin | Workbooks, AI reading, review, publish | `/super-admin/matched` | `matched_*` | REMOVE for NEET year 1 |
| Level aur Tags | Where a question's level and tags come from | `/super-admin/levels` | `levels`, `question_tags`, `class_levels` | CHANGE: NEET tag lists |
| Final check | Owner's steps before deploy | `/super-admin/final-check` | `final_check` | KEEP |
| Score 200 admin | Upload banks, dry run, Lagao, crop pass, recipes, Live (bulk) | `/super-admin/score-200` | `t200_*` | CHANGE / REMOVE (as above) |
| Studio | Chapter books and imports (older tools). `/studio`, `/studio/:id`, `/book-series` are old addresses that open Super Admin / Home; the live pages are `/studio/chapter-books/:id` and `/studio/imports/:id` (opened from High Chance admin and paper uploads) | `/studio/chapter-books/:id`, `/studio/imports/:id` | `chapter_books`, `imports`, `mock_books` (BITSAT) | KEEP chapter books and imports; REMOVE BITSAT mock books |

## C. Things that are JEE by name in code (grep these first)
`rg -n "JEE Main|jee-main|Mathematics|Maths|JoSAA|BITSAT|COMEDK|WBJEE|JEE Advanced" backend/tejas frontend/src` → about 120 files.
The heaviest: `bitsat_branches.py`, `chapter_reader.py`, `book_reader.py`, `request_contracts.py`, `structure.py`, `imports.py`,
`high_chance.py`, `choice.py`, `chapter_time.py`, `jee_chapter_parser.py`, `jee_transfer.py`, `lib/exams.js`, `lib/choice.js`,
`components/choice/ChoiceStart.js`. Change them pocket by pocket, never with a global replace.
