# 02. The machine map: how JeeLive works

Read this once end to end. After that, use it as the index: every part names the modules that hold it. Each module's own first lines explain it; appendix A2 lists all 215 backend modules, A5 every screen file.

## 1. The shape

```
 Students (browser, 340 px to desktop)        Owner and staff (Super Admin, /super-admin)
          |                                                |
          v                                                v
 React app (frontend/, CRA + CRACO, port 3000) --- every call to /api/... ---+
                                                                             v
                     FastAPI (backend/server.py + backend/tejas/*.py, port 8001)
                     | route contracts | JSON limits | rate limits | sessions |
          +----------+-----------+------------+-------------+--------------+
          v          v           v            v             v              v
       MongoDB    Supabase     Upstash      Emergent      App server     Crons
       (all data) (pictures,   Redis        LLM key       (Rank, Dream,  (.emergent/
                  PDFs, files) (public      (AI, only on  Mission counts,crons.yml)
                               cache)       owner press)  Rapid Fire)
```

- **One backend, one frontend, one database.** Everything an exam needs is data in MongoDB. The exam's subjects, sections, marking, series dates, the mock lists and the switches are all records, not code.
- **One rule: everything under `/api`.** The ingress sends `/api/...` to port 8001 and everything else to the React app.
- **Configuration only from the environment** (`backend/.env`, `frontend/.env`, the platform's secrets). The names are in 08_SAFETY.md.

## 2. The ten subsystems

### 2.1 Identity and access
- **Students:** phone number + 4-digit PIN. Phone-only sessions, PIN reset, delete account (Play Store rule), display name (never the phone).
  - Modules: `phone.py`, `auth.py`, `account_delete.py`, `names.py`, `me_prefs.py`, `rank_details.py`.
- **Staff:** email + password at `/owner-login`, with roles (owner, team).
  - Modules: `auth.py`, `staff_credentials.py`, `students.py`, `test_accounts.py`, `qa_cleanup.py`.
- **Every route** has a contract row in `route_contracts.py` (who may call it, its tier, its body limit, its idempotency); `request_contracts.py` holds the allow-listed JSON models. **The server refuses to start if a route has no contract.** This is a gate you will meet on every new route.

### 2.2 The exam structure ("Master")
- `structure.py`: exam › section › test placement.
  - `BUILTIN` seeds the built-in exams (today JEE Main, BITSAT, COMEDK) with their subjects and section kinds (`pyq`, `mocks`, `chapters`, `aits`).
  - `EXAM_RULES` holds minutes and marking per exam (`'JEE Main': (180, 4, -1)`).
  - **This is the first place NEET UG is born** (05_JEE_TO_NEET.md §1).
- `master.py`: exam › mock type › mock, with five states (Draft, Live, Scheduled, Off, Library).
- `written.py`: a mock written by hand, one question at a time or a pasted paper split into questions.
- `library.py`: tests taken away from students, every old score kept.
- `live_window.py`: a live exam's starts stay open 15 minutes; every starter keeps the full time.
- Screens: `features/admin/master/*`, `features/admin/AdminLibrary.js`.

### 2.3 Content in: PDF Engine 2.0 (the owner uploads everything)
1. The owner uploads a PDF (book of mocks, chapter-wise book, PYQ, High Chance list, Score 200 bank) in 6 MB sha-checked parts.
2. The original is kept privately in Supabase.
3. `book_reader.py` / `chapter_reader.py` find questions, using only where text sits on the page.
4. `book_cutter.py` cuts each into five pictures: question, A, B, C, D. **No AI and no guessing:** a cut that fails a check is held with its reason.
5. The cut becomes a **Draft** mock. `draft_preview.py` lets the owner take it like a student.
6. Publishing (`book_publish.py`) builds the paper.
7. `picture_proof.py` / `picture_hold.py` prove every picture exists in storage before students can see it.
- **Fixing:** "Picture badlo" (`book_replace.py`) replaces one picture by a crop of a new upload; "Fix" lists (`features/admin/master/FixList.js`).
- **Security:** PDFs are opened only inside the sealed worker (`sandbox.py`, `pdf_organiser_worker.py`, `smart_pdf_worker.py`). The worker has no network, no files and no secrets.
- **Delete for good:** `book_delete.py` removes an upload that never reached students, including its folder in Supabase.
- **Guards:** stuck steps are let go (`step_guard.py`); jobs are durable (`jobs.py`); the 15-minute cron repairs gaps.

### 2.4 Taking a paper (the exam core)
- **Start:** `attempts.py`. Live window checked, the paper frozen for this attempt (`packs.py`: immutable private packs; students only get delivered-question allow-lists).
- **Answers:** `answers.py`. Atomic save with a durable receipt and an attempt sequence; survives reloads and lost networks.
- **Time record:** `timeline.py`. On-screen stretches, answer changes, mark toggles.
- **Submit and score:** `scoring.py`. One exact ledger, frozen. Corrections are new versions (`corrections.py`). Unknown policies fail closed.
- **Pictures:** `media.py`. Signed, cache-friendly parts, so a CDN serves the exam-start rush. `pictures.py` adds ETag / 304 / WebP for the app.
- **Screens:** `features/SetDetail.js` (instructions, start), `features/Player.js` (the player), `features/Results.js`.

### 2.5 After a paper: results, solutions, analysis
- **Analysis:** `analysis_build.py` / `analysis.py`. Pure: the same inputs always give the same analysis; no database, clock or AI inside.
  - `analysis_rules.py`: one rulebook for website, app and PDF.
  - `analysis_api.py`: one request opens the whole analysis.
  - `class_stats.py` (built in a background job): topper, top 10 %, average.
  - `cohorts.py`: anonymous peer statistics.
- **Report:** `analysis_pdf.py`, the A4 PDF report and the share image (no question text, no phone).
- **Solutions:** `mock_solutions.py` (saved solutions), `manual_solutions.py` (the owner's own), `one_solution.py` ("Sirf mera hal dikhao", Off at first), `ai_solutions.py` (versioned, never replace the ledger).
  - Student automatic AI solving is **paused** (the endpoint answers 410).
- **Revision:** `misfire.py` / `misfire_mock.py` (every wrong or skipped question; a private timed paper of them).
- **Social:** `question_reports.py` (a student reports a question), `reviews.py`, `Compare.js`.
- **Real-exam rank context:** `historical_rank.py` never invents a rank without real mappings.

### 2.6 The All India Test Series (AITS)
- `series_admin.py`: a series for **any exam**: one paper a day on its own dates and times. Today `all-india-jee-2026-27`, 50 days from 2026-12-09, open 00:01 to 23:59 IST, last start 20:59.
- `live_series.py`: the student side.
- `series_board.py`: the whole-series leaderboard.
- `series_streak.py`: the streak, `/my-days` and compare.
- `series_insights.py`: subject trend, accuracy and time, class average and topper per day.
- `test_pass.py`: test accounts take an upcoming day early as a private TEST copy.
- **Screens:**
  - `features/SeriesPage.js` (the hub),
  - `components/series/*`: StartSheet (start pop-up), RankTrend, SeriesShare, DayCards, JourneyCard, DayStrip, HubToday, TodayMarks, ScoreTrend, SeriesBoard, SeriesHeader,
  - `features/SeriesAnalysis.js`.
- **The path `/series/all-india-jee` is a constant** (`SERIES_PATH`). NEET gets its own (05 §4).

### 2.7 Practice engines
- **Student Choice:** `choice.py`, `choice_shuffle.py`. The student builds a paper from live chapter-wise questions; modes: chapters, random ("Random sawaal"), weightage, Misfire.
- **High Chance:** `high_chance.py` + `hc_*.py` (16 modules). The owner's ~300 most-repeated-concept questions per subject:
  - upload, label reading ("Machine se kaato", free) or AI page reading ("Poori PDF, AI se", paid on press),
  - tags sheet, Tag Bank, chapter cleaning, chapter gaps against the official syllabus (`hc_syllabus.py`),
  - chapter-wise switch with three states (Off / test account / all), coverage for the student.
- **Score 200** (JeeLive's series banks Bloodline and Wing Fire): `t200_*.py` (9 modules).
  - Bank upload, DNA join by Question ID, double cutting (`t200_machine.py` checks the reader), original mocks,
  - the student's own weightage paper (`t200_engine.py`, hard rules never relaxed).
- **Solution button during a paper:** `solution_rules.py` (rules only), `solution_live.py` (doors). JEE Main only today, never AITS.
- **Level aur Tags:** `levels.py`, `class_levels.py`, `question_tags.py`. Where a question's level comes from, class 11 / 12 per chapter.
- **Chapter time:** `chapter_time.py`, the minutes per question by subject (JEE: Physics 2.4, Chemistry 1.6, Maths 3.2).
- **One question, one record:** `question_records.py`, `question_link.py`, `question_versions.py`, `duplicates.py`. Where a question was printed, and the locks that prove two copies are one question.

### 2.8 Matched (the engine that matches real exam questions to the database)
**Purpose:** after a real exam paper, show students which questions they had already practised on the site.

- **Old engine (AITS only):** `matched_*.py`. The owner's tag workbooks, one card per AITS question, real papers in (`matched_intake.py`), AI reads each question once (`matched_ai.py`), pairs graded by the server, never by the AI (`matched_grade.py`), review table (`matched_review.py`), publish per shift (`matched_publish.py`).
- **New engine (whole database):**
  - `exam_pack.py` + `exam_packs/<exam>.json` hold every exam fact the engine needs. **`neet-ug.json` already exists**: Physics, Chemistry, Botany, Zoology; MCQ; 82 NCERT chapters.
  - Yaad cards: `yaad_*.py`, `card_*.py`. One card per question, across all sections.
  - Owner edits (`yaad_edit.py`), the card Excel (`yaad_sheet.py`), paid reading only on press (`yaad_padhai.py`; a 100-card sample first).
  - Matching (`bank_routes.py`, `bank_match.py`, `bank_pick.py`) and publication (`bank_api.py`, `bank_view.py`, `bank_removed.py`).
  - Other exams' own database (`exam_cards.py`), "Ek sawaal, do bhasha" joins (`card_join.py`).
- **Defaults:** Matched publication is Off by default. Student exposure needs the owner's switch.
- The full record is in the JeeLive memory: `memory/hc900/MATCHED_ENGINE.md`.

### 2.9 Growth and the outside world
- **Mission (invite friends):** `contacts.py`, `features/Mission.js`. The student's own link is `useShareLink`.
- **Rank, Dream College, Mission counts:** on the **app server**. `app_connect.py` with `JEELIVE_APP_API` + `APP_SERVER_KEY`; `dreams.py`.
- **Rapid Fire:** hosted by the app (`rapid_fire_link.py`: PKCE, one-use 60-second codes, allow-listed callbacks). Switch Off until the app side is live.
- **App-first on Android:** `app_first.py`. Owner switch, Off.
- **Search:**
  - `seo_pyq.py` (public PYQ pages),
  - `seo_indexnow.py` (hourly cron),
  - `guides.py` (Guides),
  - `seo_students.py` ("Search se students"),
  - `frontend/src/seo/*` (pages), `frontend/public` (robots, static meta).
- **Owner's numbers:** `ceo.py` / `ceo_signups.py` (CEO dashboard, key `CEO_DASHBOARD_KEY`), `jl_track.py` (JLive Command events, `JLIVE_TRACKING_SECRET_KEY`), `activity.py` (small usage log).

### 2.10 Operations
- **Storage:** `storage_health.py` (one record every server shares), `storage_move.py` (Emergent → Supabase, hash-checked), the storage badge in Super Admin.
- **Machine status:** `machine.py`. Integrity checks: `integrity.py` (counts only, safe repairs).
- **Final check:** `final_check.py`, the owner's steps before `deploy`.
- **Crons** (`.emergent/crons.yml`):
  - `tejas-maintenance` every 15 minutes (finish expired attempts, recover PDF jobs),
  - `seo-indexnow` hourly (live only).
  - Both check `WEBHOOK_CRON_SECRET`.
- **Cache:** `shared_cache.py` (public data only, Upstash Redis, falls back to MongoDB when Redis times out), `cache.py`, `papers.py` (per-process paper cache keyed by revision).
- **Budgets:** `runtime.py`, `http_limits.py`, `rate_limits.py`, `capacity.py` (arithmetic, not measured capacity).

## 3. The four flows to understand before changing anything

1. **Owner uploads → students see a paper.**
   - Studio / Super Admin upload (parts) → private original → job → sealed reading → cuts → Draft → preview → publish → picture proof → Live or Scheduled.
   - Where it lives: `book_*.py`, `master.py`, `picture_*.py`.
2. **Student takes a paper → result.**
   - Instructions → start (live window, pack frozen) → player (atomic saves, time record) → submit → frozen ledger → grading job → result → analysis job → analysis / PDF.
   - Where it lives: `attempts.py`, `answers.py`, `scoring.py`, `jobs.py`, `analysis_*.py`.
3. **A series day.**
   - Series config → the day's paper (Live within its window) → starts close 15 minutes after opening → results open at once for live attempts → rank joins at 23:59 IST → leaderboard, streak, insights.
   - Where it lives: `series_*.py`, `live_series.py`.
4. **Matched after a real exam.**
   - Real paper in → per question: code routes list ≤ 40 database cards → AI shortlist ≤ 15 → two independent AI checks → the server grades → owner review → publish (Off by default).
   - Where it lives: `bank_*.py`, `matched_*.py`.

## 4. Where the look lives

- **Tokens:**
  - `frontend/src/app-theme.css` (light: `:root.light`; dark: `html.dark`; featured dark cards: `.feature-dark`),
  - `frontend/src/index.css` (base shadcn HSL tokens, fonts Figtree / Roboto Mono, spacing, radius).
- **Screen sheets:** 44 more CSS files, one per area (`jee-hub.css`, `live-series.css`, `series-app.css`, `result-look.css`, `matched.css`, `master.css`, ...). Many hold hard-coded hex colours. 06_BRAND.md §5 tells how to move them all to tokens.
- **Components:** shadcn/ui in `frontend/src/components/ui/`; icons from `lucide-react`; toasts from `sonner`.
- **Every interactive element has a `data-testid`.** The browser walks depend on them; keep them when you restyle.

## 5. How JeeLive proves things (copy the habit)

- **Isolated suites:**
  - `backend/tests/*_iso*.py` build their own `tejas_isolated_*` database and never touch real data.
  - They run **one at a time** through a lock (`/root/p2/solo.sh` in JeeLive's machine; recreate it in NeetLive, see 08_SAFETY.md §4).
- **Browser walks:**
  - `backend/tests/ui_*.py` with `tests/runners/signin_ui.sh` start a disposable bridge server (`tests/signin_bridge.py`) with a TEST owner and TEST students,
  - they route the preview frontend's `/api` to it, at 340 / 390 / laptop.
- **Contract check:** a route without a contract stops the server at start.
- **Final check screen:** the owner's last look before `deploy`.
- Appendix A6 lists every suite with its first line.
