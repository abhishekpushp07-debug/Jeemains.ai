## 2026-12-09 (late night, 10 Dec IST): JLive Command feed PHASE 1 (website side) on the PREVIEW (not published)
- Contract jeelive.ceo.execution.v1 under /api/ceo/v1, same X-CEO-Key = CEO_DASHBOARD_KEY as the old CEO routes (the dashboard
  team's own ask, so no second key). New modules tejas/ceo_feed.py (key + access log + owner switch /api/admin/ceo-feed + health),
  ceo_aits.py (runs, day summary, participants 100/page, POST search by name/phone/rank), ceo_attempt.py (summary/chapters/review/
  analysis per part, official numbers from the frozen ledger), ceo_report.py (report-state/prepare/content: the student's own kept
  Analysis PDF, sha-256 fingerprints in tejas_report_files, current = handed out last; queue max 20, 2 made at once), ceo_people.py
  (registrations, POST search, daily India-time counts, contacts the student chose; deleting/deleted accounts show none),
  ceo_papers.py (kinds before the newest-N cap 1,000-10,000, as_of freeze, ties by id), ceo_practice.py (/practice all_match).
- Recording: signup_origin (phone.py) app only with APP_SERVER_KEY or a phone's okhttp/expo/dalvik client; a wrong app key = other;
  generic httpx no longer app. Start/submit source on attempts. Old /contacts and /students/{id} leave out removed contacts.
- ceo_key: the right key is never locked out; wrong keys 20 per 10 min per address then 429 (one log row per lock-out).
- Super Admin › Dashboard access (features/admin/DashboardAccess.js, dashboard-access.css): switch (asks first), key set/not set,
  last used, calls/refused 24 h, newest 100 log rows (address/time/answer only, 180 days).
- Handoff pack docs/jlive_command_feed/ (README, CONTRACT, MESSAGE_FOR_DASHBOARD, MESSAGE_FOR_APP, samples/samples.json from the
  isolated run with masked phones, JLive_Command_Feed_Handoff.pdf 7 pages, tools/make_pack.py).
- Tests: ceo_feed_iso 69/69, ceo_feed_adv_t1 47/47 (independent iteration_351, all its findings fixed), ui_dash_access1210 28/28
  (340 px + laptop), regressions one_account259 39/39 (check B changed to the new key-only rule), analysis_iso195 62/62,
  attempt_iso264 45/45, jl_adv_t1_243 passed.


## 2026-12-09 (night): Run Your Institute PHASE 2, pockets 1-6 on the PREVIEW (not published; switches "homework", "omr", "roles", "reports", "public", "workload" default Off)
- Pocket 1 homework uploads (inst_homework.py; frontend features/institute/homework/*): teacher gives homework to his batch, student
  sends photos/PDF (content-checked, big photos made lighter, 4 MB sha-256 parts, Drive space), teacher marks with a comment; Today line.
  Tests: institute_ph2_homework_iso 69/69, ui_institute_ph2_homework 30/30.
- Pocket 2 offline/OMR results + makeup tests (inst_offline.py, inst_makeup.py; frontend offline/*, work/makeupDialog.js, Makeup
  button in GivenDetail, parent "Offline tests" card). Excel/CSV marks sheet (Student ID; phone only for owners/managers), preview
  with Excel row numbers before saving, ranks in institute + batch, publish/hide; makeup = own start (same minutes) or later due
  time for students who have not started; can be removed. Tests: institute_ph2_offline_iso 51/51, ui_institute_ph2_offline 38/38.
- Testing agent iteration_348: no critical issues; fixed sheet subject-column prefix bug ("Physics" vs "Physics Lab"), .webp content
  check (also Drive: RIFF....WEBP), teacher phone lookup via sheet, stale makeup flag, cancel/6-month limits, homework photos only
  compressed above 2 MB with a white background, 340 px sheet preview. Tester suites ta_ph2_bridge_api 114/114, ta_ui_ph2_walk 20/20.
  Regressions: Work p8 76, Today p7 73, Parents 47 (all pass). Left: results_of reads one marks list per test (fine at 200 tests).
- Pocket 3 more staff roles (switch "roles", default Off): counsellor (students' side of People, parent codes, follow-ups for all
  batches, attendance summaries, timetable), front desk (students' side of People, parent codes, timetable), accounts (Fees, plus a
  read-only student list to open each student's fees). None see papers, Work, marks entry, Drive, staff, setup changes or settings;
  switch Off = no access for them (404, hidden from "my institutes"). inst_store OFFICE_ROLES/OFFICE/FEES/STUDENT_LIST; Today
  OfficeDay. Tests: institute_ph2_roles_iso 43/43, ui_institute_ph2_roles 30/30; all 15 earlier institute suites pass (995 checks).
- Pocket 4 reports and report cards (switch "reports", default Off; inst_reports.py + inst_reports_pdf.py; frontend reports/*,
  parent "Report card" card). Read-only. Batch report per student: attendance (that batch, period), DPPs/tests done/missed + average
  (makeups honoured, still-open not counted), published offline tests average, homework (if On), fees balance (owner/manager only);
  Excel; all cards of a batch in one PDF (max 150); one card PDF. Readers: owner/manager, counsellor (no fees), a teacher for the
  batches he teaches (his card copy covers only those), the student, a linked parent. Row card sends ?batch= so it matches the row.
  Periods: presets or own dates, end clipped to today, max 400 days. Tests: institute_ph2_reports_iso 57/57, ui_institute_ph2_reports 25/25.
- Testing agent iteration_349 (pockets 3+4): fixed receipt PDF ignoring the roles switch for accounts, card scope for teachers and
  ?batch=, "start date is after today" message, latest attempt counts, Reports batch list error state + archived batches, and a
  "Change role" menu for staff (teacher/manager/office roles). Tester suites ta_ph2_roles_reports_api 45/45, ta_ui_ph2_reports_walk
  30/30, ta_ui_ph2_office_walk 16/16; ui_institute_ph2_roles 33/33; fees 83/83.
- Pocket 5 public page and admission enquiries (switch "public", default Off; inst_public.py; frontend public/*, route
  /coaching/:slug without login, Enquiries tab, Today "New enquiries" tile). Owner/manager write the page (address, about,
  highlights, chosen courses, contact they type); published + Run Your Institute open to all + institute active, else 404.
  Enquiry form: name, mobile (+91), class, course, message; hidden bot field; limits 6/hour per visitor address, 2/day per phone,
  300/day per institute (counters in tejas_phone_limits, TTL). Desk (owner, manager, counsellor, front desk): status New/Called/
  Visited/Joined/Closed, note, call-again date, revision-checked; teachers/accounts 403. Tests: institute_ph2_public_iso 59/59,
  ui_institute_ph2_public 26/26 (visitor, owner editor, counsellor desk, teacher, 340 px, Android).
- Pocket 6 teacher workload + calendar export (switch "workload", default Off; inst_workload.py, inst_calendar.py; frontend
  workload/*, Workload tab, Calendar button on Timetable). Workload per teacher and period (future dates allowed): held classes,
  hours by subject/batch, ahead, took for others, covered by others, leave days, cancelled, left uncovered, attendance not marked;
  holiday-hidden classes left out; owner/manager all + Excel, a teacher only himself. Calendar: .ics download (signed in) or a
  private subscribe link /api/calendar/<secret>.ics (only its sha-256 kept; new link stops the old; Stop; dies with membership,
  institute, switch or roles switch); scope My classes (student: batches; staff: classes taught) or All classes (owner, manager,
  counsellor, front desk); -14..+90 days, UTC times, holidays all-day, cancelled marked. Tests: institute_ph2_workload_iso 38/38,
  ui_institute_ph2_workload 22/22. reports.period(future=True) for workload (reports unchanged, 57/57).
- Testing agent iteration_350 (pockets 5+6): no critical issues. Fixed: enquiry phone must be +91 6-9xxxxxxxxx and not a plain
  landline (India shares some landline/mobile ranges, e.g. 0744 240 5555, which can't be refused without a carrier lookup); feed
  follows the same "open to this person" rule as the section (test mode = test accounts only); feed answers HEAD; public page h2
  spacing; calendar dialog text follows the scope, counsellor/front desk start on All classes, Copy waits for the clipboard.
  ta_ph2_p56_adv_iso 59/59, ta_ui_ph2_p56_walk 6/6, public 59/59, workload 38/38 + 22/22; p4 54, p5 63, roles 43, parents 47.
- Pocket 7 (more question types: multiple-correct, paragraph, decimal) NOT built: plan says "when JeeLive's player supports
  them", and the player/scoring knows only single-correct MCQ and integer (command_contracts.py only names the others).





## 2026-12-09 (evening): Run Your Institute SECOND STAGE complete on the PREVIEW (7 pockets; not published; all switches default Off)
- Pocket 1 clean-PDF guide + sample. Pocket 2 JeeLive's question bank for coachings (Super Admin switch "bank", 50 papers/day; private
  copies, sources never changed). Pocket 3 Student-Choice-style mixed paper builder (pick/random, own + JeeLive questions). Pocket 4
  printable question paper / answer key / solutions (A4, switch "print"). Tests: institute_s2_bank_iso 99/99, ui_institute_s2_bank 42/42.
- Pocket 5 parent access (inst_parents.py; one-use 7-day codes, max 2 parents per child, own child only; switch "parents").
  Tests: institute_s2_parents_iso 47/47, ui_institute_s2_parents 19/19 (laptop, 340 px, Android).
- Pocket 6 follow-up queue (inst_followup.py; two absences in a row, <75% attendance over 30 days, missed work, falling scores, weak
  chapters; next action / review date / done with note; extra practice paper; cron "inst-followups" 22:00 IST in .emergent/crons.yml,
  WEBHOOK_CRON_SECRET; switch "followup"). Tests: institute_s2_followup_iso 61/61, ui_institute_s2_followup 23/23.
- Pocket 7 offline fees and receipts (inst_fees.py, inst_fees_pdf.py; frontend features/institute/fees/*, people/feesButton.js, Today
  fee line, parent Fees card; switch "fees"). Plans with instalments (batch or course), student copies with discount/scholarship + reason,
  payments cash/UPI/cheque/transfer/card (reference needed for UPI/cheque/transfer, date today..60 days back), oldest instalment first,
  receipts PREFIX/2026-27/0001 per institute per Indian financial year, same request = same receipt (also two taps at once), reversal with
  a reason (kept, number never reused; earlier-month reversals listed in this month's book), optional GST (inclusive or on top, CGST/SGST),
  counter book totals = money collected, dues overdue first, in-app reminders (once per 20 h; no SMS/WhatsApp, no online payment).
  Owners/managers only; teachers 403 and no Fees tab/button; receipt PDF only for staff, the student, a linked parent (others 404).
  A4 receipt PDF rendered and checked (fonts subset, 65 KB). Tests: institute_s2_fees_iso 83/83, ui_institute_s2_fees 41/41.
- Independent test iteration_347 (bridges only): fixed its findings (book totals with GST on top, spaces-only reversal reason, double-tap
  409, same-plan check in code, trimmed labels/names, 300 ACTIVE plans cap, unique per-plan test ids, pay date min 60 days back);
  its own fees suite re-run 130/130. Regressions after: parents 47, follow-ups 61, p7 73, p5 63. tests/institute_bridge.py now builds every
  institute index. Not tested: populated real-source bank (preview catalog empty), a real paid AI read, WebKit/real iPhone.



## 2026-12-09 (13:30 IST): NeetLive message for the JeeLive app agent (docs only; no app code changed)
- /app/docs/neetlive/11_APP_AGENT_ASK.md (+ NeetLive_App_Agent_Ask.pdf, 11 pages, rendered and checked): Part A context, B NEET facts,
  C the website doors JeeLive -> NeetLive (unchanged / exam-specific, answer changes, rules kept, what is Off at first), D1-D12 asks with a
  done check each (app guide, own app server, exact rank paths, /rf/access sign-in check, NEET rank + college data, Dream exam "neet" max 720,
  Mission share base, Rapid Fire decision, Android package/Play/assetlinks, shared key names, TEST phones, dates), E never, F reply shape, G 12 questions.
- Fixed in the guide: app-server key header is X-JL-Relay (website also accepts X-JeeLive-App-Key) + X-JeeLive-Student-IP; proxy and /rf/access
  explained in 09; dreams.py FULL/FULL_QUESTIONS/exam_of row added to 05; README lists 11; make_book.py builds the book (110 pages) + the message PDF.


## 2026-12-09 (later): NeetLive.ai build guide (docs only; no app code changed, nothing deployed)
- /app/docs/neetlive/: README (start here, the gates at a glance, the first message for the new agent), 01_RESULT (definition of done),
  02_MACHINE_MAP, 03_SUPER_ADMIN (27 screens with pictures + 35-line parity table), 04_STUDENT_SIDE (pictures, 25-line checklist),
  05_JEE_TO_NEET (NEET UG 2026 bulletin facts; dropped = bonus_all, multiple correct = multiple_accepted), 06_BRAND (owner's logo,
  baby pink / royal blue / orange / royal red, token-by-token replacements with contrast ratios), 07_GATES (G0-G12, proof per gate),
  08_SAFETY (config names and NeetLive values, no secret values), 09_APP_AND_SYNC, 10_KEEPING_IN_STEP (machine vs content, MACHINE/LOCAL log).
- Generated: appendix A1-A6 (tools/make_inventory.py), brand kit (tools/make_brand.py), NeetLive_Build_Guide.pdf / .html (tools/make_book.py, 98 pages, checked page by page).
- Pictures: tests/ui_neet_guide_shots1209.py through tests/runners/signin_ui.sh (disposable DB, preview content copied read-only, TEST owner +
  students, DB dropped after; TEST phone numbers blurred). Owner's 3 logo uploads made public (URLs in 06_BRAND.md).


## 2026-12-09: AITS hub start + Matched Phase 2 and Phase 3 on the PREVIEW (owner publishes; not during a live AITS window)
- AITS: homepage card "Start" -> inner hub; hub "Start" -> StartSheet pop-up -> the existing checked start (components/series/StartSheet.js).
  RankTrend.js (one /my-days request), SeriesShare.js (rank + streak message with the student's own Mission link). Walk 67/67, hub 24/24.
- Phase 2: one_solution.py ("Sirf mera hal dikhao", Off; AI text kept, answer-key crops are not a worked solution; 31/31),
  card_student.py + YaadStudents.js ("AI wale level aur tags students ko", Off; no student screen reads card level/tags yet; 18/18),
  card Badlo / card Excel (25/25). 340 px fix: the card-sheet file input no longer pushes the page sideways.
- Phase 3: exam_packs/neet-ug.json (Physics, Chemistry, Botany, Zoology; MCQ; 82 NCERT chapters) and bitsat.json (+ English
  Proficiency, Logical Reasoning; MCQ; 50 units); exam_cards.py (own store tejas_exam_cards, "Card banao" per exam from published live
  tests incl. chapter books with no kind, no AI, never deletes, reading "waiting"); bank_match.pool: an old card with no exam is JEE only;
  card_join.py + yaad_sync.joined() ("Ek sawaal, do bhasha": join / Alag karo, any exam, chain guard, survives Card banao);
  MatchedExams.js (Matched › Exams), ExamCards.js, YaadCardJoin.js. Tests exam_cards_iso1209 52/52, ui_exam_join1209 38/38.


## 2026-12-06: Contact page on the PREVIEW (owner publishes)
- /contact: card with Abhishek Pushp (Owner, JEELIVE.AI), KKT 07 Tech Private Limited, email witcircle07@gmail.com (mailto + Copy).
  No mobile number anywhere (owner: "Mobile number hta do"). Footer "Contact us" + account menu "Contact us"; Android (switch On) keeps
  /contact. Prerendered page, sitemap, ContactPage + Organization structured data. Proof: ui_contact 385/385. Record: /app/memory/hc900/CONTACT.md.


## 2026-12-06: sign-out lands on the homepage + homepage sign-in pop-up, on the PREVIEW (owner publishes)
- Sign-out from any page -> '/' (was /login?next=... on every device: React Router 7 transition race). Staff pages keep the owner
  login; Android glimpse (switch On) as before. Files: lib/signOutHome.js (new), components/Shared.js Header, App.js Protected (1 line).
- Not Android / not bots, signed out: 5 s after the homepage opens a sign-in card (right; phones: bottom sheet) with mobile + PIN
  (same POST /auth/phone), Forgot PIN, Sign up; ✕ / Esc / a tap elsewhere closes it; back on every opening of the homepage.
  Files: components/home/SignInNudge.js, SignInPop.js (lazy, 1.7 KB gzip), signinpop.css; lib/appFirst.js exports BOT; Landing.js 1 line.
- Proof: ui_signout_home 105/105, ui_signin_pop 295/295, testing agent iteration_338 (no product bugs). Record: /app/memory/hc900/SIGNIN_POP.md.


## 2026-12-06: plan Phase 1 (owner: "Phle tum sb bna lo tb app se bnwaunga pipeline taki data mile tumko") on the PREVIEW (owner publishes)
- Header "RAPID FIRE" now also at 768-1023 px: icon only 768-819, label from 820. iPad/laptop -> browser arena same tab; Android
  tablet -> Google Play new tab; Android phone (upright or sideways) unchanged. Files: lib/rapidFire.js, components/Shared.js, rapidfire.css.
- Warm-up: signed-in, not Android -> dns-prefetch + preconnect to the app's server after load / on hover or touch (no request, no data).
- Note for the app team: /app/docs/app_reply_v8/MESSAGE_FOR_APP.md. Proof + findings: /app/memory/hc900/RAPID_FIRE_WEB.md.


## 2026-12-06: Safari-engine (iPhone / iPad / Mac Safari) check of the website + Rapid Fire on the PREVIEW (no app code changed)
- WebKit installed for tests only. New walks: ui_rapid_ios 109/109, ui_ios_journeys 76/76, ui_arena_ios_live 12/12 (live app page,
  read-only); ui_rapid_web_t1 186/186 re-run after the <=360 px card CSS. Every bridge DB dropped.
- Findings kept for the owner in `/app/memory/hc900/RAPID_FIRE_WEB.md` (result-page blur cost in WebKit, no header Rapid Fire at
  768-1023 px, Apple card lone word, arena sign-in has no link back).


## 2026-12-05: Rapid Fire on the website for desktop / laptop / iPhone / iPad on the PREVIEW (owner publishes)
- New `lib/rapidFire.js` (IN_BROWSER = !ANDROID). Header RAPID FIRE, bottom-bar QUIZ orb and Home For you item open
  `https://jeelive-mobile.emergent.host/api/arena` in the same tab on non-Android; Android phone + tablet keep Google Play exactly.
- New Home + landing Rapid Fire card (`RapidFireCard.js`, `rapidfire.css`) and result "Revise in Rapid Fire" (non-Android only).
- Apple dialog text now about the app, not Rapid Fire (iPhone / iPad play Rapid Fire in the browser).
- Tests: ui_rapid_web 81/81, testing agent iteration_336 186/186, ui_af314 80/80, ui_rapid260 16/16, ui_quiz313 17/17,
  ui_quiz_t1_313 48/48; build in a copy exit 0. Record: `/app/memory/hc900/RAPID_FIRE_WEB.md`.
- Owner's ChatGPT launch-audit screenshot kept in `/app/memory/hc900/CHATGPT_AUDIT_2026-12-05.md` (not investigated, by choice).


## 2026-12-05: Speed plan Phase 1 on the PREVIEW (owner: "Phase 1 poora abhi shuru karo")
- Frontend: first JS 174.6 -> 129.3 KB gzip (SharedHeavy.js, lazy AccountMenu, lazy Landing FAQ with FaqStub, lazy JourneyChart),
  route preloads (scripts/route-preload.js via prerender.js) + src/lib/prefetch.js. Mobile slow-4G first-visit LCP -4% to -25%,
  AITS 5364 -> 4036 ms (JS 306 -> 173 KB), paper -> result in the app 3449 -> 1084 ms.
- Backend: tejas/shared_cache.py (memory -> optional Upstash -> MongoDB, public only), AITS catalogue 10 s, leaderboard top 15 s,
  start/retry duplicate check index-friendly (3,001 -> 1 docs on 3,000 attempts), partial index test_accounts_only.
- Tests: speed_p1 chain no new failure; shared_cache_standin 21/21; testing agent iteration_335 pass (FAQ early tap fixed after).
  Details and the 1 lakh capacity model (planning only): /app/memory/hc900/SPEED_PHASE1.md.



## 2026-12-05: Google Search Console verification tag (owner's prompt file)
- public/index.html <head>: <meta name="google-site-verification" content="7tcjSNgNi76rdiZiE9MRuNI8lfmtgVGOtJ5H96QvihA" />
  (token copied from the owner's .txt, not the screenshot). Must stay forever. prerender keeps it (only <title> and the
  description meta are rewritten); scratch build: home differs from before by exactly this line, every page likewise, sitemap
  identical, home title unchanged. Deploy dispatched. After deploy: curl -s https://jeelive.ai/ | grep google-site-verification


## 2026-12-05: Google had listed /login, /signup (owner) -> robots.txt no longer blocks them; noindex baked into their HTML
- Root cause (live check, Googlebot UA): the host's bot snapshots of /login, /signup, /forgot-pin, /owner-login, /super-admin,
  /studio already carried noindex (Auth.js / AdminWorkspace useNoIndex), but robots.txt Disallowed exactly these paths, so Google
  never fetched them, never saw noindex, and kept the bare URLs ("Indexed, though blocked by robots.txt").
- Fix: public/robots.txt = Allow all + both sitemaps (no Disallow). scripts/prerender.js PRIVATE list writes build/<page>.html and
  build/<page>/index.html = the plain app shell + <meta name="robots" content="noindex, nofollow"> (no canonical, no home text).
  Checked on a scratch build: 6 shells, home/13 pages/sitemap unchanged, sitemap has no auth URLs. Deployed on the owner's word.
- The owner's attached PDF was another product's playbook ("Div" dictation, 1000 pages); not used.


## 2026-12-05: JEE Guides + app look round 3 (JEE Main hub, High chance sheet, AITS, Misfire chapters) on the PREVIEW
- Guides server tejas/guides.py: GET /api/guides (?full=1 adds blocks for the build), /api/guides/sitemap.xml, /api/guides/{slug}
  (published only); owner-only /api/admin/guides (list, one, POST save by slug = create or update, PUT {slug}/status, DELETE = hide
  via deleted_at), POST /api/admin/guides/docx (Word -> text). Text format: optional slug/title/description/kicker/practice lines,
  "# H1", paragraphs, ##/### headings, - / 1. lists, **bold**, [link](/path or https). Stored as typed blocks, never HTML; links with
  javascript:, //, http:, or any backslash are dropped to text. 30 s in-process cache, cleared on every owner change; misses not cached.
  Contracts in route_contracts (160 KB save body, docx upload route); index in db.py.
- Website: features/Guides.js (/guides, /guides/:slug; owner sees a draft preview with a banner, noindex), seo/guides.json, Head.js
  guideHead (index only when published; og:type website on the list), guides.css (global, so the no-JS HTML is styled), footer
  "JEE Guides", "JEE Guides" sections on free-mocks + PYQ pages (pages.json), robots.txt lists /api/guides/sitemap.xml too.
  Super Admin › Guides (features/admin/AdminGuides.js): many .md/.txt/.docx files at once or paste, "publish now" box, per-file log,
  Publish/Unpublish, hide; a failed paste keeps its text.
- scripts/prerender.js: at build time fetches published guides (wrapped {data} or bare), writes build/guides.html +
  build/guides/<slug>.html (full article, canonical, og article, Article + BreadcrumbList JSON-LD) and adds them to sitemap.xml;
  API down or unset -> the 13 old pages exactly as before. Home guard skips /guides. T1 fix: every String.replace uses a function
  (a "$&" in article text broke the HTML).
- Look: features/JeeMainHub.js + jee-hub.css (JEE Main only: EXAM / JEE Main, pink High chance banner, 2-col tiles with HIGH CHANCE
  ribbon, AITS 50 mocks, Results & history / Mere High chance mocks (only when chapter-wise is open) / Matched rows; same testids
  hc-strip*, exam-hub-card-*); HcParts CountCard = the app's "High chance mock" sheet (pills, stepper, split box, rules, black Mock
  banao; confirm dialog unchanged); Misfire chapter filter = bottom sheet "Chapter chuno" (row text stays "Name (count)");
  series-app.css: SCORE TREND / MY RESULTS sky glass, 50-DAY MAP pink glass (light theme only).
- Tests (isolated only): guides_iso 49/49, test_guides_parse_t1 11/11, ui_guides_g1 40/40 (390 + 1920), ui_hc277 46/46,
  ui_misfire_pick_t1 34/34, ui_look_t1_333 112/112. Report /app/test_reports/iteration_334.json.


## 2026-12-05: app look round 2 (owner's 5 app shots: WingFire, Bloodline, BITSAT, Result, My Tests) on the PREVIEW
- Score 200 inside (score200.css, parts.js, glow.css): app-measured colours per series (--bg/--card/--line/--tile/--hero), quiet
  card edges with gloss, NEXT UP row with its own edge, gold/pink outlined Resume, WingFire gold chip (--pick) + yellow Create
  (--make), rounded "Why" box shape, WingFire art = fan of 9 gold blades + cream swoosh. LEARNING: no JSX .map inside an <svg>
  (preview tooling wraps the items, the paths got 0x0 boxes and were invisible); blades are now two plain joined paths.
- BITSAT main page: new features/BitsatHub.js (ExamHub returns it only for bitsat; JEE Main untouched) + bitsat-look.css .xb-*:
  navy hero with the planet art, 3 stats, PRACTICE rows, YOUR PROGRESS row; desktop art kept at its own ratio with soft edges.
- Result page (new result-look.css + ReportActions.js folder tab): round back button, compact title, one scrolling row of tab
  pills (black active), "Rank" label for JEE Main, pastel gradient section pills with a solid red active one, black Personal.
  LEARNING: `background:#c padding-box,#c border-box` is invalid CSS (a colour only in the last layer).
- My Tests (Profile.js, mytests-look.css, tejas/my_tests.py): only "My Tests" on top, full search, exam row (red active), new kind
  row Sab/Chapter-wise/Student Choice/Score200/PYQ with counts, dates/outcomes/refresh under "More filters" (own open state),
  identity card moved below the list. API: additive `kind_counts`, kind=score200 and kind=mock accepted (app guide 4.6).
- Tests: t200_ui 65/65, analysis 84/84 + 7/7, misfire 30/30 + 5/5, account 19/19, student 37/39 (2 = bridge /dream 503, known),
  new test_my_tests_kinds_t1_333 11/11, new ui_look_t1_333 56/56 at 390 and 1920. Report /app/test_reports/iteration_333.json.
  Not runtime-checked: WingFire open-mock rows/chip/CTA (no bridge has published WingFire mocks).


## 2026-12-05: Solution button shows as the paper opens (owner: "har baar jakar dabana padta hai ... smooth default nahi chalta")
- Live, read-only (deployer): all 9 switches already 'all'; the owner's 6 writes were test->all toggles a few seconds apart, each
  followed by a Solution open; nothing ever reset them. Cause: POST /api/sets/{id}/start (new start and every resume path) returned
  the paper without the `solution` block that only GET /api/attempts/{id} added, and the website player reuses the start reply,
  so a paper opened from Start had no button until it was read again (leaving for Super Admin and coming back did that).
- Fix: tejas/attempts.py `with_solution()` gives every start reply the same block and end time as GET /attempts/{id} (no extra
  question read; the switches' 5 s cache); features/practice/useAttempt.js reads GET .../solution once if a reply still lacks it.
  App guide: docs/app_reply_v7/WEBSITE_REPLY_V7.md 2.2 note for the Android app.
- Tests: solution326 51/51 (2 new: start reply and resume carry the block); ui_sol328 73/73 (6 new "from Start" checks, desk +
  390 px: Get Ready rules, button on the first question without reload, no extra read). Test DBs dropped.


## 2026-12-04/05 (night): the website takes the Android app's look ("deep me mila le") + SEO static gap, on the PREVIEW
- D6 light system `frontend/src/glow.css`: `.d6-edge` (two-colour edge) + `.d6-ray` (a light running round it, transform only) +
  `.d6-face` (glossy sweep corner to corner); reduced motion stops the motion. Home All India Series card: pink-red -> amber edge.
  Dark feature pages colour the body (`body:has(...)`) so no white strip shows under the phone tab bar.
- D1 Score 200 hub (`features/score200/Score200Hub.js`, `parts.js` BitsatArt, `score200.css`): deep crimson page; WingFire,
  Bloodline and a new BITSAT card (-> /exams/bitsat, "5 subjects", tests count when live) in the app's folder shape with the
  track's edge and light; "N/24 done" chip from the additive `done` field of GET /api/score200/home (tejas/t200_student.py).
- Inside Bloodline / WingFire: Why box, stats, info box and mock rows carry the track's two-colour edge and a glossy diagonal;
  the NEXT UP row has a light sweep.
- D2 BITSAT inside (`bitsat-look.css`, class `xb-bitsat` on the BITSAT hub / section / results pages only): navy page, aqua
  accents, aqua->coral card edges, readable active pills, inputs. JEE Main unchanged.
- D3 Home Misfire card (`components/home/MisfireCard.js`, `misfire.css` .mf-glow): red glossy face in a dark frame of bulbs that
  light in turn, gold MISFIRE, "N OPEN" pill (now on phones too), white chips. Student Choice card keeps its own look.
- D4 My Tests (`features/Profile.js`, `mytests-look.css`): tabs right under the header in the app's order Completed / In
  progress / Saved as bright pills (pink / yellow / blue, two-colour edges, white count pill on the open one); default tab still
  In progress; PIN notice, settings and Account delete moved below the list; attempt cards: status first with a dot, white pill.
- D5 Result: "Report download" card above "ANALYSIS · 1 / 8" (crimson, gold double edge, PDF badge, India Gate lines, gold
  button) using the existing /attempts/{id}/analysis/report.pdf (`components/analysis/ReportActions.js` useReportFiles /
  ReportCard / ReportActions). Pager fix: quick double clicks on Pichhla / Agla (and swipes) are no longer lost.
- SEO (agent's gap): `scripts/prerender.js` puts home's canonical + og:url in build/index.html and a tiny first script that, on
  any address not among the 13 pages, removes them and adds noindex. Real 404: not possible from the app (deployer).
- Tests: Score 200 walk 65/65; testing agent iteration_332 (66/66 UI, 8/8 SEO); d_look_reg.sh: analysis mobile 7/7, desktop
  84/84, student Misfire 37/39 (only /api/dream 503 = bridge has no Rapid Fire service), Misfire empty 5/5, account 19/19.
  Stale tests brought up to date: ui_student217 (gate step on demand, waits for the summary, OPEN pill on phones),
  ui_analysis2_t1 (waterfall labels, "Class topper", file downloads), ui_cut210 OVERFLOW (clipped boxes), ui_t200_306.
- Cleanup: 17 disposable test DBs from today's runs (QA users only) dropped; ~790 older ones left for the owner's word.


## 2026-12-04/05: plan/plan12.md on the PREVIEW (the owner publishes; nothing written to live by the builder)

### SEO, seo2.pdf only
- `frontend/src/seo/pages.json` holds the 13 public URLs, with facts read from live (read only).
- `src/seo/Head.js` sets the head tags. `scripts/prerender.js` is a plain-Node postbuild that writes the HTML and sitemap.
- `#seo-shell` gives a no-flash first paint. Robots has the Sitemap line. There is a not-found page with noindex.
- JSON-LD: Organization, WebSite, BreadcrumbList, ItemList, FAQPage and MobileApplication, with no ratings.
- Header and footer hubs, breadcrumbs, and the official Play badge with UTM.
- Rapid Fire art is WebP.
- Report: `docs/seo/SEO_REPORT.md`. Text: `docs/seo/PAGE_TEXT.md`.
- Lighthouse mobile on SEO pages: Performance 93, LCP 2.1 s, CLS 0 (live home before: 73, 4.2 s).

### Matched (owner, 5 Dec): 2025 / 2026 PYQs are OUR database, never real papers
- Live (deployer, read only): 30 PYQs (2026: 19, 2025: 11) were added by hand as real papers, on. 2250 questions in the AI
  line (2223 queued). No shift published to students, no Abhyaas run, and no Yaad cards on live yet.
- Code:
  - `matched_engine.register()` and `change_paper(on)` refuse a hand-added paper dated before 2027 (422).
  - `matched_engine.to_database()` runs in the 15-minute upkeep, fenced in `jobs.py`. It sets those papers aside once
    (on=false, aside=database, with an audit); reads and pairs are kept.
  - The Real papers tab shows "2025 aur 2026 ke PYQ: hamara database".
  - Rehearsal and Abhyaas are out of the Matched menu (screens and records kept).
  - The January checklist has a PYQ row in place of the Abhyaas row.
  - The Rehearsal message has changed.
- Tests, isolated, all pass:
  - Backend: matched_intake_iso266 53/53, matched_intake_adv_t1_267 24/24 (incl. live-like set-aside), matched_pairs_iso268 30/30,
    matched_iso246 84/84, matched_held_iso301 24/24, matched_machine_iso280 56/56 (its K now never returns early), students 42/42,
    bank327 29/29, abhyaas 32/32 + 18/18.
  - Walks: ui246 21/21 (two lines moved to the 30 Nov 50 Mocks screen), ui266 21/21, ui280 27/27, ui302 21/21, ui1c5 47/47,
    January 36/36.

### Phase 9: January din checklist on Matched (read only)
- Walk ui_jan_p9 36/36 at desk, 390 px and 340 px.

### Phase 10: old failing suites
- The 9 suites with the 20 old lines all pass now.
- REAL bug fixed in `book_publish.py`: a stale "publishing 1/21" was left after a failed publish.
- iteration 135–137 classified, not rewritten. `test_ai_pause` retired because it used the real preview DB.
- Record: `memory/hc900/PHASE10_OLD_SUITES.md`.

### Regression for seo2.pdf acceptance 5
- reg328: 15 suites pass.
- Rapid Fire 16/16, App-first 74/74, account 19/19, series 16/16, 2027 attempt 42/42.
- Testing agent iteration_331: public pages pass; its 2 small findings fixed.


## 2026-12-04 — Last phase, Phase 1 (plan/plan.md 1A–1E), preview only, NOT deployed
- 1A.4 switches: a Solution type or High Chance chapter-wise never saved by the owner counts as "Sab students" (owner's choice "Agle publish ke saath apne-aap On"); saved Off / Test / All stay as saved. Live read (deployer, 4 Dec): High Chance already saved All; Solution never saved, so it turns On with the next publish.
- 1B.3/1B.4: the 15-minute upkeep carries Yaad + whole-database matching on after a restart, and refreshes Yaad once a night at about 2:30 AM India time (no AI); each duty fenced so a failure never stops the rest. No new schedule.
- 1C.1–1C.3: Yaad page shows per section cards / reused from AITS / left, AI calls still needed and the finish date, with no AI on load. Yaad has its own calls-a-day limit (600, owner-editable) inside Matched's allowance; AITS goes first; a limit or provider balance stop leaves cards waiting, not failed.
- 1C.4/1C.5: Matched › Abhyaas, an owner-only rehearsal on a past shift (its own questions left out of the pool), with its own runs / reals / pairs; never published; start / Roko / result with nearest matches, five checks, time and AI calls / hide and restore. Review fixes: a start that fails half-way frees the one-run lock; a run started right after "Roko" goes at once; the result page reloads every 15 s while running; Yaad's cost line says the calls are reading only.
- 1D.1: Poora database list reads saved per-shift summaries, rebuilt only when that shift changed (worker, removed match, limits, Yaad refresh, Matched settings, a Yaad card read). 1D.2: High Chance AI pages count by India's date, with no double allowance at the changeover. 1D.3: get_ready_iso189 and ui_choice229 brought up to the current rules (no app code changed).
- Tests (isolated DBs, stand-in AI): new suites 11 + 19 + 17 + 26 + 32 + 18 + 23 + 14, all pass; whole chain tests/runners/reg1e.sh all pass; browser walks 47 / 67 / 42 / 35 / 30 / 46 / 65 / 63 at desk / 390 / 340. Independent review: 3 findings fixed (above), retested.
- Readiness check: five pre-existing hard-delete / auto-expiry items (integrity.py 208/223, cohorts.py 93, db.py TTL indexes on tejas_events / tejas_analysis) reported; not changed by this phase.



## 2026-12-01 (23:05 UTC) — Android "App-first" Phase 1 + owner switch (preview only, NOT deployed; switch OFF on the preview)
- Owner's plan: plan/plan.md; approved "Haan, Phase 1 ek-ek pocket karke banao" + "Haan, abhi saath mein switch bhi do". Owner's correction (same day): any tap on a second page goes straight to Play Store, no message ("Rapid Fire jaisa"); so the old "Yeh JEELIVE app mein khulta hai" card was removed.
- Backend NEW tejas/app_first.py: GET /api/app-first {on} (public); PUT /api/admin/app-first {on} owner-only, audited "App-first switch" (tejas_site_flags doc _id app_first; no doc = Off). Glimpse reads, 404 while Off, public while On, the page's own read made as a signed-out visitor (GUEST id "\x00glimpse", audience all only), ids -> g1.., no attempt: /api/glimpse/pyq/jee-main, /score200/home, /attempt-papers/{slug}, /choice/home, /catalog/exams, /catalog/exams/{slug}; 60 s in-process cache. Registered in server.py + route_contracts.py.
- Frontend: lib/appFirst.js (Android / iPhone / iPad detection; switch read once per load, only on those devices), components/AppFirst.js (AppFirstGate around Routes: signed-out Android + On -> / goes /home; allowed pages Home, Rank, series, PYQ, SCORE 200, 2027, CHOICE, /exams/<slug>; a capture guard sends every tap/Enter on a card, tab or button inside them to Play Store (pointerdown/mousedown stopped so Radix tabs never move), Back/Home links free; Home grid opens its pages, AITS card -> series page; any other page opened from a link -> window.location.replace(Play Store); reached any other way (e.g. sign-out) -> Home. AppleRapidCard: iPhone/iPad Rapid Fire -> "Rapid Fire abhi sirf Android par hai."). lib/api.js setGlimpse/isGlimpse rewrites the six reads to /glimpse/*. App.js (Protected lets the glimpse through for non-staff; tabs in glimpse), BottomTabs (glimpse: My Tests/Mission -> Play Store), Shared.js Header (glimpse: profile icon only), HomeParts Greeting (no name signed out), StudentChoice + catalog.js (load in glimpse), HighChanceStrip (no bank call in glimpse), appfirst.css, components/admin/AppFirstSwitch.js on Super Admin home.
- Tests (isolated DBs, left in place, not dropped): app_first314.py 45/45; ui_af314.py (bridge af_bridge314.py, runner tests/runners/af_ui.sh) 74/74; testing agent iteration_314 (5 findings, all fixed) and iteration_315 (123/123 real checks; /home/ slash edge fixed after); QUIZ regression ui_quiz313 17/17.


## 2026-12-01 (18:05 UTC) — Phone bottom bar: Rapid Fire button like the app (preview only, NOT deployed)
- Owner's screenshot + app guide: still royal-blue circle, the blue diamond with its flame turning clockwise once per 8 s, "QUIZ" orange-gold. Inside Arena (PCM picture) is app-only: noted in memory/APP_RAPID_FIRE_LOOK_2026-12-01.md.
- BottomTabs.js (RapidFireMark gets `label`/`orb`; header use unchanged), app-theme.css (.quiz-orb 60px / 52px at <=340px, dark navy inside + royal-blue ring so the diamond shows, diamond 50px / 43px, quiz-spin 8s linear, reduce-motion stops it). Play Store link unchanged. Desktop header "Rapid Fire" unchanged.
- Test: tests/ui_quiz313.py (runner tests/runners/quiz_ui.sh, isolated bridge) 17/17 at 390 + 340 + desk.


## 2026-12-01 (17:30 UTC) — Score 200 "sab ek saath" bar (preview only, NOT deployed)
- Owner's ask: one button to Pass every crop check, one to make samples for every passed mock, one to Live one or many at once (tick + "Sab chuno"), no confirm.
- Super Admin › Score 200 › Mocks aur Crop: bar s2a-all (counts; "Sab ka Crop check Pass"; "Pass walon ke Samples banao"; "Sab chuno"/"Chunav hatao"; "Chune hue Live karo (n)"; result line) + a tick box on every mock card (disabled when Live). Sticky under the header only >= 900 px (top 84px).
- Server (owner only, 409 without a PDF): POST /api/admin/score200/{series}/all/crop-pass {note} — passes only mocks whose ONLY wait is the crop check (held/unresolved/pictures pending are told, never passed over), bound to each mock's fingerprint, race-safe; POST /all/samples — 5 samples for every crop-passed mock on one pool read (422 if none passed); POST /all/live {mocks:[1..24]} — each through the same go_live gate (one refresh), not-ready told why, already-Live listed, race-safe conditional flip (go_live now returns `flipped`). One audit row per mock.
- Files: t200_papers.py (CROP_WAIT, crop_pass_all, go_live fresh/flipped, live_many, samples rows_pool, samples_all), t200_admin.py (AllNote, Chosen, 3 routes + contracts), T200Mocks.js, score200.css.
- Tests (isolated, one at a time): t200_all312 36/36 on the real Bloodline PDF (crop-pass-all 0.4 s, samples-all 8.2 s for 23 mocks, all 5/5), testing agent t200_all312_qa 13/15 -> race fixes -> 15/15, t200_all312 36/36 again, t200_iso306 55/55, browser t200_ui.sh 62/63 -> sticky offset fixed -> 63/63 (desk + 390 px). Report /app/test_reports/iteration_312.json.


## 2026-12-01 (15:30 UTC) — Six pockets: TEST copy marks, Score 200 tags, app reply, High Chance's own PDF upload (preview only, NOT deployed)
- Pocket 1: a TEST copy's paper (GET /api/my/sets/{id}), attempt (start, GET /api/attempts/{id}) and result carry `test_pass: true` + `result_release: 'immediate'`; no other paper has the key.
- Pocket 2: TEST copy attempts (and their Mistake retry) stay out of /api/attempts, My Tests, exam history, Misfire, Dream meter, class stats, series history and streak; the result opens from /test-pass.
- Pocket 3: "Back to Aage ke AITS" -> /test-pass on the copy's set page, result page and player exit (SetDetail always /test-pass for a copy).
- Pocket 4: Score 200 tags through GET /api/question-tags/{set_id}: topic = Primary chapter, subtopic = Primary topic, concept = Primary subtopic, type = Question style, skill = largest of F01–F05 (owner: "AITS jaisa"), source = Bloodline / Wing Fire; 40-character cap; original and weightage papers.
- Pocket 5: handoff/website_to_app/07_JAWAB_1DEC.md (reply to the app's 1 Dec files) + 06_TEST_PASS_AITS.md (`active`, 5 day states). Owner moves them with Save to GitHub.
- Pocket 6 (owner's answers: build it; one tap "List mein jodo"; show only High Chance's own uploads; both Chapter-wise and Mock-wise): Super Admin › High chance › each subject › "PDF upload karo". The same main machine (/api/admin/books + parts + complete + book worker) reads and cuts; book destination `high-chance:<subject>:<chapters|mocks>` (High Chance · <subject>), auto_publish on; each made test is private (`high_chance_upload`, qa_only, restricted to the owner, no section, hidden from catalog.available). The panel lists its PDFs (state, pages, made, to-fix links to /super-admin/fix/…, Chapters / Pages links, "Test banao", "Dobara chalao") and only its own tests ("Bane hue tests", PDF name shown). AITS Mock 1–50 and other machine tests are no longer offered (add-test 404). FixList and MasterCrumbs link High Chance places to /super-admin/high-chance. Files: book_models.py, book_imports.py, book_publish.py, catalog.py, high_chance.py, components/highchance/HcMachine.js, HcAdmin.js, highchance.css, master/uploadBook.js, FixList.js, MasterShared.js, SetDetail.js.
- Tests (isolated DBs, one at a time): test_pass_marks310 33/33, t200_tags310 10/10 + 10/10, hc_upload311 32/32, hc_upload_t1_311 28/28 (testing agent), ui_hc277 48/48, ui_hc_t1_311 15/15, ui_tp309 22/22, ui_tp_t1_311 8/8; regressions book_publishing_iso170 105, high_chance_iso277 135, structure_iso173 133, pockets_iso305 30, test_pass309 27, test_pass_t1_309 19, tags_made_iso304 29, misfire_iso240 115, choice_iso229 91, chapter_iso275 41, t200_iso306 55. hc_machine308 superseded (old contract). Report /app/test_reports/iteration_311.json.


## 2026-12-01 (08:30 UTC) — "Aage ke AITS": owner's test account gives upcoming AITS days as private copies (preview only, NOT deployed)
- New: tejas/test_pass.py, features/TestPass.js + testpass.css, route /test-pass, Admin Students pass button/chip, students.py test_pass field, route contract.
- Shared edits (small): structure.hidden_from() test-pass branch; catalog.available() hides test_pass copies; test_accounts unmark also clears test_pass.
- Tests: tests/test_pass309.py, tests/test_pass_t1_309.py, tests/tp_bridge309.py + ui_tp309.py + runners/tp_ui.sh. Reports iteration_309 (2 found, fixed), iteration_310 (100%).
- App contract: handoff/website_to_app/06_TEST_PASS_AITS.md (+ README row).


## 2026-11-27 (evening) — B1 PYQ pictures + N2 Rank page like the app (preview only, NOT deployed)
- B1: backend/tejas/derivatives.py renders PYQ originals through `source_bytes` (storage first, kept audited copy second, hash-checked); backend/tejas/media.py never answers or caches a part with unreadable expected pictures as 200 (503 no-store + Retry-After); tests/pyq_pictures263.py 19/19, tests/pyq_pictures_real263.py 3/3, 54 older suites unchanged (20 old failing lines).
- N2: frontend/src/features/Rank.js (Cut off tile, ProfileBar, black wrapper), new components/rank/Cutoff.js, CutoffList.js, ProfileBar.js, profile.js; rankApi.js (cutoff, getCutoffOptions); CollegePredictor.js "Rank se"; rank.css (glossy tiles, night palette, profile bar, Cut off); components/rank/PercentileRank.js removed. Testing agent iteration_234 + fixes re-checked.


## 2026-11-27 (afternoon) — Packet N1 on the preview (NOT deployed) + reply v4 for the app agent
- Changed: backend/tejas/auth.py (`view`: `display_name` always in a student's answer, null when none), backend/tejas/exam_navigation.py (catalogue `per_page` 1..100, default 12), backend/tejas/app_connect.py (Rank allow-list: + `cutoff/options`, `cutoff`, `pdf/cutoff`), frontend/src/components/BottomTabs.js + components/home/HomeParts.js + app-theme.css (Rapid Fire marks are links to the app's Google Play page). frontend/src/features/LiveSeries.js untouched. No delete or drop in application code.
- Tests: tests/one_account259.py now 39 checks (name key in sign-up, sign-in, me, session, refresh, PIN change, Forgot PIN) 39/39; new tests/catalogue262.py 12/12; runner tests/runners/n1_focus.sh; tests/ui_rapid260.py 16/16; tests/test_iter154_pin_auth_isolated.py line 74 allows the new key. Testing agent: test_reports/iteration_233.json, no issue (it replaces the builder's own iteration_232 record of 35 checks).
- Older suites after N1 (tests/runners/n1_chain.sh, n1_compare.py): 54 suites, 1,918 checks, 1,898 pass, 20 fail = the same 20 old lines in 9 suites, nothing new (clean run 14:47–15:00 UTC). The first run (13:13) is not counted: mongod aborted seven times on its 1024 open-file limit. Changed (test only): tests/runners/solo.sh raises that limit itself before it starts anything.
- Added (documents): docs/app_reply_v4/WEBSITE_REPLY_V4.md, docs/app_reply_v4/examples/*.json (real Cut off answers of the app server, cut short), docs/app_reply_v4/owner_app_shots/ (the owner's ten app pictures). tests/ui_look261.py takes more pictures (Home top and end, Result, Rank in the dark theme) into .screenshots/ui261/; it checks nothing.
- Read only: live signed out; the app's public Rank doors and web build; the preview database (counts only). Nothing written to live or to the app's own database.


## 2026-11-27 (midday) — Talk-only turn after the owner's deploy to jeelive.ai: no application file changed
- Added (test only): backend/tests/one_account259.py: the website and the app are one account, both ways. 35/35 on 27 Nov 11:01 UTC under /root/p2/solo.sh (disposable database; log /root/p2/one259.log, copy test_reports/one_account259.log; record test_reports/iteration_232.json, run by the builder, not the testing agent).
- Added (document): docs/app_reply_v3/WEBSITE_REPLY_V3.md, the website's reply to app book v3, for the app agent. Not placed under frontend/public.
- Found, not changed: the per-address sign-in limits would be shared by all app students behind one app-server address (not known whether live is so); the app's book does not know the public Forgot PIN door.
- Live was read signed out only; nothing written. Memory: PRD status block and ROADMAP top block.


## 2026-11-27 (early morning) — Pocket C1b: chapter names of joined AITS questions in analysis, behind the owner's switch (preview only, NOT deployed)
- Changed: backend/tejas/question_records.py (PUT /api/admin/links/{slug}/analysis with body model ShowChapters; `chapter_ok` and `seen` on a record; `names_from`, `names_mark`, `chapter_names`), backend/tejas/analysis_api.py (`load`: label added in memory only, one more part in the cache mark only while On), tejas/route_contracts.py + tejas/request_contracts.py (one entry each), tejas/db.py (index question_record_by_seen), frontend/src/components/master/QuestionLinks.js (the switch, `links-show-switch`).
- Safety: no paper, pack, answer, ledger or score is written; no delete anywhere; no AI. Off = analysis byte-for-byte as before (same cache mark).
- Also: frontend/src/components/analysis/QsByQs.js: the phone card of a question prints its chapter after the subject when it has one.
- Tests: new tests/question_names256.py 19/19; tests/ui_links255.py + tests/links_bridge255.py got the switch (17/17); new tests/names_bridge257.py + tests/ui_names257.py 16/16; runners /root/p2/c1b_chain.sh, names_ui.sh and solo.sh (the one-at-a-time lock), copies in backend/tests/runners.
- S1b: the full-size run tests/source_repaint_full251.py PASSED 10/10 (2,500 older pictures of the whole Chemistry book repainted in 1,220 s, fake Supabase).
- Older suites after C1a + C1b: 54 suites, 1,918 checks, 1,898 pass, 20 fail; the 20 are the same old lines as before (not fixed here); no new failure.
- 27 Nov 02:00–02:26 UTC, after the testing agent's first pass was cut off (no report file): backend/tejas/question_records.py `show`: a press of the switch that changes nothing writes nothing (no audit line, no new time); presses at the same moment end plainly On or Off. tests/question_names_edge258.py (first written by the testing agent, 8 of 12; its 4 failed lines were faults of the test) put right and made harder by the builder: 22/22 (a chapter-wise test sat for real, report PDF On / Off / On, markup in a chapter name comes back as the same letters, deleted chapter upload, another exam, presses in a row and together). Run again alone after the change: question_names256 19/19, ui_links255 17/17, ui_names257 16/16, question_records_iso254 36/36 (/root/p2/c1b_fix.log). /root/p2/solo.sh no longer refuses its own command; new runner /root/p2/c1b_fix.sh (copies in backend/tests/runners).
- Testing agent, second pass, iteration_231 (27 Nov 02:30–02:40 UTC): the same four run again by it under the lock: 22/22, 19/19, 17/17, 16/16; code reading of the switch and of `load`: no fault; screenshots fine; no file changed by it. Not covered by it: C1a's and S1b's own suites (first pass only, logs without a report).
- 54 older suites run again by the builder after the last small change (27 Nov 02:43–02:56 UTC, one at a time): 1,918 checks, 1,898 pass, 20 fail; totals and failing lines identical to the 01:16 run and to before C1 (the same 20 old lines, not fixed); no new failure. Earlier logs kept in /root/p2/keep_0116.


## 2026-11-26/27 (night) — Pocket C1a: "Jod: ek sawaal, ek record" (preview only, NOT deployed)
- New: backend/tejas/question_link.py, backend/tejas/question_records.py (collection tejas_question_records; owner-only GET /api/admin/links/{slug}, POST /api/admin/links/{slug}/run), frontend/src/components/master/QuestionLinks.js.
- Changed: server.py (router), tejas/route_contracts.py (2 entries), tejas/db.py (2 indexes on the new collection), features/admin/master/MasterType.js (the panel under an All India type), master.css (styles at the end).
- Safety: writes only its own collection and its own row in tejas_operations; no delete anywhere; no AI.
- Tests: tests/question_link_unit252.py 33/33, tests/question_records_build253.py 14/14, tests/question_records_iso254.py 36/36; browser bridge tests/links_bridge255.py + walk tests/ui_links255.py. tests/aits_real247.py now also saves each question's words, id and mock (for build253).
- S1b: tests/source_repaint_full251.py renews its sign-in during the long walk and checks every "Live" press.


## 2026-11-26 (late night) — Pocket S1b: "Line hatao" paints the printed 'Source' line out of pictures saved earlier (preview only, NOT deployed)
- New: backend/tejas/source_repaint.py (owner-only /api/admin/pictures/source-line/status|start|stop), frontend/src/components/master/SourceRepaint.js (shown in the storage badge box, under "Purani files").
- Changed: tejas/book_pdf_worker.py (a masked crop also answers `mask_boxes`), tejas/book_publish.py (a new picture's record says source_mask.state='cut'), tejas/pictures.py (`epoch`, `number`, `on_replaced`), tejas/media.py (parts keyed by the picture number; link name gets `v<n>-` once n > 0), tejas/cache.py (`clear`), tejas/jobs.py (resume hooks), tejas/route_contracts.py, server.py (router).
- Safety: nothing is deleted or overwritten; a picture is switched only after three proofs (saved fingerprint, only the line differs, store reads the new bytes back); a picture that cannot be proven stays as it is and is listed.
- Tests: tests/source_repaint250.py 41/41, tests/ui_repaint250.py 11/11. tests/source_hidden248.py `painted` got an optional `plain` argument (used by tests/source_repaint_full251.py).


## 2026-11-26 (night) — Pockets S1 + R1: the printed address 'Source: AITS Mock NN / QNN' is hidden from students; a picture a PDF hides completely no longer holds a question (preview only, NOT deployed)
- tejas/book_pdf_worker.py: a crop asked with mask='source' paints the heading address white (`heading_source`) and answers `masked`; `placed_images` leaves out a picture hidden completely behind a clip path (shown, partly shown or uncertain: kept). READER_VERSION stays 7 (no automatic re-read).
- tejas/book_publish.py: source_questions asks for the mask; a published question keeps the address apart in `printed_source` (never in a student's pack) and its words go on without the line.
- tejas_core.py: `printed_address`, `without_source`. tejas/attempts.py + tejas/misfire.py: words shown without the line (papers frozen earlier too; they are not rewritten). tejas/duplicates.py: the fingerprint ignores the line.
- Tests: tests/source_hidden248.py 30/30, tests/hidden_picture249.py 22/22, tests/aits_real247.py a 9/9 + b 9/9 (owner's two real AITS books, all 50 mocks ready, Mock 45 included), tests/book_speed211.py both 11/11 (owner's Chemistry chapter-wise book). Whole re-run one suite at a time: 48 suites, 1,684 checks, 1,665 passed; the 19 failed lines (8 older suites) are the same lines as in the logs of 24–25 Nov, before this work.
- Not done here: pictures of tests that were already Live before this change (pocket S1b).


## 2026-11-26 — Packet E step 4, second part: a built test switched on again is shown only with proven pictures (preview only, NOT deployed)
- Name: in the order of the handoff (section 8) this is the second half of step 4 (Off → Live, Library restore). The runner and logs are called e5_chain.sh / *_step5_hold.log and the testing agent's report says "step 5": names only. Step 5 of that order (copy of old Emergent pictures to Supabase) is NOT built.
- New backend/tejas/picture_hold.py. `ask(set_id, to, by, at, live_exam)` notes `picture_wait` on the test (it stays Off) and starts its proof as a task; `settle(tasks)` waits up to 6 s for it; `check` proves (picture_proof.prove; full read-back for a written test) and, when proven, makes the test what was asked with one update guarded by the wait's token; `again(set_id)` is "Dobara chalao"; `resume()` is the 15-minute round (jobs.maintain): a stuck proof is tried again, a proof whose server stopped is picked up once its 10-minute lease is over; `back_from_library` / `forget` for the Library; `refusal(s, so)` for the older doors (reads only, notes nothing). At most two tests are proven at a time per server process (`_gate`). A chosen time that passed while the test waited is never opened late (`state: missed`). A verified JEE Main PYQ paper and a test without pictures are never checked.
- Doors that hold the test Off with its reason on the row, a retry every 15 minutes and "Dobara chalao": master.change_status → set_status (Off / paused → Live, Scheduled, live exam; `on_change` is the old update, now a function of its own), structure.update_test (PATCH /api/admin/catalog/tests/{id}, the older Live switch), library.restore_sets (a test that students would see again comes back Off until proven; an Off test, a Draft and a test without pictures come back as before), series_admin.paper_live (a day's paper switched Live again; not proven is a 409 with the reason).
- Doors that refuse at once with the reason (409, nothing changes, nothing is noted on the test): series_admin.assign_built and live_series.set_problem (a built paper without a day), imports.schedule_import and toggle_live, chapter_books.publish_book and chapter_live, book_imports.control `resume_mock`, smart_imports.finalize_paper (the paper goes to needs_review with the reason).
- library.archive_sets / clear_series call `forget`: a test in the Library never waits, and one that was Off only for its proof is not remembered as Off.
- API, added only: POST /api/admin/master/pictures/{set id}/retry (owner; route_contracts `master.retry_pictures`); type_mocks items `pictures_wait {state, to, at, since, reason, kind, line}` (then no `pictures` line); change_status answer `checking`, `note`; library restore answer `checking`, `unproven`; series slots paper `pictures_wait`; paper_live answer `pictures`; update_test answer `pictures`; storage_health.facts `pictures` and one yellow badge line. One answer changed: series paper_live Live now answers 409 when the paper's pictures are not proven (was always 200). Database: new field `picture_wait` on a set, sparse index `picture_wait.state` (db.py). No stored data was changed.
- Frontend: MockList.js (row note `mock-pictures-wait-<id>` with data-state, `mock-pictures-retry-<id>`; "Off karo" is offered on a waiting test), MasterShared.js (chips "Off · pictures ki jaanch", "Off · pictures saabit nahi hui", "Off · samay nikal gaya"), MasterType.js (list re-read every 6 s while a test is checked, 30 s while one is stuck), SeriesDays.js (`series-day-pictures-<day>`, `series-day-pictures-retry-<day>`), AdminLibrary.js + RestoreDialog.js (wording, 14 s note), SectionTests.js + BookPublishing.js (older switch note), master.css `.master-wait`. LiveSeries.js untouched.
- Tests (isolated DBs, fake Supabase at the wire, one at a time): tests/picture_hold245.py 90/90 (sections A–L; the chain below ran it at 86, the 4 checks for the old All India door and the automatic import were added afterwards); browser tests/ui_picture239.py 82/82 on desktop + 390 px (was 59; the bridge seeds an Off test with a gone photo, one being checked, one whose time passed, a Library test, a series day-3 paper); `bash /root/p2/e5_chain.sh`, 26 suites 02:27–02:35 UTC: 25 pass in full, master_jee_series_iso181 3/10 exactly as on the code before Packet E (1,174 checks pass, those 7 fail). Logs: test_reports/packet_E_2026-11-25/d_regress_step5_hold.log, ui239_step5_hold.log, picture_hold245.log, master_jee_series_after_step5.log, base_master_jee_series_before_packet_E.log.
- Testing agent, test_reports/iteration_230.json: re-ran the suite (90/90), the walk (82/82) and five older suites (written_live244 53, picture_gate239 40, picture_late242 19, library_aits_iso180 125, master_iso181 124), and wrote its own edge suite tests/picture_hold_edge246.py (28/28: two presses at once, Dobara chalao twice, a mixed bulk press, rename / move while waiting, a live exam proven after its time, three restored at once, a series paper restored on a taken day, nothing of the wait reaches a student, reviewer blocked, the round with three stuck tests). No issues, no app code changed.
- Changed by the builder afterwards in the testing agent's suite (tests/picture_hold_edge246.py, test code only): its second mock type was asked for as kind `mocks`, which an exam can have only once, so that type was never made and the "move while waiting" check only saw a 422 "Nothing to change". It is now kind `custom`: the waiting test is really moved (200), the wait survives and students still do not see it. Unused imports removed. Re-run alone: 28/28 (test_reports/packet_E_2026-11-25/picture_hold_edge246.log).
- NOT built: copy of old Emergent pictures to Supabase before Live (a test whose pictures are split between the two stores stays Off with the reason and has no way out by machine; for a written test the owner removes and adds the old photos again), "Pictures ki poori jaanch" button, the row line / Dobara chalao for a written Draft going Live (owner to decide). NOT tested: real Supabase for this part, two real servers (the lease is tested by simulation), a real 15-minute wait (the clock fields were moved), anything on live.




## 2026-11-25 (night) — Packet E step 4, first part: written mocks are shown only with proven photos (preview only, NOT deployed)
- Seen by a probe BEFORE any change (test_reports/packet_E_2026-11-25/written_before_fix_probe244.log, written_live_edit_before_fix_probe244b.log): a written mock with a photo missing in Supabase answered Live / Schedule / series day with an error page (503) and stopped the other mocks of the same press; a series day stayed on the Draft; a photo gone from Supabase but still in this server's memory went Live; photos split between Supabase and Emergent went Live; on a Live mock a new question with a missing photo was saved with no new version.
- backend/tejas/written.py: `photo_trouble(s, so, only=None)` (uses picture_proof.prove full read-back; names the questions; one store only; verified PYQ never checked), `unchecked(exc, so)` (Supabase away / blocked / list refused: no photo is called missing), `live_photos(s, questions, ids)` (a Live mock: new photos proven and all photos readable BEFORE anything is saved). `save_questions` and `update_written` call it for a published mock.
- backend/tejas/master.py `publish_written`: proof first; only that mock is skipped with its reason, the rest of the press carries on; a chosen time / live-exam window is taken back when the paper is not made. backend/tejas/series_admin.py `assign_written`: proof before the day is taken; the day is given back when the paper cannot be made; storage trouble is a 409 with the reason, so `fill` carries on.
- Frontend: the reason note stays 12 s (MockList.js skipped note, SeriesDays.js, QuestionForm.js). No new route, no API field added or changed. LiveSeries.js untouched.
- NOT built for written mocks (plan E text; owner to decide): the reason kept on the row, "Dobara chalao" / 15-minute retry, the "Pictures: n / n · Storage" line. Still not built at all: Off → Live, Library restore, copy of old Emergent pictures, "Pictures ki poori jaanch" button.
- Tests: tests/written_live244.py 53/53 (50 when the testing agent ran it; 3 naming checks added afterwards by the builder only: solution/option photo, gone + changed together, more than 10 questions); browser tests/ui_picture239.py 59/59 (was 50; bridge seeds a "Written Tests" type); 24 suites one at a time: 23 pass in full, master_jee_series_iso181 3/10 fails the same way on the code before this step (it asks for 1 and 5 Dec; the JEE series starts 9 Dec). Logs: test_reports/packet_E_2026-11-25/d_regress_step4_written.log, ui239_step4_written.log, base_master_jee_series_before_step4.log.
- Testing agent, test_reports/iteration_229.json: re-ran tests/written_live244.py (50/50 at that time) and the browser walk (59/59), no issues, no app code changed. It added NO edge suite of its own this time and did not try the Schedule dialog, the series "Din do" or the Write editor in a browser: those three are covered at the API level by the suite only.



## 2026-11-25 (evening) — Packet E step 3: a scheduled PDF mock never opens late (preview only, NOT deployed)
- book_publish.missed_time: a mock scheduled from Master whose chosen time has passed before its paper could be made stays Draft, loses its time, remembers it in BookMock.missed_at, and is skipped. Checked before any picture is cut and again after the pictures are proven. Series mocks, the book-level release time and release_override are untouched.
- missed_at is cleared when the owner asks again (Live karo or a new time). API adds `missed_at` to Draft mock items (waiting_items, type_mocks). Screens: chip "Draft · samay nikal gaya" and row line `mock-missed-<id>` (MockList.js, MasterShared.js).
- Testing agent, test_reports/iteration_228.json: no issues; its edge suite tests/picture_late_edge243.py 19/19; no app code changed.
- Tests: tests/picture_late242.py 19/19; ui_picture239 50/50; 20 older suites one at a time: 18 pass, book_publishing_rules_iso170 (0/4) and book_scale_iso171 (2/5) fail exactly as on the code before this step. Logs: test_reports/packet_E_2026-11-25/.


## 2026-11-25 (later) — Packet E step 2 on the All India Test Series path + testing agent (preview only, NOT deployed)
- Testing agent, test_reports/iteration_227.json: re-ran picture_proof238 26/26 and picture_gate239 40/40, added tests/picture_gate_edge240.py 14/14, no issues, no app code changed.
- Owner's series page: a day whose PDF paper could not be made says why. series_admin.day_papers adds stuck {reason, since, kind} to the waiting paper; master.stuck_marks(where) is the shared reader (type_mocks uses it, same output). SeriesDays.js shows series-day-stuck-<day>; MockList.js and SeriesDays.js share MasterShared.stuckLine. Student schedule unchanged.
- Tests: tests/picture_aits241.py 26/26 (no paper made, day kept, students see nothing, other PDF's day built, Dobara chalao, day opened while waiting → no late paper). ui_picture239 43/43 on picture_bridge239 (now seeds a series). Then 11 suites one at a time, 0 failures (logs in test_reports/packet_E_2026-11-25/).


## 2026-11-25 — Packet E steps 1+2: picture proof before a PDF mock goes Live/Scheduled (preview only, NOT deployed)
- New tejas/picture_proof.py (read-only proof: Supabase list + size, Emergent read-back + sha256, one store only; verified PYQ skipped). tejas_storage.sb_list takes a bucket.
- book_publish.publish_ready proves the pictures before the set is written; a bad picture is saved once more, then proven again; still unproven → the mock stays Draft, "Atki hai" (kind proof), 15-minute retry, Dobara chalao. New picture records carry size. Proof noted in tejas_picture_proofs.
- master.type_mocks adds pictures {proven,total,store,at} and stuck.kind 'proof'; uploads/machine rows add what; badge has its own line for unproven mocks. Screens: MockList.js, UploadProgress.js, MachinePanel.js.
- Tests: picture_proof238 26/26, picture_gate239 40/40, picture_proof_real239 12/12 (real Supabase, preview bucket, TEST_ files removed), ui_picture239 33/33; 32 older suites 1,210 checks with 1 failure that predates E. Details: memory/HANDOFF_2026-11-25_SUPER_ADMIN_STORAGE.md section 15.


## 2026-11-23 (night) — Upload PDF dialog: visible "PDF chuniye" button (preview only, needs deploy)
- Owner on jeelive.ai: picker often did not open. UploadDialog PdfBox now has a real button (data-testid upload-main-pick / upload-key-pick / upload-solutions-pick) that clicks a visually hidden input (.master-pdf-input); label tap also opens it; button says "Badlo" after a pick. Dialog close X is 44x44 in admin dialogs.
- Tests: tests/ui_upload_repro223.py 12/12 (bridge 181); testing agent iteration_215: all requested flows pass.
- Production facts (deployer, 23 Nov): upload backend healthy (82-part upload 200 at 17:45 UTC, book eed94a04 reading). Owner deleted ~222 tests + 7 uploads incl. Rapid Fire from Library at 17:38 UTC (permanent Mongo delete). Supabase files untouched (no storage delete exists in code). 30 verified JEE Main PYQ intact. Emergent support says production Mongo has 7-day point-in-time recovery via support@emergent.sh (unverified).

## 2026-11-23 — Super Admin Phase 1 finished: Block/Unblock, machine panel, re-read progress, Hinglish, 44 px / 390 px, noindex, 409 lock (preview only)
- Screens: AdminStudents (Band karo / Chalu karo), MachinePanel in StorageBadge, MockList/MasterType/MasterHome/FixList re-read lines, Hinglish copy, master.css touch + mobile rules, useNoIndex in AdminWorkspace + Auth, robots.txt.
- Server: master.mock_status refuses Live/Schedule while re-reading; book_worker.step 409 -> job waits (jobs.BUSY_WAITS=90); Hinglish upload messages; book_view filename guard; Supabase not-set message Hinglish.
- Tests: tests/phase1_iso221.py 17/17; stale 50-day series expectations fixed in master_iso181, structure_iso173, library_aits_iso180, fresh_start_iso183; forgot_pin_iso184 updated; testing agent iteration_214.

## 2026-11-21 — PDF Engine 2.0 Phase 1 recovered after the rollback + options always stacked (preview only)
- Recovered exact lost code: tejas/book_cutter.py (printed boxes first, a/A separation, cut_boxes checks), book_cuts.py (frames), book_imports.cut_view (frames), book_pdf_worker (off-page pictures), book_reader (READER_VERSION 5: top-margin "Question N", chapter called Solutions, bookmark key tables), chapter_reader (bare flag); CutTool.js + cut-tool.css (full-page fix tool). Sources listed in memory/RECOVERY_2026-11-21.md; copies in memory/recovered/.
- QuestionPieces PieceOptions always `is-stack` / data-layout="stack"; App.css .answer-options one column; .piece-stem scroll-margin-top under sticky tabs.
- Tests: cut_cases210 41/41, scan compare (tests/cut_compare_restore211.py) 0 differences on 5,900 questions, chapters_iso182 58/58, typed_delete_iso185 54/54, ui_cut210 (updated for stacked options) 232/232, testing agent iteration_205 113/113 (tests/ui_verify211.py).


## 2026-11-18 — Picture questions send no machine text; CDN probe
- User: "on app i see that pic of question is also there and aaai written words also. Is that problem there on website too jeelive.ai bitsat chapter wise probably or pyq jee mains". Website (preview and live bundle checked) shows only the pictures + a closed "Read accessible text"; the app showed `text`. The player sent the accessible-text sentence as `text`, and results sent the raw machine/OCR text (BITSAT and JEE Main chapter-wise).
- attempts.delivered + results: `render_mode: source` with pictures → `text: ""` (accessible_text kept as the screen-reader label); source without pictures → accessible_text in both (never raw machine text). APP_INTEGRATION.md step 4 rule for the app. Testing agent iteration_197: backend 16/16 bridge + 33/33 iso, frontend player/results 1920 + 390 pass (tests/picture_text_bridge200.py).
- media.py: public GET /api/media/probe.bin (fixed bytes, public cache, X-Media-CDN) to confirm CDN HITs. media_cdn_iso198 now 33/33; get_ready_iso188 47/47.
- MEDIA_CDN_URL secret slot exists (separate test/live); live slot to be filled by the owner via the secure card, then deploy.


## 2026-11-18 — Question pictures via CDN-cacheable signed links
- New tejas/media.py: /api/attempts/{id}/assets/links + public /api/media/pack/... (signed, day-bucket expiry, public immutable cache headers, ACAO *, per-process cache + coalescing, never caches a part with a broken picture). /assets/pack reuses media.picture_refs/assemble (unchanged output).
- server.py Protections: /api/media keeps its own Cache-Control (else private, no-store). origins.py: CORS middleware skips /api/media. admission/runtime: 'media' lane 32, wait 3 s. route_contracts: attempts.asset_links, media.media_pack.
- Frontend privateResources.preloadPaper: CDN links first (credentials omit), quick retry, then private pack, then single pictures; skips links for papers without pictures.
- backend/.env MEDIA_CDN_URL= (empty → links on the same server). docs/CDN_SETUP.md, APP_INTEGRATION.md §15, CAPACITY_REPORT update. tools/load_live.py LOAD_MEDIA=1.
- Tests: tests/media_cdn_iso198.py 29/29, get_ready_iso188 47/47, iso189 15/15, iteration_196 (tests/media_cdn_bridge199.py 10/10, browser flows pass). Load A/B logs test_reports/load198_*. Load accounts +91600198 removed (703 accounts, 664 attempts); phone-limit rows expire by TTL.


## 2026-11-16 — Chapter-wise PDFs: solutions at the end of each chapter are read
- Live RCA (book a05c49f7 'bitsat maths final', 640 pages): 435 pages 'unresolved', 0 solutions, all 34 chapter mocks held (~6,513 issues). Cause: the reader did not know headings like 'Answer key – <chapter name>' / '<chapter name> – Solutions', paired key-table cells '1' with '11' when keys print as '(B)', and took '…Differentiability)' inside working as a new chapter.
- chapter_reader: named_role() (role heading naming a known chapter, digit-led titles like '3D Geometry' allowed), name_heading() rejects brackets, bookmark_plan() adds key/solution starts from child bookmarks.
- book_reader (READER_VERSION 4): key table + solutions on one page are both read; '(B)' key cells; group labels '(Q16–Q30)' not flagged; under a plan only the current chapter's printed key/solution headings are used.
- book_worker: use_bookmark_parts() reads by the PDF's bookmarks when they mark every chapter's key/solutions (owner plan wins); on the v4 re-read, never-released old-label mocks are deleted and kept pages are relabelled by page range.
- Result on the owner's PDF: 32 chapters × 50 questions + 50 worked solutions + key, no conflicts; only Mathematical Induction Q37/Q38 (page 183, tall matrix) held for a crop fix.
- Tests: iteration_190 (all requested passed), iteration_191 + self-run tests/maths_bookmarks_iso190.py 36/39 — the 3 failures are a synthetic case (published old-label mock owning part of a chapter), impossible on the live book (0 published mocks). Regressions 178/182/key_table_split190 pass. NOT deployed.
- Known stale suites: book_publishing_iso170, book_publishing_rules_iso170, book_capture_iso170 (uploads lack section_id).


## 2026-11-16 — Owner editing power (preview only, NOT deployed)
- Edit questions on every Draft PDF mock: answer buttons A–E, type options the picture cuts off (students see them under the picture), change the answer; filter "Fewer than 4 options".
- PDF upload: 8 retries with backoff and 90 s per part, waits while offline, resumes a half-sent copy even after it was moved to the Library.
- Library: Delete / Delete all / Delete selected beside Restore (tests and uploads); students keep score lines only.
- Master: visible Live/Off switch on every mock row, status menu labelled STATUS; AITS day papers get a Live/Off switch.
- Body limits: library.restore/delete 128 KB, book_imports.fix_question 64 KB.
- Tests: iteration_185, iteration_186 (tests/typed_delete_iso185.py, retest_iso186.py).


## 2026-11-15 (newest) — Simple PIN, One Account, Exam-Day Readiness (preview only, NOT deployed)
- Forgot PIN: POST /api/auth/pin/reset {phone,new_pin,confirm_pin}; /forgot-pin screen; 'Forgot PIN?' link on /login; "There is no public PIN reset" removed from login and privacy page.
- Change PIN in Profile verified working (shared replace_pin helper).
- Student PIN hash bcrypt cost 12 → 8 (re-hash on next sign-in); staff passwords unchanged.
- Stale tab after deploy reloads itself once; source line refreshes exam/section names on every route; a read PDF restored from the Library shows again in Master Uploads.
- docs/APP_INTEGRATION.md (Forgot PIN for the app), docs/SERVER_SIZE_REQUEST.md (10–12 vCPU, DB for ~1,400 saves/s).
- Tests: iteration_184 all pass; tests/forgot_pin_iso184.py 53/53.


## 2026-11-15 (latest) — Clean source line, fresh start, Library redesign (preview only, NOT deployed)
Students and the app now read where a test sits ("BITSAT · Chapter-wise Tests · Physics", "JEE Main · PYQ Papers · 2025") instead of file names or back-office text. One-time fresh start: only JEE Main PYQ stays for students; all other tests, All India series papers (dates kept) and uploads move to the Library; Rapid Fire untouched; student attempts untouched. Library redesigned as a plain recycle bin: stats, guide with next upload steps, exam tabs, type chips, search, exam › type groups with subject sub-headers, select + sticky restore, restore dialog in plain words; series papers return to their day when free.
Tests: fresh_start_iso183 38/38; regressions library_aits_iso180 125/125, master_iso181 124/124, structure_iso173 133/133, chapters_iso182 58/58; testing agent iteration_183 passed after 3 small fixes.


## 2026-11-15 (later) — Chapter PDF reader + Draft preview (preview only, NOT deployed)
Chapter-wise PDFs of any layout are split into one Draft test per chapter by themselves: printed headings ("Chapter 3: Kinematics", "CHAPTER 03 — KINEMATICS", "Ch-2 Gravitation", "Unit 4 …", a bare syllabus name, "Answer Key – Chapter 3", keys at the back), else the PDF's own bookmarks, else the owner marks chapter starts on page pictures ("Q1 here" hints). Subject order: chosen by you > chosen at upload > printed in the PDF > cover/file name > chapter name; unclear subjects are asked and block Live. Chapters page: rename, subject, change starts, read again (with confirm). Uploads list keeps chapter uploads with a Chapters button. Draft preview: "Try as student" on every Draft with questions (Master list and Fix page) builds a private copy exactly as publishing would and opens the full student flow (preflight, player, submit, results) for owner and reviewers; students never see it. No AI used.
Also: page pictures use the asset lane and load 3 at a time with retry (they hit the 503 busy guard otherwise); mock_solutions skips qa_only sets.
Tests: chapters_iso182 58/58, master_iso181 124/124, structure_iso173 133/133, structure_imports_iso174 51/51; testing agent iteration_182 7/7 flows.


## 2026-11-15 — "Ek Master" Phase 1 (preview only, NOT deployed)
Built: Master screen (exam › mock type › mock) with a Today line (to fix, ready for Live, student reports, nightly data-check note); mock types with default time and marks; Upload PDF (main + optional key + optional solutions PDFs joined in the browser with pdf-lib, then the existing resumable book upload); Write editor (one question, paste whole paper, Excel rows, photos for question, options and solution); one status endpoint for Live / Scheduled / Off / Library on one or many mocks, with the Live exam switch; test series for any exam (dates, days, open and last-start time, give a day, Fill days in order, free days, Show on Home); student series cards on Home and the opening page and a series page; reviewer view limited to mocks to fix and student reports.
Removed from the screen: AdminOverview, AdminContent, AdminUpload, UploadWizard, AdminReview, AdminSchedule, ContentTools, DataHealth, WaitingList, AiReviewPanel, JeeTransferPanel, MockBookPanel, SeriesSchedulePanel, SeriesBookPanel, BookUpload, BookAllowances, StudioEditor, studioContracts. Their backend routes are unchanged. No content, attempt or score was deleted.
Engine changes (no AI): a heading-less PDF becomes one mock; type defaults fill missing printed rules; key-only mocks no longer need a per-question tick unless the book prints or promises worked solutions; unreadable PDFs show a plain reason instead of reading forever.
Authorization: owner for everything; reviewer may read and fix only book mocks in the to-fix state and written drafts that still have marked questions (404 otherwise), cannot add, delete, paste, change status or see series; verified PYQ papers refuse rename, move, schedule and Library.
Mistake during this session, fully undone: a stray `git rm --cached -r .` staged the removal of frontend/src from the git index; it was reverted with `git restore --staged` before any checkpoint, no file was lost.
Also during this session the preview backend was down for about 50 minutes (a lost line break in master.py, fixed). Evidence: tests/master_iso181.py 124/124, tests/master_jee_series_iso181.py 17/17, library_aits_iso180.py 125/125, structure_iso173.py 133/133 (isolated DBs, storage + AI mocked). Testing-agent report: /app/test_reports/iteration_181.json (no bugs in the flows reached; it did not reach the series panel with papers, the Fix screen, photos, Excel or the chapter and PYQ dialogs, which the main agent then checked on the bridge).


## 2026-11-14 — Super Admin: Library, replace by upload, Ready desk, Held fixer, All India Test Series uploads (preview only, NOT deployed)
User asked for: a book/paper upload into the All India Test Series (AITS, 62 days); replace or remove one, some or all mocks and chapters (AITS too); a clickable Ready status that publishes; a way to fix held papers. Also, once on the next deploy, move BITSAT mock-wise + chapter-wise and JEE Main chapter-wise content into a private Library you can restore. PYQ is never touched. Choices: AITS needs both ways to schedule (pick a day for each mock, or auto-fill); students keep old scores; private restorable Library; the cleanup runs once on the next deploy.
Built: tejas/library.py (GET /api/admin/library with tests + set-less uploads; POST archive {ids}|{section_id}; POST restore {ids, uploads}; GET export ZIP with test JSON + original PDFs + manifest; cleanup_once() at startup, idempotent through the tejas_migrations doc 'library-2026-11-bitsat-and-jee-main-chapters'; PYQ refused by test_kind and by pyq section). Replace by upload: books (replace_ids/replace_all), papers/Excel and chapter books (form field 'replace'). Old tests stay live, marked "being replaced", until the new upload is published, then they move to the Library in the same catalog slot. Ready desk: GET /api/admin/catalog/waiting, POST /api/admin/publish-ready (book mocks, books, chapter books; now or at a chosen time). Held fixer: GET .../mocks/{mid}/problems and POST .../fix (owner checks the answer type, options and key; optional key-only; native recheck, no AI). AITS: the wizard offers "All India Test Series"; GET /studio/all-india-jee lists AITS books and mocks; assign kind book_mock (+replace); fill (auto days in printed order); clear (all future days); DELETE book-mocks/{id}; the worker builds each mock privately for its day.
UI: Library page + nav, Section select + bulk Replace / Move to Library, Replace all / Move all, AITS row on Exams & Content, ReadyAction popover on Ready chips (Review > Ready tab, Upload lists, student preview), HeldFixer on the book page (?fix=), SeriesBookPanel for AITS books, rewritten Schedule AITS panel.
Preview: the one-time cleanup already ran on preview restart: 50 BITSAT mocks, 94 BITSAT chapters, 78 JEE Main chapters are now in the Library; PYQ untouched.
Tests: QA iteration_178. Isolated harness tests/library_aits_iso180.py found 2 AITS bugs (refill after clear, replace freeing the day before validation). Both fixed, rerun 125/125. Preview UI non-destructive checks passed. Minor items also fixed: set-less archived uploads restorable, PYQ section guard, trimmed replace ids, chapter-book exam on the queued view, PYQ hidden from wizard replace.


## 2026-11-14 — Live exam 15-minute start window + instant score; production deploy dispatched
User: "Start Window: Let each live exam have a 15-minute start window, so a student who gets in late doesn't lose time" + "Whoever enters late will get proper 3 hrs from their time but result for timely student will also be immediate after submission." Defaults (user said stop asking): new starts refused after 15 min; upcoming already-scheduled live exams get the window; All India series unchanged.
Built: tejas/live_window.py (window, guard, score_sealed, apply_to_upcoming at startup). Regular live exams: last_start_at = start + 15 min, end_at = last_start_at + duration, each student's deadline = own start + full duration. Score (summary) shown right after submission (results 'embargoed' + score_released + summary); answers, solutions, ranks, reports, retries stay locked until end_at. Competitions API adds last_start_at/can_start (status unchanged). UI: competition cards/detail, EmbargoedResult score card, Studio schedule summary. App guide section 13 (docs + public download, SHA256SUMS updated).
Tests: test_start_window177_isolated 26/26, QA iteration_176 128/128 backend across 5 suites + 21/21 edge suite, frontend flows mocked 100%. Then the user said "Go Live"; deploy dispatched with the integrity + speed work.


## 2026-11-14 — 1-lakh capacity audit, data integrity auto-repair (preview only, NOT deployed; waiting for user go-ahead)
Production read-only audit (deployer): 48 attempts all consistent with their frozen score records, no wrong scores, no duplicates, no expired open attempts. Found 13 ranking entries for missing attempts, 7 leftover score records, 1 failed report job.
Built: tejas/integrity.py (owner-only GET /api/admin/integrity, POST /api/admin/integrity/run; 19 checks, counts only; safe repairs archive before delete into tejas_integrity_archive; ledger is source of truth; report-only checks never modify). It runs from maintenance on the first run after deploy and then nightly 2–5 AM IST. Super Admin Overview has a Data health panel (DataHealth.js) with retry on error.
Speed: per-process sealed paper cache (tejas/papers.py) for preflight/start (CPU per preflight 8.4→3.4 ms, start 16.2→8.5 ms); student session check cache 10 s with logout/PIN change/owner reset eviction; leaderboard shared 10 s cache + index (p50 203→54 ms at 4,000); maintenance drains mass-submit grading backlog in batches; security middleware rewritten as pure ASGI (save CPU 3.98→3.32 ms) and unhandled 500s now keep the {data,error,meta} envelope and headers.
Tests (isolated DBs, dropped): test_integrity176_isolated 32/32, test_iter177_t1_isolated 44/44 (QA iteration_175 found the waiting_for_score requeue bug, fixed), test_iter145_load 5/5, 4,000-student bench (all started, submitted and graded). Stale old tests test_iter118_auth_cors_isolated (2) and test_iter119_denied_headers (1) send phone without PIN; unrelated.
Preview cron already ran the integrity check on preview: found 0, fixed 0.


## 2026-11-14 — Organised Super Admin Phase 1 (preview only, not deployed)
Built: 7-part Super Admin; Exams & Content (create custom exams hidden until Show on Home, custom sections, reorder sections/tests, rename, Live/Unlive switch, move within exam, unplaced list, advanced tools); destination-first upload wizard (book / paper / Excel / chapter book by section layout) with student preview; book detail with "Publish all ready" (now or scheduled) and per-mock switches; Review (held reasons, reports, solutions, mock-book checks); Schedule & Live; Students; Team (reviewer list/grant/remove). Student Home/exam hub/section pages now read the structure from /api/catalog/*. Hidden exams blocked for students on list, detail, preflight and start. Auto-publish removed (legacy 'publish' action no longer enables it). App guide section 12 added (docs + public download copy).
Fixed after QA: scheduled per-mock release shown as published; legacy publish re-enabling auto-publish; resume_mock state; PDF paper into chapters section; chapter-book destination validated before dedupe; empty file 422; '1 test' plural; import page shows destination.
Tests: structure_iso173 133/133, structure_imports_iso174 51/51 (isolated DBs, storage + AI mocked).


## 2026-11-13 22:05–22:16 UTC — maintenance switched on in preview, deploy dispatched (outcome pending)
User approved both the deploy and the maintenance job after seeing its production effects (13 expired attempts closed, 12 submitted attempts graded, 1 report job re-dispatched).
Added WEBHOOK_CRON_SECRET to preview backend/.env (generated, never printed) and restarted the backend. No app code changed.
Preview check: platform dispatch script 200, scheduled 22:15Z run 200, endpoint checks 7/7. Maintenance closed and graded 2 preview attempts that had been expired since 2026-10-26.
Deploy dispatched about 22:13Z (code-only, same production DB and secrets, plus the new key). At 22:16:30Z live still served the old build. Not verified: deploy result, cron on production, a real book upload on production.



## 2026-11-13 late night (fork) — diagnosis only, no app code changed
Found: the book-processing stall fix is not on production because no deploy ran after it was written (deployer: newest run afd285f5 completed 10:25:43Z; fix saved 19:48–20:33Z). Confirmed from outside that the live bundle lacks the fix's strings. Fix files are still uncommitted in git.
Re-ran the book suites in isolated DBs (storage + AI MOCKED): 270/270. Frontend production build compiles.
Maintenance cron left off: its first production run would close 13 expired attempts, grade 12 submitted ones and re-dispatch 1 report job; the user has not agreed to that. A new key in preview backend/.env reaches production on the next redeploy.
Slowness not reproduced; stalls measured from the preview pod fell in a window in which unrelated hosts stalled too. Showed one error-page mechanism on live (old tab after a deploy), not fixed.
Not run: real-storage 100 MB probe, cron secret, any deploy.



# Performance work — dated implementation and measurement history

## 2026-11-13 night — large-book stall fixed (preview only, not deployed)
Cause: jobs.drain_lane quantum (16) ended a book's batch chain after 17 batches (340 pages); cron recovery is dead because WEBHOOK_CRON_SECRET is missing. Repro in isolated DB: 421-page book stuck at 340/421 with 1 queued job for 50 s. Fix: book_step lane continues in a fresh task. Also fixed a retry storm (failed or late publications were retried every batch) with BookMock.publish_hold kept across rebuilds and cleared by owner-requested runs. BookUpload retries a failed part 3 times; Pause works mid-retry. Added "Upload Book" entry points in the account menu and Content Studio.
Tests (isolated DBs, storage + AI MOCKED): 270/270 across iso170, rules170, ext170, scale171 (new groups: chain, holds), large, pages. Browser smoke without a job pump via tests/book_bridge172.py: 421 pages / 30 mocks published by itself; injected 520 retried; desktop + mobile, no overflow. Not tested with a real publisher PDF or on production.
Not changed: cron secret (needs user decision), production (needs redeploy).


## 2026-11-13 evening — post-deploy outside checks, deck numbers, no app code change
User kept the 100 MB-only limit; plan/deck.md updated to match. Re-ran tests/book_scale_iso171.py size key3: 11/11 (isolated DB, storage + AI MOCKED).
Live https://jeelive.ai, unauthenticated GET only: /api/health 26/26 200, same 136 API paths as preview (23 book routes), bundle carries the new upload copy, anon admin 401, owner-login renders desktop + mobile. Nothing behind login was tested on production. Read-only deployer diagnosis (its report): run afd285f5 live since 10:25Z, 2 pods healthy with 0 restarts, zero 5xx/tracebacks, 1 owner, ADMIN_* present, 0 books on production; no fault confirmed; pod memory under a 100 MB upload, 520 recurrence and authenticated flows remain unconfirmed. Owner-login seeding behaviour documented in PRD status.


## 2026-11-13 — Limits: only 100 MB per PDF (tested in preview; user deployed later the same day)
User: "1000 page ka limit hta do bas mb ka limit rkho 100 mb"; chose "Mock limit bhi hata do". Page and mock caps removed; 3-digit mock headings ("Mock Test 120", "Answer Key - Mock Test 100"). Scale: sandboxed worker batch API with hard-linked cached original (/tmp/jeelive-book-originals, sha-verified, newest 6), 20 pages per step, max 5 mocks published per step with lease renewal, upload parts deleted after original stored, resume no longer capped at 100 parts.
QA171 (isolated DBs, storage+AI MOCKED, real parser): exactly 100 MiB/200 parts accepted, +1 byte 422; 1,501 pages/150 mocks read in 75 steps (127s, ~215MB RSS) and all published; 100 MiB file peak ~580MB RSS; browser 54.7MB/110-part pause+resume. Found endless loop (auto_publish off, >5 ready mocks) + ROLE 2-digit headings → fixed; retests key3 11/11, pages 23/23. Real phone [number not stored] checked: login works, but it is a student account → Super Admin API 403 by design (owner uses email/password /owner-login). Session logged out; no role changes.


## 2026-11-13 — Phase 1 book publishing (preview only, not deployed)
Super Admin → Uploads: combined PDF (50MB/1000 pages/50 mocks), resumable SHA-256-verified 512KB parts, PDF+edition dedupe, background batched reading, book map, page review desk (crop drag + coordinates, region identity, continuations, shared passages), range mapping, printed-rule desk (JEE Main/BITSAT/COMEDK/Custom, per-section marking, BITSAT 12-bonus), automatic per-mock publication with isolated holds, schedule/missed-release decision, competitive embargo, pause/resume/remove (access removal only), corrected versions preserving old attempts, separate bounded AI reading and two-pass explanation allowances, student /book-series.
QA169 found 3 HIGH (later mocks held, global unmapped holds, series crash) → fixed. QA170 203/206; remaining instruction-sentence role bug fixed; targeted ext170 rolewords+worked 21/21. Synthetic labelled PDFs only; storage + AI MOCKED in tests; real sealed parser. Customer DB: 0 test books/sets/users; isolated DBs dropped.


## 2026-10-27 — verified performance release queued
Final168: 23/23backendtests incl400pixel-exactoriginalcrops; Jan24S1coldpreflight4667→1163ms,Apr08S2 9126→354ms,warm6–7ms; Janimages58.28→53.26MB(-8.6%), renderCPU10.76→9.12s(-15%vs164), median156→137ms; sourcefanout7→1. Yieldresolvedmeasuredco-locatedseries1028→135ms,healthp9542.5→1ms. Aproutputbyteidentical, one400.6msmaxoutlierremainsunproven,p95122ms. ServerbenchmarkusesMOCKEDstorageboundarywithactualoriginalPDFs; notproductionRTT/global4G/500kqualification. 167frontend9races+21Node/buildpass, desktop/mobilefinalsmoke168renders/nooverflow; mainviewedfinaloriginalPNGquestion+solution. TestDBsremoved, realdata/credentials/academicrecordsuntouched, noappintegrationsmocked.
Deployment accepted/QUEUED job/client_ref bcd75d41-4661-4f5a-bead-654e0ffe34d2. Latestmaincode29895fe plusnonappreports/docs; do NOTredispatch/poll/wait(toolinstruction:deploymentpanel/systemnotificationwillreport). Noactualpublishedstatusyet. ExistingDBbinding/secretsmustremain,nohistoricalreset/import/PINmutation/noRedisinfra/costchange. LIVECloudflare520remainsunresolvedplatformtransportfailure; don'tclaimcachefixorincidentticketopened. NoRedisprovisioned/sharedcacheenabled. Operationaldocupdatedactualmeasuredruntime vsreferencearchitecture.


## 2026-10-27 — QA166/167 complete; final CPU/fairness refinement
166passed100backendcorrectness+2xbenchmark:19papersallrefgeometry/pagecount,400RGBpixelidentical; wholepagepreflightJan~1.13s/Apr.33s vs4.69/9.13. 167frontend9races+21Nodetests+prodBuildpass; lateAactive/completedcannotoverwrite/redirectB, correctBPUT/drafts,StrictModeno5sstall, bothwidthsoverflow0. Noappchangesbytesters,allisolatedDBsremoved. Mainviewedfullrealquestion+solutioncrops, noformula/colorchange.
166foundPNG6CPUregression+31%/coldJanimage for19%bytecut,April90/199imageslarger; replacedwithmeasuredfasterPNGlevel1ONLYreviewedlargepagewidth>1600pt fullres, ordinary/AprilnativeMuPDFencoderretained. Added1msworkerthreadyieldaftereachwholepageraster (max26ms/paper) topreventbacktobackGILstarvingAPI; notprocesspool/notbackgroundscheduler. Rendercachev5. Need168narrowbeforeafter+pixelcorrectness/fairness checkbeforepublish. MuPDFbothold/newwarnsbutacceptstruncatedJPEG; canonicalhash/sourceauditunchanged, notnewcorruptionrejectionclaim. Nonintrefsaretrustedcuratedschema, preexistingtypeerrorsnotexpandedscope. LiveCF520stillrequiresplatform intervention.


## 2026-10-27 — 164 evidence and 165 diagnosis; second implementation
164 correctness passed: 400 original crops RGB-identical, isolated PYQ25/load5/pixel12, browser production-build complete start/save/reload/submit/originalsolutions desktop/mobile. Source GET fanout7→1; no duplicate question revisit/zoom or start GET, 4asset/3studio bounds, RAM isolation and one401refresh tests passed. Cold4.7/9.1s and imagebytes unchanged; doNOTclaim improvements there. Report164reconstructed165fromrawXML/JSON afteragenttime limit. AllisolatedDBs/temporarycredentialsremoved; live520stillunresolved. Q2Jan24S1ref0 visuallyverifiedcomplete; ref1surplusMATICSheader, notmissingcontent; noacademicmappingchange.
165 profilingproved85–99%validationtimeinsideMuPDFper-clipimage decode/downscale; DisplayListbuildonly5–9ms. Prototypewholepagerasteronce gives1.36/.36s butlowrespixelsdiffer, so NEVERuseforstudentdelivery. Implementedvalidate_crop_pages ONLYdiscardedpreflightvalidation: shared_geometrychecksEVERYref, page/rect/omit/pixelarea, fullpage.3renderonceperreferencedpage, noPNGencode/cachepagebitmap. SHA/file/auth/fullrefproof remains. Deliveredcropstilloriginalcliprender; PillowPNGlevel6 lossless sameformat toreduceJanpayload(~19%prototype), potentialCPUtradeoffmustmeasure166. NoWebP/lossy/resolutionchange/nativecontractbreak. Proof/rendercacheversionbumped.
165reviewflag Playerroute race ACTUALLYREPRODUCEDmainread-onlyMOCKEDbrowser: URL/attempts/B, onlyGETA, titleFixtureattemptA afterdelay. Firstreprofixturequestionreportswrongobjectcrashed, correctedactual[]; secondconfirmedrace. FixedPlayerRoute keyeduser+attempt, abortpendingloadcleanup, ignoreabortedresponse beforedrafts/navigation, retainStrictModefreshload andstartoneusehandoff. Needs166targetedrace/build/wholepageguards/pixelfidelity/baselineafter+mobile; no appsuccessclaimbeforetests. No productionchangesyet.


## 2026-10-27 — first performance implementation batch (verification not yet run)
Backend: per-validation2-pageboundedDisplayListcache sortedbyPDFpage; preservefullall-refvalidation/permissions, explicitowned-documentfinallyclose. SmallerPNG usesGRAY ONLYwhenR==G==Bpixelwise; coloredpixelsremainRGB, needpixel-equivalenceQA. Derivativescallrawrendereronce(no2ndSHA/corecachecopy),versionrender3. Sourcecache64MiB+32stripedlockscoalescecoldGETandPUTinvalidate, originalSHAchecksremain. NoRedisinstalled/configuredbecauseunavailableandnotcurrentDBbottleneck.
Frontend: commonfetchWithSession401onlysingle-flight+staggeredresponseversionhandling forJSON/images/download; privateResources12MiB RAM-onlyblobLRUplusactiveleases,4inflight,epoch/abort/logoutclear; no-cacheHTTPunchanged. SourceImageusesblobURLandlazyvisibility, zoomreusesbytes. Nextquestionprefetchmax2(skipSaveData), startviewRAMoneuse5sTTLsameuser/attempt(nohistory/privatepayloadstorage), existingfullreloadstillcanonicalGET. RemovedunusedGoogleInterCSS,latinfontsubsetimports+buildonlyactualcompiledFigtree400/700preload; mainminheightavoidslazyfooterCLS. Allnewfilesexportssettled; no testsrunmidcoding.
Deployercriticalfollowupconfirmedlive520outsidepods, no toolingtofixplatformnetwork. Sent actualplatformsupportescalationrequest; doNOTclaimincidentopenedunlessconfirmed. Separateprobe/health404latenthardenonlynot520cause; currentlyno unprefixedrouteadded dueAPIprefixrules. Nativecontracts/canonicalwritesunchanged. Baseline163q2headerfragmentneedinspectallrefsread-onlybeforeclaimcontentmissing. Next actualrendererPNGpixel/viewverification thenonesmoke+testing164 fullaftercomparisons/privacy/staleauth/sourcefidelity/isolatedload. No realcustomerlogin or testwrites.



## 2026-10-27 — user-approved performance project, baseline captured
Original user request: “Testing kiya world best ke hisab se 40% hi hai 1. Speed of api fetching 2. Speed of loading of tests and website 3. Use of world best practices of coding ..redis , caching canonical forms databases and all ye sab boht weak hai . Make it the world best”. User chose “b. Tests ke baad live bhi karo”; added “World best yaar. Yhi mera future hai”. No paid infrastructure authorised. Preserve all IDs/accounts/papers/attempts/results and native API compatibility; Rapid Fire untouched.

Baseline163 is real evidence, not marketing: live low-rate9/46GETs hung30s thenCF520, including trivialhealth0.5ms; preview0/15. Healthy2fixedreplicas1vCPUeach/2Gi request4Gi limit, no Redis, no HPA; backend logs miss edge-generated failures. Deployer RCA402afcbe correlated network/ingress, follow-up critical escalation queued. Do not claim solved until repeated live health/API end-to-end checks pass. No customer test writes/live logins.

Cold original-source preflight Jan4.67s/Apr9.13s, warm7ms. About200refs reparsed same PDF pages; DisplayList reuse microprofile0.85s/0.09s. Jan81questionPNGs58.3MB; color fidelity must remain original, so grayscale allowed ONLY if RGB channels are exactly equal. RGB→lossyJPEG or blanketgray is NOT approved. Core crop cache32MiB + derivative48MiB duplicate data; source32MiB, no request coalescing:10concurrent images caused7fullPDFdownloads128.7MB. Need byte-bound single-flight source reads, one crop cache, document close, per-validation bounded display lists. Do not share mutable PyMuPDF documents across threads.

JSONAPI/DB healthy in isolation: commonreads~2–7ms, allIXSCAN, no grounds for broadDBrewrite. User-state PYQ aggregation maychoose popularity-shapedindex; require larger synthetic fanout evidence beforelocalhint. Canonical Mongo majority/journal answer ACK/idempotence, deadline/ledger correctness remain untouched. Redis secrets/service absent; no fake Redis claims/provision; first fix provenCPU/network. Read Redis integration playbook, optionalfuturemanagedRedis requirescredentials/costapproval; not essential forcurrentfastmetadatareads.

Frontendbaseline: coldhomepage~1.0sLCP andwarm160–252ms fromUSdatacenterunthrottled(NOTIndia4G), mainJS170KBgzip,CSS60KBgzip, latefonts+unusedInterGoogleCSS, authlazyfooterCLS0.14–0.37. Start alreadyreturns53KBattempt butPlayerfetchesagain. Images no-store(revisitrefetch) andeveryimageerrorPOSTrefreshes, notjust401; sharedrefreshpromise unused. Planper-user MEMORY-ONLY byte-bounded blobs/coalescing with authgeneration/logout clear, no persistentprivateHTTPcache, authbeforecache/releasegateunchanged; nextquestionprefetchbounded. Reuseone-usefreshstartresponseinRAM, neverhistory/localStorage. Fontpreloadstaticcompilation, removeunusedInter, reservemainloadingheight.

QA baseline files: tests/iso_harness_perf163.py,bench_iter163_perf_baseline.py,iso_bridge_perf163.py,compare_perf163.py; reportsiteration163 +iter163_perf_baseline.json +iter163_live_frontend_baseline.json. All original PDFs via localstorageboundary; realnetworkstorage latency NOT measured. Repeat exactafterharness, comparecold/warm/CPU/payload/RSS/error/receipts; full privacy/render pixel fidelity required. No implementation or new dependencies installed yet as of this entry.

Earlier project history is preserved, unchanged, in PRD.md; new detailed entries continue here to prevent that file exceeding700lines.

## 2026-11-14 — Section phone preview link + production deploy dispatched
- Owner-only GET/POST/DELETE /api/admin/catalog/sections/{sid}/preview-link: create (rotates old link), status, turn off. 7-day expiry, 192-bit token, only sha256(token) stored in tejas_section_previews, audited.
- Public GET /api/preview/sections/{token}: read-only titles/order/status (live, draft, paused, unlive, scheduled, ended) plus combined-book mocks waiting to publish (ready/held/publishing/scheduled, falls back to book-level release_at, shows the book title). No question content, ids or answers. Hidden exams/sections still preview but stay unreachable for students.
- UI: "Phone preview link" button in Super Admin › Exams & Content › section panel (copy/share/open, make new, turn off). Public page /preview/s/:token, mobile-first, subject groups only for chapter layout plus a "Waiting to publish" group.
- QA174: isolated DB 67/67 (tests/section_preview_iso175.py), frontend passed; the 3 minor QA items were fixed and the isolated suite re-ran 67/67. Customer preview DB: QA created and then turned off links on jee-main:mocks and bitsat:chapters (revoked rows + audit only).
- Production deploy of the whole organised Super Admin + preview link dispatched (job bcd75d41-4661-4f5a-bead-654e0ffe34d2); live confirmation pending.

## 2026-11-14 — Native mock-book reader fix (no AI): answer keys, solutions, crops, safe re-read
- Root cause on live (4,481-page JEE book, 50 mocks all held, ~25,000 issues): "Answer key" / "Detailed solutions" pages were read as instructions, so no mock had keys or solutions. Source PDF was fine; it was the reader.
- tejas/book_reader.py: explicit key/solution page roles bound to the current "Mock N" + subject; key cells parsed natively; no false anchors from formulas, solution steps, wrapped lines, "Q2 = 1", stray "511."; header/footer labels ignored; crop cuts follow the printed row (tall glyphs, big brackets ⎛⎜⎝ / private-use pieces, 2x2/3x3 matrices, integral limits) and never cut inside a header. READER_VERSION bumped.
- tejas/book_publish.py: continuation issues name the page the question starts on ("starts on the previous page"); unused imports removed.
- tejas/book_worker.py: books read by an older reader are re-read automatically on recover(); owner repairs, AI-approved pages and pages of published mocks are never touched; no duplicate mocks; no AI allowance is ever created by native reading.
- Results (in memory, no DB writes, no AI): BITSAT 1,284 pages 50/50 ready, 0 issues. JEE 4,481 pages 35 ready / 15 held, 38 issues = 19 questions (Q20/Q45/Q70 at section ends) whose type/options cannot be confirmed from the print plus their follow-on checks; these stay held on purpose for owner review. Synthetic 3-mock book 2 ready / 1 held (deliberately broken mock stays held). Crop edge audit: only 2 physically overlapping rows left (cosmetic).
- Tests: tests/book_reader_regressions178.py (all pass), tests/reread_iso179.py 15/15 (isolated DB), tests/repro_book_rebuild.py, tests/boundary_slice179.py, tests/audit_crops.py; testing agent iteration_177. Test PDFs live in /tmp/book (lost on pod restart; not committed).
- NOT deployed. Production book not reprocessed yet; waits for the user's go-ahead.


## 2026-11-16 — Clickable PDF counts, JEE AITS 9 Dec–27 Jan, owner early access, series inside its exam
- User (Hinglish): dashboard numbers clickable (Held → all held); JEE AITS 9 Dec 2026 – 27 Jan 2027 (50 days); papers whose day falls outside lose it ("Unka din hata do, main dobara dunga"); BITSAT AITS only inside BITSAT, no separate card; super admin abhishek@billpe.com takes AITS from today "Asli student jaisa, rank mein gine".
- BookPublishing.js: Detected / Complete / Held / Published / Scheduled are buttons that filter the Book map (book-filter-*, book-filter-note, book-filter-clear); count numbers now 30px (CSS scoped to direct label span).
- live_series.py FIRST 2026-12-09, TOTAL 50, LAST 2027-01-27; series_streak cups end at 50; one-time jee_dates_job (tejas_migrations 'jee-series-2026-12-09-50-days', via library.run_cleanups) moves the series doc and removes days outside the range (papers stay published as "without a day"; pending book mocks lose their day). Preview: done, moved 0.
- Owner early access: owner role sees future given-day papers (early true) on /series/all-india-jee and /series/<sid>/schedule, can open and start them as a real series_live ranked attempt (content.permitted + attempts.guard_start early). Students unchanged. "EARLY · ONLY YOU" section on the hub.
- SeriesCards removed from Home/Landing; catalog exam returns the AITS section with series_path, ExamHub links to it. Master toggle is "Open to students".
- "Give a day" waits up to 30 s (one budget per request) for a busy PDF instead of the instant "book changed / processing" 409.
- Tests: testing agent iteration_187 (47/47 new + 124/124 regression in isolated DBs, frontend all flows); follow-up fixes: schedule_data uses stored series_window, single wait budget, metric styling. NOT deployed.



## 2026-11-16 — Simple Start test, 60 s get-ready with whole-paper loading, AITS score + solutions on submit
- Live RCA (deployer): "Check my device" hung >2 min because POST /sets/{id}/preflight validated ~150 crops one by one (Cloudflare 100 s timeout), and the check repeated every minute per pod.
- User (Hinglish): keep it simple for every test; Start test → 60 s counter with fun rules, "Begin now" allowed; whole paper must load at once and keep loading; AITS marks + solutions right after submit, rank after the day closes.
- SetDetail.js rewritten: facts, marking, 3 steps, one "Start test" (no integer box, device check or checkbox). Start sends get_ready:true; start no longer needs preflight; preflight no longer validates sources (papers.needs_check removed).
- attempts.start: ready_until = start + up to 60 s (shortened only so a live window never cuts solving time); deadline = ready_until + duration. POST /attempts/{id}/begin ends it early (deadline = now + duration). Answers and visits rejected while ready_until is in the future. GET /attempts/{id}/assets/pack returns 12 pictures per request (binary header + PNGs, skips a bad crop).
- Frontend: GetReady.js (ring countdown, 6 rules, load bar, Begin now enabled at 100%, opens by itself at 0), preloadPaper in privateResources.js (2 workers, retries forever, falls back to single pictures, pins images in memory), useAttempt computes ready synchronously.
- live_window.answers_sealed replaces score_sealed: All India series show score, answers, solutions, reviews, retry, report right after submit; regular live competitions unchanged. New GET /attempts/{id}/series-rank (sealed until the day closes, then rank among the day's live attempts; owner's early attempt counts as asked). SeriesRankCard on results. "Result sealed" status/filter removed. Texts updated (hub, banner, player, SeriesPage). docs/APP_INTEGRATION.md updated.
- Tests: iteration_188 (backend 47/47 + 47/47 regression; 2 frontend bugs fixed), iteration_189 (109/109 backend, all retest items pass; last CSS band fixed and checked by screenshot). NOT deployed.


## 2026-11-18 — Analysis 2.0 tested and polished, wrong-PIN-only sign-in limit with real student IP, preview load test + 1–2 lakh capacity report
- User order (Roman Hinglish): Backend fix → 8 sections → PDF → testing → rate limiter → scale test. Choices: "Haan, isi order mein karo"; "10 galat PIN, phir 15 min rok"; "Preview pe asli load test + hisaab se report"; "Analysis ko pehle perfect karo. Make everything perfect, elegant, and powerful."
- Hydration warnings ('<span> inside <tbody>/<tr>') came from the dev-only visual-edits babel plugin (frontend/plugins/visual-edits/babel-metadata-plugin.js wraps every {expr} child in a display:contents span). Fixed there: no wrapping inside table/thead/tbody/tfoot/tr/colgroup/select/optgroup/datalist/html/head. Production build never loads the plugin. 0 console errors on all 16 views afterwards.
- Analysis polish: topper time 0 → '—' (analysis.class_view topper_time `or None`, QsByQs, SolutionInsight, compare column + phone card); Qs-by-Qs headers '<label> · time' and 'Class topper'; waterfall Abhi → Careless → Risk → Time → Max with a dashed 'Target' line; '1 mark' singular; Time chart y-axis unit (m / %); AnalysisWorkspace set() uses the functional setParams (no stale mode=compare); Solutions filter jumps to the first subject that has a match.
- Testing agent iteration_195: backend 58/58 after its fix of analysis_api.load() (student's own name was overwritten by the name of the student ranked above → wrong name on analysis, PDF and scorecard); frontend all flows pass at 1920 and 390. tests/ui197_check.py: nav, fast Personal → Qs, compare and the Solutions filter jump pass.
- Sign-in limit (tejas/phone.py): client_ip() = the X-Forwarded-For hop just left of the last Cloudflare hop (Cloudflare v4/v6 ranges); typed leftmost entries ignored; None when it cannot be told (no Cloudflare hop / private) → only the per-number limit. Measured preview chain: '<typed>, student, Cloudflare edge, 136.110.214.0 (LB)'; peer is the private ingress 10.x; CF-Connecting-IP is not forwarded. Sign-in counts ONLY wrong PINs: 10 per number within 15 min of the first → 15-min wait (429 + Retry-After, PIN not checked), 100 per address → same wait for that address; 401 message says tries left; a correct PIN clears the number's count. Old 5-attempts-per-window and 20-per-hour budget removed for sign-in. Signup / Forgot PIN / Change PIN keep limit_pin (5 per number, 60 per real address per 15 min). docs/APP_INTEGRATION.md updated. tests/wrong_pin_iso197.py 32/32 (isolated DB). tests/test_iter156_pin_hour_budget_isolated.py now describes the removed hourly budget (obsolete).
- Load test on preview (backend/tools/load_live.py + new tools/load_accounts.py seed/remove): 9,000 seeded +91600197xxxx accounts, JEE Main PYQ 08 Apr 2026 S2. Public URL: 200 together 0 failures; ~500 from one IP → Cloudflare 429 "Just a moment…" challenge. Same server direct: 500 and 1,000 (30 s ramp) 0 failed sign-in/start/save, 2,000 → pod CPU 2.0/2.0 and auto-stop. Per student 3-hour paper ≈ 1.2 backend CPU-s + 0.43 Mongo CPU-s; 1 lakh ≈ 11 vCPU average / ~45 at start (pictures 7.4 MB per student); 2 lakh ≈ 22 / ~90. Report: docs/CAPACITY_REPORT_2026-11-18.md; docs/SERVER_SIZE_REQUEST.md updated. All load data removed via qa_cleanup (9,000 accounts, 3,889 attempts, …); preview back to 2 profiles / 8 attempts, 0 orphans.
- NOT deployed.



## 2026-11-18 — App team update packet (Analysis 2.0 and everything since 26 Oct)
- User (Hindi): one deep file for the app team listing everything the app must build after the earlier package, so nothing is missed.
- docs/app_packet/APP_UPDATE_2026-11-18.md: P0/P1/P2 checklist; picture questions (text ""), start + get-ready + /assets/links; PIN and busy/limit messages; time capture spec (v/a/m events, sid, n, server clock, timeline on answer saves/submit, /timeline, limits); Analysis 2.0 API, gates, class.state, every response field, 8 screens with Hinglish copy, comparative mode, leaderboard, learnings, PDF, share PNG, retry, Solutions insight line; exam structure, live window, series, typed options, bonus, display name; acceptance checks.
- backend/tools/export_app_analysis_samples.py: reads real responses from the isolated analysis bridge (synthetic students) into docs/app_packet/samples (14 files); analysis_rulebook.json from the server rules and copy.
- docs/APP_INTEGRATION.md: date, series-as-section bullet corrected (kind aits + series_path), new §16 pointer. Public copies in frontend/public/downloads/app-update-2026-11-18/ + jeelive-app-update-2026-11-18.zip (SHA256SUMS checked; zip downloads 200 from the preview URL).
- Found: the website has no screen to set the display name (API only), so leaderboards show "Learner xxxx" until a name is set.


## 2026-11-18 — Leaderboard name on the website Profile
- User: "Add a name field on the website Profile so leaderboards and compare show students' real names".
- frontend/src/components/DisplayName.js (new): row "Leaderboard name: X / Not set" + Set name / Change → dialog (max 20, counter, Save name, Remove name, server error as is, 3 per day note); setUser keeps display_name. Profile.js shows it for phone students and uses display_name in the identity box. CSS .display-name-row (learning-workspace.css).
- backend/tejas/names.py clean(): first character must be a letter/digit; combining marks (Unicode M*) allowed, so "राहुल शर्मा" is accepted (was 422 before).
- Checked on tests/analysis_bridge196.py (disposable DB): Hindi name 200; phone-like, symbols and leading mark 422; UI save → "Priya 2026" in the profile box and on the hero's leaderboard; analysis student name intact; 390 px no overflow. App packet §8.6 updated. NOT deployed.


## 2026-11-18 — Whole-site app theme (light default) + app navigation
- User (Hindi): whole website in the app theme (white/maroon/red/black), light default with a dark switch, phone = app bottom tab bar, laptop = top header, Home like the app, exam screen black-maroon bar + white question. Then: build Rank, My Tests, Mission; Rapid Fire as a picture only (not clickable) until the Play Store link comes.
- New: src/app-theme.css (light tokens, .feature-dark featured card, header pill nav, bottom tabs, home, rank/mission, My Tests chips/tabs, player, results, analysis, streak light fixes), lib/theme.js (light default, localStorage 'jeelive-theme'), components/BottomTabs.js, components/home/HomeParts.js, features/Rank.js + Mission.js (coming-soon), public/brand/rapid-fire.png + jeelive-vector-light.svg.
- Changed: index.html early theme script, ThemeToggle, Shared.js (HeaderNav + light/dark logo), App.js (/rank, /mission, body.has-tabs), Home.js, Landing.js, Profile.js (filter chips), TestCards.js (Solutions button), Player.js (dark header, testid), GetReady, Results.js score card, analysis Overview score block.
- Tested iteration_198 (frontend, disposable bridge): ~95% → tester fixed sticky player header, Get Ready title colour (--navy in .feature-dark), light streak text. Main agent then fixed: Rapid Fire gem no longer covers the analysis bar (bars sit 98px up, gem pointer-events none), phone signed-out header shows Log in, chip row fade, profile box full width, bigger ring score text; 390 px no overflow on / and /login. NOT deployed.



## 2026-11-18 — Rank 6 tools, Mission share gate, result sparkle, Dream college (from the App branch)
- User (Hindi): read the app codebase, build Rank's 6 tools, Mission like the app, result sparkle; whole site like the app except Rapid Fire. Choices: share-gated Mission, sparkle at own best or 40%+, light Rank page with jewel tiles, Rank public.
- Backend: rank_predictor/rank_tools/rank_bitsat/rank_comedk/rank_pdf (app logic + data, reportlab), dreams.py (5 dreams per exam, released full mocks, celebration), mission.py (personal link, friends counted once per real browser, bots ignored).
- Frontend: /rank public (Rank predictor, Percentile se rank, Target marks, College predictor JEE/BITSAT/COMEDK with college sheets + round ladders, College compare colleges/branches, Dream college), PDFs + WhatsApp share; /mission (impact panel, maker's card, share buttons); share gate on results after each fresh submit (useAttempt → lockResult); ResultSparkle banner + confetti once per attempt + Dream College Meter; Home Dream college section.
- Preview quirk found: the preview editor wraps dynamic children in display:contents spans, so CSS '>' selectors were replaced by classes/descendants.
- Tested: iteration_199 (backend 23/23 in tests/test_rank_mission_dream199.py; frontend fixes: real reachable counts, word-wise college search + aliases, compare auto-tick, pager scroll, result gate keyed by id) and iteration_200 retest passed; then fixed DOST medal contrast and BMS/PES aliases (checked).


## 2026-11-19 — Rank and Mission matched to the app's design notes
- User: match Rank (design_guidelines_rank_royal.md + _v2) and Mission (design_guidelines_mission_stats.md) to the app, "most powerful, elegant, and perfect"; Rapid Fire stays a Play Store entry only (no link supplied yet, still non-clickable).
- Rank (frontend only): app hero (red dash eyebrow, serif title, cutoff line, 'Free · bina login ke'); six black-metal jewel tiles with brilliant-cut diamond, NEW badges, live value lines (compare/dream counts), solid blood College tile, selected glow in the tool colour; form panels with the tool's colour band (Rank yellow, Percentile teal, Target lime, College red, Compare sky, Dream violet); summary row with 'Doosra number dekhna hai?' + Edit pill (College: purple shining bar); metal Rank Card (diamond watermark, chrome serif number, twinkling stars, red rule, № serial); medal coins on every row (4+ dark coin), top-3 wash; app tag colours. Mobile footer stacks; dark card edge.
- Mission: impact count-up 1.2 s; quiet 'Aapka impact card par dikhega' under the gate card when friends were helped.
- Tested iteration_201 (frontend, signed out, desktop + 390 px, light + dark): all passed, no console errors; then fixed 2 cosmetic notes (mobile card footer wrap, dark card edge) and checked by screenshot.



## 2026-11-19 — App hand-off pack (JEELIVE_Rank_Mission_Website_Handoff.zip) applied
- User uploaded the app team's Rank/Mission pack ("See"). Pack rule: the website keeps no college data or algorithms; all answers come from the app server word for word.
- Backend: new tejas/app_connect.py (allow-listed /api/rank/* proxy with a 16 KB body limit, /api/mission/me, /api/dream read/save/mocks/cheered as the signed-in student via /rf/access grants, /api/j/{code} redirect); app-server errors and refused sessions → 503 'Abhi load nahi hua…' (never 401). Released website full mocks are sent to the app server (checked at most every 30 s, re-sent after 10 min). Deleted rank_predictor/rank_tools/rank_bitsat/rank_comedk/rank_pdf/mission.py and rank_data/. dreams.py keeps only /api/dream/celebration/{id}. Env: JEELIVE_APP_API, JEELIVE_SITE_URL.
- Frontend: app DreamMeter + ProgressChart ported (Rank Dream tool, Home compact meter, Results); app college/COMEDK/BITSAT card stat boxes (CLOSING/ROUND/2025 SE, CUTOFF/AAPKA, FEE / SAAL), BITSAT AAPKA bug fixed, 5-year history bars scale to cutoffs; server filenames on PDFs; Mission share link from the server.
- Preview quirk: dynamic SVG children are hidden by the editor's wrapper spans, so the Gem and the chart are drawn from fixed markup; no bare 'span' selectors in these components.
- Tested iteration_202 (backend 18/18 + pack connect_check 22/22; frontend all flows with route mocks, no DB writes). Then fixed BITSAT history bar heights, the Dream exam switch at 320 px and missing-key guards in mission_me/_grant (iteration_203).


## 2026-11-19 — Analysis 2.0 Phase 1 finished (preview only, NOT deployed)
- User: build everything in plan/plan.md without asking, show it together.
- frontend/src/analysis2.css: styles for everything that had none ((i) popover, on/off chips, Painful by chapter, journey folds + result mark, Qs grid tag dot + class strip, leaderboard name box, Solutions four cards + question journey, Advanced link). Removed `>` child selectors that the preview's visual-edit span broke (score ring digits were stacking, tiles lost their width) and added a reset for that span.
- charts.js / parts.js: one LEGEND setting (legend order = bar order), Waterfall has Target and Max as bars (no overlapping dashed label), +0 steps draw a thin bar, pace "Sab jawab" line uses the ink colour.
- Journey.js: tag icon on each visit chip when tag colours are on. CompareBody.js: "{n} students ka hisaab" only for groups above 1. SolutionNavigator.js: tag key moved under the strip. DisplayName.js: all copy in Hinglish.
- backend/tejas/analysis_pdf.py: Question Journey drawn as visit boxes per time block; sections share a page when the previous one is short (no near-empty pages); rank table drops duplicate scores.
- tests/analysis_iso195.py: PDF check now also needs contents, journey, tags and pace. 60/60.
- docs/app_packet: APP_UPDATE_2026-11-19.md addendum, explain.js, samples re-exported at analysis_version 3 + 12_explain_texts.json, rulebook version 3, README. Public copy + zip: frontend/public/downloads/app-update-2026-11-19/ and jeelive-app-update-2026-11-19.zip (SHA256SUMS checked, 200 from the preview URL).
- Checked in a browser (isolated bridge, synthetic class of 14): all 8 sections personal + comparative at 1920 and 390, light and dark; attempt without time record; name box save; report and scorecard downloads.
- Testing agent run (test_reports/iteration_204.json): no defects, no app code changed by it. Added tests/ui_analysis2_flows206.py (18/18) for the flows its scripts skipped.
- Found while checking the PDF: a display name or note in Hindi printed as "?????" (the name rule allows Hindi since 18 Nov). Fixed in backend/tejas/analysis_pdf.py: text the built-in font cannot print goes through MuPDF's htmlbox (right font, letters joined correctly), fonts are subset; the scorecard PNG does the same. Checked through the real routes with a Hindi name. tests/analysis_iso195.py now 62/62.
- Left alone: isolated test database tejas_isolated_book170_436fa878 from an earlier session (see ROADMAP).
- tests/ui_analysis2_flows206.py now imports its helpers from ui_analysis2_walk204.py (which only runs its walk when started directly). Re-run after the change: 18/18, 390 px dark walk clean.
- Seen in the test setup only: the Results page's Dream meter call (/api/dream, relayed to the app server) answers 503 for the synthetic test students, because they do not exist on the app side. Signed out on the preview it answers 401. Not checked with a real signed-in student (already pending as "Live Authenticated Validation").


## 2026-11-23 — Supabase only, wait + resume, upload % bars (preview only, NOT deployed)
- backend/tejas_storage.py: Emergent is no longer used as a fallback for new writes. StorageWaiting is raised when Supabase cannot take a file; SupabaseRefused is raised for files over Supabase's size limit. Each Supabase miss is now logged.
- backend/tejas/jobs.py: on StorageWaiting a job requeues with backoff and does not use up its tries. Added run_later, wake_storage and wake_uploads; maintenance now wakes waiting imports.
- backend/tejas/book_worker.py: payload.transfer (the resume point) and payload.storage_wait. A picture save that has to wait no longer holds the mock.
- backend/tejas/imports.py, chapter_books.py: when storage is waiting they go back to queued with backoff, and a re-run does not upload render PNGs again.
- backend/tejas/storage_health.py: 'waiting' mode and POST /retry. machine.py: storage_waiting list. master.py: upload_progress (parts / transfer / storage_wait). server.py: StorageWaiting gives a 503 with a Hinglish message to admins.
- frontend: components/master/UploadProgress.js (new) has the % bars, the wait note and the retry button. StorageBadge.js: 'Supabase ka intezaar' mode and an instant refresh event. MachinePanel.js: waiting line and list. UploadDialog.js: shows a %. master.css: styles for the new parts.

## 2026-11-23 — "Purani files" copy (Emergent -> Supabase) with the app team's picture rules (preview only, NOT deployed)
- New backend/tejas/storage_move.py: an owner-only status/start/stop. It copies with the same bytes: read, check the hash, put, read back, compare, and only then switch with moved_from. It never deletes. Failures are listed in Hinglish, a Supabase outage makes it wait and then resume, and only one run happens at a time under a lease. Books held by a worker are skipped.
- backend/tejas/pictures.py: asset_revision identity is now sha256 or moved_from or path, so a moved file keeps its revision.
- backend/tejas/storage_health.py: check_now(), used by Retry and by Copy start. backend/tejas/jobs.py: wake_storage and maintenance resume a waiting copy.
- backend/tejas_storage.py: SupabaseRefused also covers a refused file type or name (415, mime type, invalid key).
- frontend: components/master/LegacyMove.js (new), shown in the Storage badge popover; styles in master.css.
- Tests: storage_move225.py, storage_move_edge225.py, storage_move_fix226.py, ui_legacy_move226.py; storage_dual216 now 37/37. Testing agent iterations 218/219.

- Tests: storage_dual216.py rewritten for the new policy (36/36); new storage_wait224.py (27/27), storage_wait_bridge224.py and ui_storage_wait224.py. Testing agent iterations 216 and 217 found no open functional issues after the fixes.

## 2026-11-23 — All India Series hub in the app look + marks/analysis buttons (preview only, NOT deployed)
- /series/all-india-jee now follows the app screenshots: header + brand row, pink journey card (ring, streak/best/skipped, cups), TODAY sky card, ALL DAYS strip, SCORE TREND, MY RESULTS, 50-DAY MAP. No tab bar on the hub; the old tabs open from the small "More" links (?tab=archive/analytics/solutions).
- Pink card: blood-red "Today's marks" + "Analysis" buttons with a moving five-colour border and a diagonal gloss sweep (sweep sits behind the text).
- Marks are shown inside the strip chips and map cells of attempted days. Tapping an attempted day opens its analysis in-page; Back -> list of all attempted days (newest first) -> Back -> hub. Tapping a past unattempted day opens that paper and starts it by itself.
- Fixes: red chips with white text, sky card for a picked upcoming day, no duplicate card when today is picked, strip centres the picked day, missed map cells show their number, stronger picked-chip ring, guest pink card says "Day N is live today" once the series has started.
- Score trend: the chart is drawn with React.createElement because the preview editor wraps JSX list children in <span>, which SVG does not draw (points, grid and labels were invisible in preview).
- New files: components/series/{seriesData,SeriesHeader,TodayMarks,JourneyCard,DayCards,DayStrip,ScoreTrend,ResultsList,HubToday}.js, features/SeriesAnalysis.js, series-app.css. Tests: tests/series_hub_bridge227.py + tests/ui_series_hub227.py (24/24, desktop + mobile, throw-away DB). Testing agent iteration 220 (36/38; its 2 map-number notes handled: missed days now numbered, upcoming stays blank like the app).
- Notes written: memory/APP_TEAM_NOTE_asset_revision_etag_retry.md (for the app team) and memory/CEO_DASHBOARD_HANDOFF_WEBSITE.md (brief for the separate CEO dashboard project; nothing built here).


## 2026-11-23 — CEO dashboard API, Mission contacts, usage log (preview only)
- New tejas/ceo.py (12 read-only /api/ceo/v1 endpoints incl. /alerts), tejas/contacts.py (/api/mission/contacts GET/POST/DELETE), tejas/activity.py (POST /api/events).
- request_contracts: SignupSource (optional `source` on phone signup), ContactIn/ContactsPayload, EventProps/EventPayload. route_contracts: entries + 48 KB contacts body limit. db.py: indexes for tejas_events (TTL expires_at) and tejas_invite_contacts (unique user_id+phone). qa_cleanup BY_USER includes both.
- phone.py signup_origin(): signup_channel / signup_device / signup_source. auth.py: last_active_at every 10 min max (never blocks a request).
- Frontend: lib/track.js (trackPage, track, captureSource, withSource), App.js Shell effects, Rank.js rank_tool_open, Auth.js signup source, Mission.js mission_share + ContactInvite, mission.css .ms-contacts*.
- Tests: tests/ceo_bridge228.py, tests/test_ceo_dashboard228.py, tests/ui_ceo228.py; iteration_221.

## 2026-11-23 — AITS all-days analysis + day result buttons (preview only)
- New tejas/series_insights.py (GET /api/series/all-india-jee/insights) + route contract + server router.
- New frontend/src/components/series/insights/{useInsights,Lines,parts,Overall,SubjectTrend,VsClass,AccuracyTime,WeakSpots,SeriesInsights}.js and components/series/DayTools.js (DayDestinations, useDayRetry); SeriesAnalysis.js wires them; ScoreTrend.js exports useWidth; series-app.css .si-* block.
- Results.js + DayTools Tabs activationMode="manual" (one history entry per tab tap). LiveSeries.js uses user?.id in the history effect.
- Tests: tests/series_insights_bridge228.py, tests/test_series_insights228.py, tests/ui_series_insights228.py; iteration_222.



# Moved from PRD.md on 2026-11-29 (PRD.md was at its 700-line top; the words are unchanged)

## 2026-11-28 — Misfire Mock (JEE Main) built, website side (preview only, NOT deployed, switch Off)
- Owner's words: "Start coding … Work always works in small pockets … Be very, very sensitive to what we have already built … Take all the decisions yourself." Plan: plan/plan.md. Exact app contract: memory/MISFIRE_MOCK_CONTRACT.md.
- Pocket 1 owner control: `misfire` (default Off) + `misfire_daily_limit` (default 5, separate) in tejas_choice_settings via PUT /api/admin/choice/jee-main (left out = unchanged); door A adds `"misfire": true` only while On (all Off = 404 as before). Super Admin › Student Choice › Misfire Mock section + its own stats.
- Pocket 2 making: door C mode "misfire" (counts 0–25 each, chapters by name) in tejas/misfire_mock.py; pool = his open P/C/M MCQ + numerical entries (JEE Main + BITSAT), deleted papers out, same question once (Student Choice copies too); copies from the sealed pack he saw; exact 5 sentences; same key = same mock, other body 409; own day count `{user}:{day}:misfire`; "Misfire Mock #n" numbered once by the saver.
- Pocket 3 running: private paper in tejas_choice_papers (mode/test_kind misfire), +4/−1/0, P→C→M, MCQ first, minutes shared with Student Choice; out of rank, class, compare, Dream, Misfire list and chapter report.
- Pocket 4 after the result: right answers of a fresh attempt move his original entries to fixed (fixed_by attempt), once per attempt (tejas_misfire_mock_results); wrong/left untouched; retry changes nothing and has no card; results carry `misfire: {understood, total}`; unopened results settle when he opens Misfire.
- Pocket 5 lists: GET /api/my/misfire/mocks?page= (app + website, newest number first), GET /api/my/misfire/mock-home (website tab).
- Pocket 6 website: Misfire › Mock tab (only while On; ?tab=mock), setup with counts, chapter chips, live total/minutes, list cards with Start/Resume/Result; paper page "Maange X, mile Y"; result "Samajh gaya n / m" card + no-rank tab; history badge.
- Pocket 7 checks: misfire_iso240 115/115 (×4), misfire_adv_t1_241 91/91 (×3, testing agent), choice_iso229 91/91, choice_adversarial_t1_232 80/80, db_audit_iso194 71/71, UI walk 30/30 (desk, admin, 390 px, extra). Report: test_reports/iteration_236.json (one minor list-order bug, fixed). Real preview DB untouched (settings/papers/days/results all 0). Old unrelated failure: tests/test_start_window177_isolated.py (score_sealed no longer exists).
- Next: app team runs its end-to-end test against the preview (Phase 2); deploy only on the owner's word "deploy", then the owner turns the switch On in production.


## 2026-11-28 — JLive Command tracking on the website (preview only, NOT deployed)
- Owner: "Ceo.dashboard ne bheja aur jaldi se mujhse key le lo" + the dashboard's spec (jl.js, identify, forwarded events, server events, privacy + opt-out, referrals, marketing consent, CEO consent field + paging). Secret JLIVE_TRACKING_SECRET_KEY saved by the owner (backend).
- Frontend: jl.js snippet before </head> in public/index.html (PostHog untouched); lib/auth.js identifies students only (user.id) after applying their analytics choice, jl.reset() on sign-out; lib/track.js forwards rank_tool_open/mission_share/contacts_pick/pdf_download under registry names (POST /api/events unchanged, page_open not forwarded); sign-up: four unticked update boxes + analytics notice; /privacy "Usage analytics"; Profile: Invite friends (link, Copy, WhatsApp → share_sheet_opened {target whatsapp, from profile}) + Privacy card (Share usage analytics, per-channel updates).
- Backend: tejas/jl_track.py (fire-and-forget, 2 s, one retry with the same event_id, students only, skipped when opted out); account_created {method, exam 'jee', ref}, login_succeeded, attempt_started (Start + Begin now, one uuid5 per attempt), attempt_submitted (one per attempt), preflight_failed {set_id, reason}; tejas/me_prefs.py: GET /api/me/preferences, PUT /api/me/analytics, PUT /api/me/marketing-consent, GET /api/me/referral (validated, cached on the profile); sign-up stores marketing_consent + signup_ref; session user carries `analytics`; CEO /students + /students/{id} gain `consent`, sort tie-break by id.
- Owner decisions taken: privacy text says "no advertising trackers" (not "no third-party trackers", because PostHog also loads) and "Profile > Share usage analytics" (no Settings page exists). Skipped by design: paid packs (not launched), GA4 (needs the Measurement ID).
- Tests: jl_track242 48/48, jl_adv_t1_243 52/52 (testing agent), UI ui242 25/25 + ui243_t1 31/31, regressions misfire_iso240 115, choice_iso229 91, db_audit_iso194 71. Report: test_reports/iteration_237.json. Collector mocked/blocked in every test; real preview DB untouched.


## 2026-11-28 — JEE Main chapter-wise time by the ratio (app list A4 / B3; preview only, NOT deployed)
- Owner order (app list, 28 Nov): Student Choice → chapter-wise time (A4) → "Meri details" (A16) + class_level (A6) → series leaderboard (A9). Matched waits for the owner's AITS tags.
- Rule: Physics 2.4, Chemistry 1.6, Maths 3.2 min a question, sum rounded up, 180 at most (same rates as Student Choice). JEE Main chapter tests only; BITSAT, mocks, PYQ, AITS untouched. Competition chapter tests keep their published window.
- tejas/chapter_time.py: chapter_minutes, apply_ratio (marks minutes_rule='ratio-v1', keeps minutes_before_rule, revision+1, guarded so parallel servers write once, skips and logs bad sets), apply_ratio_once (server start, once per DB, mark tejas_migrations _id 'chapter-time-ratio-v1' state done; later tests from other paths keep their own time). chapter_books.py: new JEE Main books give each chapter its own ratio time and the mark. ChapterBookStudio: book line + publish dialog show the chapter time range.
- Preview: 78 JEE Main chapter tests changed (50 q: Physics 90→120, Maths 120→160, Chemistry 70→80); 94 BITSAT at 60. Running attempts keep their clock. Production changes on the next deploy (first start).
- Tests: chapter_time244 13/13, chapter_time_edge_245 18/18 (testing agent, report iteration_238 — 4 minor items + 1 UI item, all fixed), UI ui_chapter_time244 12/12 (student list + paper page, desk + 390 px), ui_book_time244 8/8 (owner book page), regressions choice_iso229 91, misfire_iso240 115, jl_track242 48, db_audit_iso194 71, choice_adversarial_t1_232 80.
- Note: the JLive Command collector answers 403 to browser events sent from the preview address (seen in a walk before the collector was blocked in tests); live jeelive.ai still to be checked in the dashboard's Live event debugger.

- Next: deploy only on the owner's word "deploy"; then verify in JLive Command → Connect → Live event debugger.


## 2026-11-29 (17:15 UTC) — Master guide after the app's three evening files; no application code changed, nothing run, nothing deployed
- New: memory/MASTER_GUIDE_BAKI_KAAM_AUR_APP_SYNC_2026-11-29.md (status board, six differences app vs website, steps K0-K8 to close Phase 1, Phase 2 / 3 pockets, what a deploy would write on live, owner's decisions, paste-ready reply for the app in part 8).
- Saved word for word: memory/APP_RANDOM_SAWAAL_HANDOFF_V2_2026-11-29.md, memory/APP_TAGS_PIPELINE_HANDOFF_V2_4LEVELS_2026-11-29.md, memory/APP_2027_JAN_ATTEMPT_NOTE_V2_LEVELS_2026-11-29.md (raw copies in /root/app_notes/2026-11-29b; the download links themselves are saved nowhere).
- Notes added on top of memory/WEBSITE_APP_GUIDE_LEVELS_TAGS_SUPPLY_2026-11-29.md (parts 2.3 / 2.4 superseded for the app) and in plan/plan.md part 0.
- tests/levels_iso271.py (never run): the line that dropped its test DB is removed on the owner's word; keep_db() writes the DB's name to /root/p2/kept_test_dbs.txt. Still to fix before its first run: output path under /tmp, datetime.utcnow.


## 2026-11-29 (20:30 UTC) — Owner's answers recorded; the app's High chance note found and saved; live read signed out. No application code changed, nothing run, nothing deployed
- memory/PRD.md: new top block (the owner's five answers, his words on the 150 / Matched mocks / WBJEE + JEE Advanced, what live holds, the open question of live's database). The 14 status blocks of 13-16 Nov moved unchanged to memory/HISTORY.md (PRD 691 -> about 590 lines).
- Saved word for word from GitHub branch App: memory/APP_HIGH_CHANCE_HANDOFF_2026-11-29.md, memory/APP_WEBSITE_WORK_LIST_V2_2026-11-29.md (raw copies in /root/app_notes/2026-11-29c/).
- memory/MASTER_GUIDE_BAKI_KAAM_AUR_APP_SYNC_2026-11-29.md: new part "00" on top (owner's answers, corrections, live's status, four tasks that were in no phase); High chance lines and part 8 brought up to date. Copy before the change: /root/app_notes/2026-11-29c/MASTER_GUIDE_v1_backup.md.
- plan/plan.md part 0: one pointer line.
- A read-only question on live's database was sent to the deployer; the owner had not asked for it. Its answer: it could not resolve any deployment from this project ("v3 deployment not found"), so nothing was read and nothing is known.



## 2026-11-30 (17:10 UTC) — Owner's 3 pockets: made-paper tags, highlight cards, app server key (preview only, NOT deployed)
- Pocket 1 (tejas/question_tags.py): the tags door answers for papers students make (tejas_choice_papers: choice, misfire, high_chance, and old ones without test_kind) under their own id and question ids, joined at read time to what each question was copied from (source_question_id; items before Start; a High chance copy by source_hc_id → its tags-sheet tag as `concept`). Same switch and 404 rules. build() split into card_items()/hc_items()/made_paper()/answer(); sets and Matched papers answer as before.
- Pocket 2: `cards` (0-2 a paper) made from published Matched pointers: cards_for()/highlight()/shift_words(). Website UI: PaperCards under the Score (components/analysis/QuestionTags.js, Overview.js, questionTags.css); lib/questionTags.js reads the door once a paper (useQuestionTags unchanged, new usePaperCards). QuestionNotes: <p> → <div class=qt-note> (fixes a div-inside-p warning).
- Fixed on the way (testing agent iteration_303, older bug): misfire_mock.pool_of KeyError('set_id') when a student had Misfire entries from a High chance mock (Misfire Mock 503, Mock tab 500). Items without set_id/question_id are skipped.
- Tests (isolated DBs only): tags_made_iso304 29/29, tags_made_adv_t1_304 21/21 (testing agent's), ui_tags304 15/15 (desk + 390 px), regressions chapter_iso275 41/41 (its Student Choice 404 line moved to the new suite), matched_students_iso290 42/42, changed150_iso278 51/51, phase2_adv_t1_278 30/30, levels_iso271 63/63, high_chance_iso277 135/135, misfire_iso240 115/115, misfire_adv_t1_241 91/91, ui_chapter275 24/24.
- App note: memory/APP_ANSWER_UPDATE_2026-11-30_pockets.md (new answers + 4 corrections to APP_ANSWER_FULL: 6.3, 6.4, 9.3, 7.2 Dream meter).
- Pocket 3: APP_SERVER_KEY saved by the owner through the secure card (test + live slots). Checked without printing it: the running backend has it (24+ characters); phone.app_server() trusts the right key with the student's address and ignores a wrong or missing one. The same key must be in the app project.



## 2026-11-30 (19:05 UTC) — Owner's 30 Nov pockets + app sync pack (preview only, NOT deployed)
- Time: Student Choice and Misfire Mock `rules.minutes = min(180, ceil(P×2.4 + C×1.6 + M×3.2))` (tejas/choice.py CAP; frontend lib/choice.js CAP + capped minutesFor/share).
- No daily limit on Student Choice and High chance (choice.CEILING 100 only stops a runaway client, 429); home `daily_limit: null`; owner screens show "No limit"; old bodies with daily_limit accepted and ignored (Choice and High chance, -1000..1000). Misfire Mock keeps its own limit (5). Fixed: reserve() DuplicateKeyError race (two first requests of a day with different keys gave a false 429) — retries the update once without upsert.
- PYQ / BITSAT: a question with no level counts as Medium (`difficulty: moderate`, `difficulty_source: none`, app `level: medium`), `difficulty.medium {count, have, need}` replaces "Not rated"; Difficulty.js shows a2-difficulty-medium (analysis_build.py, analysis_api.py by_level fallback).
- Dream College: a full-length Matched paper counts (dreams.is_full), never a rank; Results.js copy updated.
- Class 11 / 12 tabs on JEE Main chapter-wise (components/exams/ClassTabs.js, ExamSection.js per_page 100 for one subject).
- AITS friend compare: GET /api/series/all-india-jee/compare?with=<handle> (series_streak.py; route contract), FriendCompare.js + "Compare" on SeriesBoard rows.
- Store review account: POST/DELETE /api/admin/students/{id}/review-account (test_accounts.py; 409 when the student already asked for deletion); such an account's self-delete answers 200 and signs out but is never deleted (account_delete.py). AdminStudents.js button + chip. B and C not marked yet (owner).
- Tests (isolated DBs, all dropped afterwards): pockets_iso305 30/30, pockets_adv_t1_305 31/31 (testing agent), ui_pockets305 60/60 (desk + 390 px), choice_iso229 91/91 (twice; its random-draw flake made deterministic), choice_adversarial_t1_232 78/78, choice_shuffle_iso269 90/90, choice_shuffle_adv_t1_270 59/59, high_chance_iso277 135/135, misfire_iso240 115/115, levels_iso271 63/63, matched_students_iso290 42/42, series_board_iso272 22/22, account_iso273 21/21, tags_made_iso304 29/29. Report /app/test_reports/iteration_305.json.
- App sync pack: /app/handoff/website_to_app/ (README, 01 corrected 42-line reply, 02 formats, 03 owner decisions + app's 30 Nov evening answers, 04 checklist, 5 Excel templates checked by the website's own readers, 7 JSON samples from the website's code; one real preview card M01-Q58 copied read-only into a test DB). Generator: backend/tests/sync_pack305.py, samples: tests/namuna_tags305.py, tests/namuna_matched305.py.

## 2026-12-01 — Score 200 (Bloodline + Wing Fire), preview only, NOT deployed
- Backend: tejas/t200_read.py (PDF), t200_meta.py (Wing Fire text / Bloodline Excel), t200_check.py (reconcile + release checks), t200_engine.py (recipes, generation, rotation), t200_store.py (4 MB resumable upload, dry run, Lagao, crop job), t200_papers.py (frozen original + weightage papers, UUID question ids, printed id in source_evidence), t200_admin.py (/api/admin/score200…), t200_student.py (/api/score200/home, /{series}, /{series}/weightage). Excluded from rank / Dream / class stats.
- Frontend: /score-200 hub and /score-200/:series (features/score200/, score200.css), Home card "SCORE 200" (NEW), Super Admin › Score 200 (features/admin/score200/: PDF aur Dry run, Mocks aur Crop + gallery, Recipe aur Samples, switches).
- Tests (isolated DBs, dropped): t200_iso306 54/54, t200_wf_iso306 18/19 release checks (WF-06-23 figure in PDF, not in text: 598 vs 597, owner review), ui_t200_306 36/36 desk + 390 px. Wing Fire keys 1,800/1,800 with the current reader.


## 2026-12-01, 06:40 UTC — Score 200 v2 + High chance via the main upload machine (preview only, NOT deployed)
- Owner's words: "Weightage Precised Mocks" is the name; website exactly like the app screenshots; BITSAT below Score 200; he uploads the real PDFs himself; High chance and Score 200 must use the main upload machine to process and cut; "take all decisions, small perfect pockets".
- Pocket A (look): parts.js Stats "Target"; Score200Series.js Weightage box (recipe chips, next mock preselected, "Create my mock · Mock 02 recipe", request_key per tap), phase headings 2-6 ("Phase 2 · Fluency" + "05–08"), row subtitle with the phase name, "Your Weightage Precised Mocks"; Score200Hub.js BITSAT part (useExamStructure('bitsat') sections + Results & history + All, hidden when BITSAT is hidden); HomeParts.js BITSAT tile removed (Score 200 tile takes its place; /exams/bitsat untouched); t200_papers title "Bloodline · Weightage Precised Mock #n · Mock 07 recipe".
- Pocket B (High chance): high_chance.py machine_tests_of (JEE Main sets with book_import_id that hold the subject), POST /api/admin/high-chance/{exam}/{subject}/add-test (same once-each rule, revision check, audit "High chance list: machine test added"); add_upload and add_test share _join; HcAdmin.js "Upload machine ke tests" panel + link /super-admin/exam/jee-main; old upload form removed, old uploads listed as "Purane uploads". Fix during test: useRef import kept (TagsSheet uses it).
- Pocket C (Score 200 + main machine): measured, the main machine's page reader reads 4 of 1,800 Score 200 questions (it takes ID-headed pages as instructions), so Score 200 keeps its own reader and upload. NEW t200_machine.py: the main machine's cutting engine (book_pdf.run, PDF Engine 2.0 sandbox) cuts every question again; agree = same printed boxes, pictures inside their box, no dark pixel of the box outside the picture (option letter and borders left out). t200_check: hold kind 'machine', summary.machine, 8th release check; t200_store: runs it in the dry run; T200Import.js shows the line. Measured 1,800/1,800 agree in both series (~45 s each).
- Score 200 request_key: POST /api/score200/{series}/weightage {mock, request_key}; same key = same paper (claim doc in tejas_t200_keys; a refused or stopped try frees the key; 90 s takeover).
- Tests (isolated DBs): t200_iso306 55/55, t200_dna307 bloodline 6/6 + wingfire 6/6 (24 x 5/5 samples, route/seconds/2025 on 1,800), t200_wf_iso306 19/20 (WF-06-23 only), t200_machine308 7/7 (no DB), hc_machine308 13/13, high_chance_iso277 135/135, ui_t200_306 43/43 + mob 20/20, ui_hc277 46/46. Engine: 24 recipes x 20 seeds valid, both series (/root/p2/t200/r_all_*.log).
- App: its note memory/WEBSITE_SCORE200_NOTE.md (branch App) read; name map added to handoff/website_to_app/05_SCORE200_CONNECTION.md section 2a.


## 2026-12-03 — NEET Life guide and JEELIVE screen atlas (documents and test-only scripts; JEELIVE app code untouched)
- `backend/tests/screens316.py` (TEST-ONLY): screen atlas runner over isolated worlds 305, 291, 277, 309, 314, 306, 227, 207, 207u, write, gaps, preview, neet, 305f; flows keep the same numbers on phone and laptop.
- `backend/tests/pockets_iso305.py`: sample series attempts now carry `started_at` like real ones (its suite 30/30 after the change).
- `/app/memory/neet_life_guide/`: 8 guide files, `make_index.py`, `screens/` (593 pictures + manifest), three NEET Life Home designs (`07_theme_designs_final.json`, measured WCAG contrast).
- A design subagent briefly overwrote `/app/design_guidelines.json`; restored to the committed JEELIVE version (identical to HEAD), NEET proposal moved to the guide folder.


## 2026-12-03 — High Chance 900 Phase 1 (preview only, not deployed)
- New `backend/tejas/hc_pdf.py` (registered in `server.py`, `route_contracts.py`): GET/POST `/api/admin/high-chance/{exam}/pdfs/{book|upload}/{id}/remove`, POST `.../restore`, POST `.../pdfs/book/{id}/add-all`; collection `tejas_hc_pdf_removals`; audits "High chance PDF removed/restored".
- `high_chance.py` (additive): `removed_pdfs` and `with_pdf` in the owner page, removed uploads hidden and not joinable, a sawaal removed with its PDF cannot be put back alone, tests of removed HC PDFs never list or join (`gone_books`). `book_imports.control`: "remove" refused for HC PDFs (409, points to Hatao).
- Frontend: new `components/highchance/HcRemove.js`; small hooks in `HcMachine.js`, `HcAdmin.js`, `HcParts.js` (`onStale`), `PickList.js` (list reloads on "List dobara kholo"), `lib/highChance.js` (BOX names), `AdminHighChance.js` (~300), `highchance.css`.
- Tests (isolated): `hc_remove318.py` 87/87, `hc_remove318_t1.py` 34/34 (testing agent), `ui_hc_remove318.py` 23/23, `hc_where317.py` 29/29 (pocket 1 map, 34 places); regressions all pass (HC 277/311/t1_311, Choice 229/269/276, Misfire 240, T200 306, Attempt 264, Series board 272, Book publishing 170, Library AITS 180, Pockets 305, Analysis 195, Levels 271, UI 277 48/48, UI 311t1 15/15). Known old failures, unchanged: hc_machine308 (superseded 1 Dec), get_ready_iso189 1/9 (same on 29 Nov).


## 2026-12-03 — High Chance 900 Phase 2 (preview only, not deployed)
- New `backend/tejas/hc_chapters.py` (GET `/api/admin/high-chance/{exam}/chapters?subject=`: chapter rule, counts, "Chapter nahi diya", near names), `hc_sheet.py` (GET `/api/admin/high-chance/{exam}/{subject}/tags-sheet`; upload helpers prepare / settle / remember; collection `tejas_hc_sheet_marks`), `hc_switch.py` (PUT `/api/admin/high-chance/{exam}/chapterwise`, `allowed(u)`); registered in `server.py`, `route_contracts.py`.
- `high_chance.py` (additive): owner page `chapterwise`; tags upload id first, dry run adds `warning` and `left_out`, an unedited downloaded sheet changes nothing; new joins store the chapter-wise test's chapter. `hc_pdf.py` add-all the same.
- Frontend: new `components/highchance/HcChapters.js`, `HcSwitch.js`; hooks in `HcAdmin.js`, `AdminHighChance.js`, `highchance.css`. Excel sample `High_chance_tags_namuna.xlsx` + `COLUMNS.md` with the id column.
- Tests (isolated): `hc_chapters319.py` 54/54, `hc_chapters319_t1.py` 34/34 (testing agent), `ui_hc_chapters319.py` 20/20; regressions all pass (list in `/app/memory/hc900/PHASE2.md`). Known old failure unchanged: get_ready_iso189 8/9.


## 2026-12-03 — High Chance 900 Phase 3 (server) + Chapter Gaps (preview only, not deployed)
- New `backend/tejas/hc_weight.py` (pure weightage share), `hc_cw.py` (GET `/api/high-chance/chapters`, POST `/api/high-chance/chapterwise/review`, POST `/api/high-chance/chapterwise/papers`; `seen_all`, `method_of`), `hc_syllabus.py` (NTA JEE Main 2026 units), `hc_gaps.py` (GET/PUT `/api/admin/high-chance/{exam}/gaps`; settings `gap_few`); registered in `server.py`, `route_contracts.py` (64 KB body for the two chapter-wise POSTs).
- `high_chance.py`: `paper_id()` and `store()` taken out of `make_paper` unchanged; chapter-wise mocks saved through it (mode `weightage` / `chapter_pick`, additive `chapters`, `more`, `asked`).
- Frontend: new `components/highchance/HcGaps.js`; `HcAdmin.js` renders it under the chapters card; `highchance.css` gap styles.
- Tests (isolated): `hc_weight320.py` 14/14, `hc_cw320.py` 63/63, `hc_gaps320.py` 24/24, `hc_cw320_t1.py` 27/27 (testing agent), `ui_hc_gaps320.py` 18/18; regressions all pass (list in `/app/memory/hc900/PHASE3.md`). Known old failure unchanged: get_ready_iso189 8/9.


## 2026-12-03 — High Chance 900 Phase 4 (student screens) + coverage bar (preview only, not deployed)
- New `frontend/src/lib/hcChapterwise.js`, `components/highchance/cw/` (CwDoors, CwPage, CwChapters, CwCount, CwPick, CwReview); `features/HighChance.js` shows the doors and the "..% list dekh li" bar only when open; `highchance.css` styles.
- Server: `tejas/hc_cw.py` GET `/api/high-chance/chapterwise/open`, chapter `ids`, 409 (not 422) when the list shrank under a review he saw; new `tejas/hc_coverage.py` GET `/api/high-chance/coverage`; registered in `server.py`, `route_contracts.py`.
- Tests (isolated): hc_cw320 67/67, hc_cw320_t1 27/27, hc_cov321 18/18, ui_hc_cw321 64/64, ui_hc_cw_t1_321 76/76; 25 API suites + 5 UI walks pass (list in `/app/memory/hc900/PHASE4.md`). Known old failure unchanged: get_ready_iso189 8/9.


## 2026-12-03 — Phase 5A High Chance "Poori PDF, AI se" (preview, not deployed)
- Fixes live empty-list problem: one upload button; AI reads every page (4/step, 600 pages/day own allowance, resumes), joins questions/keys/solutions, official NTA chapters, crops into private pictures, adds to the subject list; unusable kept in "Theek karo" with reason. Main book machine unchanged except one hand-over. Details: memory/hc900/PHASE5A.md.
- Phase 5 server door `/api/high-chance/my-mocks` (hc_mine.py, 31/31) built earlier; its screen not built yet.



## 2026-12-04 — High Chance "Machine se kaato" + two buttons + Tag Bank (preview, not deployed)
- Owner: AI must not be compulsory. Upload now has two buttons: "Machine se kaato" (free, label books PHY-001…) and "AI se padho". New `tejas/hc_label_read.py` (pure reader), `tejas/hc_label.py` (worker + "AI se padho" on the same PDF when the machine did not understand it), `tejas/hc_tagbank.py` (owner's Tag Bank .xlsx by label: chapter/topic/score, dry run then Lagao, book choice when labels repeat). Samajh-card + labels in "Theek karo" on the row.
- Owner's real Physics PDF: 300 sawaal / 300 key / 300 solution, 300 ready, no AI, ~2 min; real Tag Bank fills the 35 chapters the book does not print → all 300 with chapter, topic, score, level. Independent review `/app/test_reports/iteration_325.json` (1 HIGH + 9 minor) fixed and re-run. Details and every suite total: `/app/memory/hc900/PHASE1_MACHINE.md`.



## 2026-12-04 — Solution during a paper + Mere mocks + Matched whole database + "Theek karo" fill + AI pages a day + app pack v7 (preview, not deployed)
- Solution (Phases 6–8): server doors `/api/attempts/{id}/solution*`, owner `/api/admin/solution*`.
  - Rules: one sheet per question (`already_seen`), a lock with mark-only saves, the paper clock stopped, 5 h − paper time in total.
  - Submits: `{auto:true}`/`{manual:true}`; old phones protected via `past_deadlines`.
  - Results flags. A Mistake retry drops `live_solution`.
  - Website button/sheet as a portal, no confirm, the plan's states, Clear off, next question after 10 min, the result note and filter, and the owner page.
- Mere High Chance mocks screen (HcMine.js).
- Matched whole database:
  - Yaad cards over the 7 sections. Bank matcher: Opus 5.5 `claude-opus-5-5` + GPT second checker, 38–51, five checks.
  - Owner tabs Yaad / Poora database. Publish into the same /matched docs with headline, question_key, rung, score, locations, up to 4 per question.
- High Chance "Theek karo" inline fill (hc_fix.py) and owner-set AI pages a day (default 600).
- App pack `docs/app_reply_v7`: guide, 34 real JSON samples, screens, MESSAGE_FOR_APP.md.
- Tests:
  - solution326 47/47, solution_adv_t1_328 14/14, bank327 29/29, hc_fix328 15/15, app_pack328 6/6.
  - Regression chain reg328 all pass (get_ready_iso189 8/9 known, same as before).
  - Browser ui_sol328 67/67 (desk/390/340).
  - Independent review `/app/test_reports/iteration_328.json`: 1 HIGH (manual submit near an old end time) and 5 minor, all fixed. Not fixed: the owner bank list slowness (P2).


## 2026-12-06 - Header QUIZ orb (desktop / laptop only)
- Owner: "Bilkul neeche wali patti jaisa" - on desktop / laptop the header's Rapid Fire item is now the bottom bar's orb (dark blue circle,
  spinning glowing diamond, gold "QUIZ" exactly below), in the same place inside the nav pill. Tablets (iPad incl. iPadOS "Mac", Android
  tablet, any width) keep today's RAPID FIRE button; phones unchanged (bottom bar orb untouched).
- Code: lib/rapidFire.js `HEADER_ORB = !ANDROID && !APPLE` (device, not width: an iPad sideways is >1024px, an iPhone sideways >768px);
  Shared.js HeaderNav picks the orb or the old button; BottomTabs.js RapidFireMark gained `orbId` (default keeps bottom-tab-quiz-orb);
  rapidfire.css block "Header QUIZ orb": fixed 36px box (pill's shortest link is 37px below 1024px), orb 32px, gem 15x26, QUIZ 10px,
  reduced-motion stops the spin. Link, title, aria-label, same tab - unchanged. New test ids: header-quiz-orb.
- Tests: ui_header_orb.py 153/153 (laptop/desktop/1024/900/800/768/Mac Safari orb; iPads upright + sideways, Android tablet both ways,
  iPhone sideways keep the old button; phones keep the bottom orb; header AND nav pill heights unchanged; one line; spin; reduced motion;
  same-tab click). ui_rapid_mid 96/96 (desktop rows now expect 'orb'), rapid_web 81/81, rapid_ios 111/111, rapid_warm 38/38, quiz313 17/17.
- Test kit fix: signin_walk_kit's `**/api/**` route aborted the app's /api/arena navigation -> now route.fallback(). Safari notices from the
  pre-existing tribeapp.pro analytics (index.html since 2026-11-28) are noted as third-party, not app errors.


## 2026-12-06 - Two small Safari fixes (owner: "Fix")
- Apple card (Google Play badge on iPhone / iPad, switch On): appfirst.css `.apple-rapid-card h2, p { text-wrap:balance }`. 390px before:
  "...Android par" / "hai." and "...par chalta" / "hai."; now "JEELIVE.AI app abhi" / "sirf Android par hai." and "Rapid Fire aur baaki
  sab" / "yahin website par chalta hai." (320/375/390); 430px and iPad one line as before. Words unchanged. Safari < 17.4 ignores it.
- PIN boxes: App.css `.phone-auth-card .field input[inputmode="numeric"] { font-size:16px }` -> PIN + Confirm PIN on /login, /signup,
  /forgot-pin 14px -> 16px (iPhone Safari no longer zooms in on tap). Box heights unchanged (47px phone / 44px desktop). The global
  `.field input` 14px (every other form), the phone box (19-20px), staff email/password and the pop-up are untouched.
- Proof: /root/p2/probe_auth_apple.py (read-only, WebKit, 320/375/390/430/iPad, before + after). Regression: ui_signin_pop 295/295,
  rapid_ios 111/111, af314 80/80, ui_signout_home 105/105. af_bridge314 leaves its DB: this run's tejas_isolated_book170_1c045233 dropped.


## 2026-12-06 - SEO Phase 1, pockets 1-5 (owner: "Plan v2 ka Phase 1, chhote pockets mein"; details hc900/SEO_PHASE1.md)
- assetlinks: frontend/public/.well-known/assetlinks.json (owner's exact body, package com.emergent.jeelivemobile.kt2g15).
- Live bug (deployer RCA): scripts/prerender.js never read frontend/.env, so the 50 published guides were never prerendered or in
  sitemap.xml. Now dotenv (existing values win) + a log line when the URL is missing. Production-like build: 65 pages (50 guides).
- Backend tejas/seo_pyq.py (+ route_contracts, server.py): public PYQ data from Matched › Real papers readings (nothing read twice),
  quality gate, owner switches tejas_site_flags 'seo' (both Off), pictures at /api/media/pyq/... (WebP, public cache).
- Frontend: src/seo/pyqMarkup.js (shared markup, KaTeX, Quiz JSON-LD), prerender PYQ pages + sitemap + build/katex, PyqPublic.js routes,
  Head.js / AppFirst.js allow the new paths, seo.css .pyq-*, Super Admin home card SeoPyqSwitch, PYQ hub links a paper once built.
- Tests: seo_pyq_api 32/32, gate 12/12, build check 164/164, walks 39/39 + 46/46 (x2), af_ui 80/80. Testing agent iteration_339.
- Live facts (counts only): Yaad cards do not exist on live; Matched reals 2250 rows, 61 already read.


## 2026-12-06 — app's "rf v1" reply (Rapid Fire in the browser) handled on the website side
- R2: RapidFireCard line (Home + Landing) → "Rapid Fire khelo — apne JEELIVE.AI mobile number aur PIN se sign in karo." (preview; live on next publish).
  Tests ui_rapid_web.py / ui_rapid_ios.py / ui_rapid_web_t1.py updated; rapid_web_ui.sh walk 81/81 (6 devices). No other file touched.
- R1 unchanged; R3 keep https://jeelive.ai/; R4 live codes without sign-in all 401 (ours + app's); signed-in check waits for the app's TEST account.
- Notes: memory/APP_RF_V1_REPLY_2026-12-06.md; reply for the owner to paste: docs/app_reply_rf_v1/MESSAGE_FOR_APP.md.
- Queued next (owner): SEO pocket 6 "Try It Free", then pocket 7 "Chapter PYQ Pages" (hc900/SEO_PHASE1.md).


## 2026-12-06 — SEO Phase 1 pocket 6a "Try It Free" (preview; live on the owner's next publish)
- PYQ question pages: tap an option (or type a number for a numerical) -> "Correct!" / "Not this one" with the answer, then the solution opens.
  One try per question; nothing sent or saved; works on the built page and in the app; the solution stays in the HTML for Google.
- Files: src/seo/pyqMarkup.js (buttons, number box, verdict line), new src/seo/pyqTry.js, features/PyqPublic.js (document listener + carry-over), seo.css.
- Tests: new tests/seo_pyq_try_walk.py 37/37; pyq_walk 39/39, t1_pyq_walk_adv 46/46, t1_seo_pyq_build_check 164/164. Test DB dropped.
- Live check 6 Dec after the owner's publish: assetlinks 200 application/json byte-identical; sitemap 65 URLs with 50 guides; Rapid Fire card line live.


## 2026-12-07 — Rapid Fire browser LIVE (app) + website R4 on live
- App LIVE 7 Dec 01:28 IST. Website live checks 11:04 IST: assetlinks 200 application/json byte-identical, card line + arena link in the live
  bundle, Dream/Mission 401 without sign-in.
- R4 with the owner's TEST account (secure keys RF_TEST_MOBILE / RF_TEST_PIN): sign-in 200, /api/dream 200, /api/mission/me 200, sign-out 200
  (11:19 IST). Reply: docs/app_reply_rf_v1/R4_FOR_APP.md. R5 (real iPhone Safari + real laptop) is with the owner. SEO paused till evening.


## 2026-12-07 — SEO Phase 1 pockets 6b, 6c, 7, 8 (preview; owner gave full authority to continue)
- 6b students line (>=30 first attempts, staff/test left out), 6c quiet sign-up card after 3 tries (signed-out only), 7 chapter-wise
  subject + chapter pages with honest "how often" (fully tagged papers only), 8 /how-we-check + Report a mistake (mailto) on every solution.
- Tests: stats 12/12, invite 25/25, chapter 34/34, trust 28/28; regressions build 164/164, try 37/37, pyq_walk 39/39, adv 46/46,
  adversarial 51/51, api 32/32. Runner tests/runners/seo_pyq_build_walk.sh. Details hc900/SEO_PHASE1.md.

## 2026-12-07 — SEO Phase 1 pockets 9, 10, 11 (preview)
- 9 IndexNow: hourly cron 'seo-indexnow' (:07, Asia/Kolkata) -> POST /api/cron/indexnow reads the LIVE sitemap and sends only new/changed
  jeelive.ai addresses; fail closed (sends only when FRONTEND_URL host is jeelive.ai / www / *.emergent.host). Secret checked before the
  body (http_limits CRON_KEYS, same as maintenance). Owner line + "Abhi bhejo" in the Google-pages card. Key file in frontend/public.
- 10 Super Admin "Search se students" card (7/30/90 din), counts from saved signup_source; strict search-engine hosts.
- 11 Paper pages "Save as PDF (free sign-in)" -> browser print of the whole public paper (no server cost).
- Independent test iteration_340: no critical; hardening applied (cron 401 first, fail-closed live(), strict Google/Yahoo hosts, trailing
  slash, stale-fetch guard, IndexNow error line, 40/44px period buttons). Tests: seo_indexnow_api 29/29, seo_students_api 13/13,
  t1_seo_p9_p10_adv 46/46 (made time-of-day proof), seo_admin_cards_walk, t1_seo_p11_walk, t1_seo_p11_pdf, seo_pyq_pdf_walk 26/26.

## 2026-12-07 — Rapid Fire with no sign-in wall, Phase 1 website half (preview; dormant until the app team says LIVE)
- tejas/rapid_fire_link.py: GET /api/rapid-fire/connect (top-level bounce -> registered return address with a 60 s one-time code, or
  guest=1 for visitors/staff; prompt=login|signup via the normal sign-in and /rapid-fire/continue), POST /api/rapid-fire/exchange (PKCE +
  APP_SERVER_KEY in X-JL-Relay, code spent once, soft-used + TTL), POST /api/rapid-fire/check (<=500 link ids, 32 KB body), sign-out notice
  to {JEELIVE_APP_API}/rf/website-signout (sha256 ids, reason, key header, retries 0/2/10 s). Codes/links stored only as SHA-256.
- Hooks: logout, another sign-in in the same browser (browser requests only, after a correct PIN/password: earlier session revoked),
  PIN change, Forgot PIN, owner PIN reset, block, delete. Env RAPID_FIRE_RETURN_URLS. Referrer-Policy no-referrer for /api/rapid-fire/.
- Owner switch (Super Admin home, default Off) changes only the Rapid Fire card words. App-team message: docs/app_reply_rf_v2/MESSAGE_FOR_APP.md (18 points).
- Tests: rapid_fire_link_api 47/47, rapid_fire_link_adv 42/42, ui_rapid_fire_link 32/32 (iteration_341), auth regressions 145/145.
  test_iter154 / test_iter161 were already stale (Nov profile fields), not regressions.


## 2026-12-07 — Super Admin Mock 5 / Mock 7 held by a storage read (live RCA by deployer, fixed, redeploy queued)
- Live cause (read-only RCA): book "1 to 20 bits mocks" (BITSAT, bucket jeelive-jeelive-ai): Supabase answered a transient 403 (Mock 7,
  5 Dec ~19:27 UTC) and 530 Cloudflare edge (Mock 5, ~20:42 UTC) on crop reads during publish (publish_ready -> publish_validated ->
  validate_refs -> render_crop -> get_object -> sb_get). sb_get raised a plain StorageError, publish_batch held the mock permanently.
  Key fine, files exist, 18 other mocks of the book Live. Both mocks: state held, publish_requested false.
- Fix: tejas_storage TRANSIENT adds 520-527/530; sb_get: 5xx/408/429 and read-403 -> StorageWaiting 'away' (book waits, retries itself),
  401/402/540 -> 'blocked', other codes -> StorageError with .code. explain(): key text for 401/403 only when scope != 'away'.
  book_imports.STORAGE_NOTE + mock_problems 'storage_hold'; HeldFixer StorageRetry box "Dobara koshish karo" (owner) = book control retry,
  raw note hidden beside it.
- Tests: storage_read530 16/16 (was 2/12, exact live text reproduced), storage_read530_adv 32/32, ui_storage_retry530 12/12 (bridge
  storage_retry_bridge530, runner /root/p2/r530.sh), all storage/proof/repaint/publishing suites green, source_repaint_full251 10/10
  (Draft to Live 1311 s, unchanged).


## 2026-12-08 — small fixes pocket (preview, not published)
- Staff login (/owner-login) email + password boxes 16px (were 14px: iPhone zoomed on tap). App.css, scoped by id.
- Shared main button .ch-btn in dark mode: white text sat on --brand-text (light pink in dark, ~1.7:1). Dark only, not exam-light, not
  ghost / mx-light / ch-shuffle-open: the dark-mode main-button red gradient (#E5162A -> #CC0D20). choice.css. Light unchanged.
- Found while checking: Super Admin storage pill "waiting" (.storage-badge.warn) unreadable in dark (cream fill, white text). Dark-only fill.
- "AI-page day IST" was already DONE 4 Dec (hc_ai_read 1D.2); the ROADMAP P2 line was stale.
- Walk tests/ui_small_fixes_1208.py 16/16 (Chromium; WebKit is no longer installed in the container).


## 2026-12-08 — High Chance Phase 5 check (no code)
- "Mere High Chance mocks" + counts were already built 4 Dec (hc_mine.py, HcMine.js; hc900/PHASE6_SOLUTION.md). Re-run: hc_mine322 32/32,
  ui_sol328 73/73. The ROADMAP "Phase 5 UI not built" line was stale.


## 2026-12-08 — Speed Phase 2: first page asks its data earlier (preview, not published)
- scripts/early-reads.js: build-time inline <head> script in every prerendered page starts /api/auth/session (every page), /api/guides
  (/guides) and /api/series/all-india-jee (that page) before the app's JS; only when the build's API origin == the page origin.
  lib/api.js takes each early answer ONCE (GET, no body, within 15 s of page open); failed/late -> the app asks itself. prerender.js 1 line.
- Phone slow-4G first visit LCP before -> after (ms): AITS 4052 -> 3308, guides 3676 -> 3108, PYQ hub 4216 -> 3744, login 3184 -> 2972;
  home and mocks unchanged (already the lightest). Reports /root/p2/sp2_m_before.json, sp2_m_after.json.
- Proof: early_reads_check 32/32 (before-build 23/23); testing agent iteration_342: 145/145 incl. signed-in reloads, expired access
  token (server refreshes), sign-out, 2 tabs, owner, dark .ch-btn on 5 owner pages. Its new walks: tests/perf/early_reads_signed_in.py,
  early_reads_expired.py, chbtn_dark_pages.py, preview_anon_1208.py.


## 2026-12-08 — Matched: one-paper AI reading trial + money guards (preview, not published)
- Live RCA (deployer, read-only): 377 PYQ reals failed on 4 Dec 21:50-21:59 UTC, 2 tries each in ~0.75 s per try (the AI refused fast,
  not a real read), each burning a daily slot (1500 used); the questions and PDFs are fine (61 read before it). Reason not kept anywhere.
- Preflight on the PREVIEW (tests/matched_read_preflight.py, writes nothing): 1 real read today works: 20 s, $0.116 (header
  x-litellm-response-cost), stem/options/answer right, key agrees, checks pass.
- Guards (tejas/matched_ai.py): 3 useless replies in a row (no success between) -> Paused with a note, the rest stay queued (was: the
  whole line failed). A source-only PYQ question whose picture cannot come is never sent to the AI ('ValueError:picture'). Every stop
  keeps a short reason on the record ('why', e.g. reply:provider_response:400) + a log line. astra.py additive only: provider_failure's
  error carries .category/.status; _call(..., costs=None) reports the reply's cost; other callers unchanged.
- Trial: Super Admin › Matched › Real papers › "Ek paper padho (trial)" (MatchedTrial.js). GET/POST /api/admin/matched/trial (owner).
  Reads ONLY that paper's unread questions (queued, or failed before any read -> re-queued); no AITS card, no shortlist, no deep check,
  never kicks the main worker; same 'ai' lease (409 when busy), same daily allowance. Report in tejas_matched_settings {_id:'trial'}:
  read / failed / calls / cost $ / seconds / Google-page gate (seo_pyq.gate: ready + held reasons + miss reasons).
- Proof: matched_trial_iso1208 21/21; ui_matched_trial1208 14/14 (390 + desktop); Matched regressions iso246 84, intake266 53,
  pairs268 30, machine280 56, students290 42, held301 24 (all pass).



## 2026-12-08 — no "AI" word on student / public screens (preview, not published)
- Words only, 17 website files + 5 server files; brand JEELIVE.AI, logo, addresses, Super Admin, Content Studio unchanged. Machine-written
  solutions say "Auto-generated" (honesty note kept); series identity "Astra"; "Score 200+ with AI" -> "Score 200+". Not "JEE experts"
  (that would claim people wrote machine text). Full list: /app/memory/hc900/NO_AI_WORD.md. App note: docs/app_reply_no_ai/MESSAGE_FOR_APP.md.
- Beyond the ask: student report PDF old brand "JEEMAINS.AI" -> "JEELIVE.AI", download name jeelive-results.pdf.
- Proof: tests/no_ai_word_check.py 5/5 (guard, run before publish), ui_no_ai_words1208 60/60, testing agent iteration_343 (no bugs;
  Results 66/66), regressions analysis_iso195 62, choice_iso229 91, misfire_iso240 115, high_chance_iso277 135. Before/after pictures:
  /app/.screenshots/no_ai/.


## 2026-12-08 (late night): Matched engine Phase 1 (8 pockets) on the PREVIEW
- Exam packs, free canonical cards, owner card viewer, owner-controlled database reading, paper cards, full-database matching (exam
  wall, one-AI option), automatic gated publication ("Naya Matched students ko", default Off) with removal/undo/tombstones, student
  page kind + section counts. Record /app/memory/hc900/MATCHED_ENGINE.md. Testing agent iteration_344: 100% backend + frontend.

## 2026-12-08 (later): "Hataye hue" removed-matches log on the PREVIEW
- One owner screen listing every removed match, whole question and whole paper with "Wapas lo"; read-only GET
  /api/admin/matched/bank-removed. Tests: bank_removed_iso1208 12/12, ui_bank_removed1208 20/20, regressions green.



## 2026-12-10: Run Your Institute Phase 3 pocket 1 "Online classes" on the PREVIEW (not deployed)
- Backend tejas/institute/inst_online.py (switch "video", default Off; own collections tejas_inst_class_links, tejas_inst_class_joins,
  tejas_inst_lectures, tejas_inst_lecture_views; soft removal only). Class link for one class or the whole weekly class (with
  "no link for this class"), checked against Meet/Zoom/Teams/Jitsi/Webex/YouTube Live (https only, no home pages, odd hosts,
  control characters or dot paths). Students get the link only from /join, 15 minutes before to the end; who joined counts the
  current batch only. Recorded lectures by link (YouTube no-cookie, Vimeo, Drive preview players; Zoom opens outside), batches,
  subject, chapter, search, 30 per page; class recordings keep the class's batch and subject; a substitute teacher may add his.
  Opened / watched per student; Today (Join + new lectures), Timetable and parent page (watched in 30 days) hooks.
- Frontend features/institute/lectures/ (OnlinePage, olLive, olLectures, olDialogs, olJoin, olToday) + institute-online.css;
  "Online classes" tab. Join uses the server's clock.
- Tests: institute_ph3_online_iso 87/87; ui_institute_ph3_online 35/35 (BRIDGE_EXTRA=online_bridge_seed BRIDGE_PHONES=3);
  homework/parents/roles/today suites 213/213; testing agent iteration 352 (no critical; 1 medium + lows, all fixed and re-tested).



## 2026-12-10 (later): Run Your Institute Phase 3 pocket 2 "Lecture courses" on the PREVIEW (not deployed; production has pocket 1 only)
- Backend tejas/institute/inst_courses.py (same switch "video"): GET /online/course (subjects, chosen subject's chapters, Continue
  watching), GET /online/course/chapter (ordered playlist), POST /online/lectures/{lid}/move, POST /online/lectures/{lid}/progress
  (90% = watched, never unset), GET /online/video-info (YouTube/Vimeo oEmbed title, private-video warning, memory cache). Chapters
  group by case/space-insensitive chapter text; "Other lectures" = no or removed subject; order = pos (teacher) then added time; a
  lecture edited into another chapter goes to its end (inst_online.MOVED hook). inst_online: YouTube Live links carry inline +
  join embed (no-cookie); student lecture read has at/length; LIVE_SAY lists Meet, YouTube Live, Teams, Zoom.
- Frontend lectures/: olCourses (home), olChapter, olPlayer (YouTube IFrame API via olYT, playlist, Up next), LectureForm checks the
  link as typed + chapter suggestions; olLive: New Meet / YouTube Live / Teams / Zoom shortcuts, link type shown, weekly default,
  "Keep the live as a lecture", "Mark attendance from Join" -> AttendanceSheet prefill (saved marks win). Tab renamed "Lectures".
- Tests: institute_ph3_courses_iso 50/50, institute_ph3_courses_adv_t1 33/33 (testing agent), online_iso 87/87, online_adv 45/45,
  ui_institute_ph3_online 54/54 (stubs: Meet, YouTube iframe_api, Vimeo, thumbnails, oEmbed). Testing agent iteration 353: 2 ordering
  edge bugs + 2 low UI items, all fixed and re-run.




## 2026-12-10 (evening): plan.md Phase 1, six pockets, on the PREVIEW (not deployed)
1. No-hands reading: backend tejas/yaad_auto.py (state doc tejas_yaad_settings 'auto'), run beside the 15-minute upkeep (jobs.py).
   Free "Card banao" first, then a 100-card mixed sample by Yaad's own reader, then the machine's five checks: >= 98% of read cards
   full; Chapter-wise/PYQ chapter >= 90%; sheet level within one step >= 80% (fewer than 10 to compare = "kam data", passes);
   at most 5 of 100 stuck; key and subject never written by the reader. Fail: one more sample of new cards with the CARE prompt;
   fail again: stage "failed", reason shown, nothing more. Pass: the whole database, paced to 20 Dec (each day's share of what is
   left, inside Yaad's daily limit), new questions read by themselves, stuck cards back in line once a night after 3 AM IST (at most
   three nights). Every reading pauses while >= 20 students are mid-attempt on today's AITS paper (the AITS start window is open all
   day, so a literal "whole window" pause would read nothing). The preview (local MongoDB) reads ONE sample only.
   yaad_padhai.py: Stop codes + run "why" (owner, cap, streak, balance, provider, error, paused), per-run cap_x / pace / care /
   cap0, aits_writing(), share_today(), _may_read(). The owner's buttons and his manual sample + 10 "Theek" path work as before.
2. Money: the estimate comes from the sample's measured price; an auto run stops at 1.2x (cap0 kept on every automatic resume; the
   owner's own "Aage chalao" sets a new one). Owner "Roko" and money stops are never undone by themselves; balance stops carry on
   hourly; provider / 3-useless-replies / internal stops after an hour, at most six a day.
3. tejas/switches_once.py (server start, tejas_migrations 'switches-on-2026-12'): Run Your Institute mode all + every part On,
   "Naya Matched students ko" On, "Sirf mera hal dikhao" On, audited, once; limits untouched; later Offs stay Off. "AI wale level aur
   tags students ko" goes On once by yaad_auto when the whole database is read after a passed check.
4. Yaad status card: GET /api/admin/matched/yaad/padhai now carries `auto` (stage, note, line, five checks, cards total/full/left/
   stuck, money so far, the rest's estimate and cap, today's share, finish day, AITS writing). Frontend features/admin/matched/
   YaadAuto.js inside YaadPadhai.js (.ya-* in matched.css). Real preview sample started by itself at 15:54 UTC (4,125 cards built):
   100/100 read, 0 stuck, $10.86 (~$0.109 a card), ~25 min. It first failed "chapter 0/49": every PYQ card's website chapter is the
   label "Previous-year paper", not a chapter. judge() now compares only website chapters Matched knows (aliases / family names);
   re-judged the same sample (no new call): PASS (full 100%, stuck 0, chapter and level "kam data": the preview's sample had only
   Mocks and PYQ). Preview stage "preview": no full run there. Chapter / level checks get real data from the live site's sample.
5. Chapter Watch List: tejas/institute/inst_watch.py, GET /online/course/chapter/students (staff; teacher = his taught batches,
   manager = all; least watched first; ?only=incomplete), POST /online/course/chapter/remind (in-app notice kind "reminder" to the
   students behind, each once per chapter per IST day, atomic; undone if the notice cannot be written). Frontend lectures/olWatch.js
   under the staff chapter view; Notices shows a "Lectures" flag.
6. Parent page: this week's lectures (watched of given, not-opened by name, up to 20) via inst_online._week; student Today:
   "N lectures not opened this week" (week_lectures). lectures/olToday.js ChildLectures, ParentChild.js uses it.
- Tests: yaad_auto_iso1210 33/33, yaad_auto_adv_t1 17/17, yaad_padhai_iso1208 31/31, switches_once_iso1210 11/11,
  institute_ph3_watch_iso 24/24, institute_ph3_watch_adv_t1 14/14, online_iso 87/87, courses 50/50, courses_adv 33/33,
  ui_institute_ph3_online 63/63, ui_yaad_auto1210 24/24. Testing agent iteration 354: 1 high (preview + owner-approved sample could
  start the full run) + minors; fixed and re-run.


## 2026-12-10 (night): the "Padhai" master switch and one read / not-read toggle per type (owner: "Padhai band switch jo hamesha dikhe ... har type ke paas toggle")
- The owner learnt the reading costs ~$0.109 a card (~$450 for 4,125) and asked for a brake. tejas_yaad_settings 'auto': `on`
  (Band unless he turns it On; every site starts Band) and `skip` (types not read).
- Band blocks everything: the autopilot tick (not even the free cards), the upkeep's resume, the owner's Sample / Poora / Aage
  chalao / retry (409 "Padhai band hai"); a running run stops before its next card (why "off"). On (owner route only) resumes a paused
  run and the autopilot at once; a run stopped by "off", or by "Roko" before the switch went On again, carries on; a money stop stays.
  On when already On changes nothing (a double click never lifts a "Roko").
- Types: AITS, PYQ, High Chance, Chapter-wise, Bloodline, Wing Fire, Mocks, each with cards left and price; a card in two types is
  read when either is wanted; skipped-only cards are never picked (sample / full / some / retry) and are skipped inside a running run;
  the resume's money stop counts only wanted cards. "AI wale level aur tags students ko" only when no card at all is left. The
  autopilot never writes "done" without a passed sample (testing agent iteration 355, high, fixed).
- Backend: yaad_padhai.control() / todo_of() / types(); yaad_auto._step / _again / _finish; bank_api PUT /api/admin/matched/yaad/
  padhai/control (PadhaiControl, owner only, audited). Frontend: features/admin/matched/YaadControl.js (switch with a price
  confirm, toggles), YaadPadhai.js (buttons off while Band), YaadAuto.js ("band hai"), matched.css .ya-master / .ya-types.
- Tests: yaad_control_iso1210 19/19, yaad_control_adv_t1 21/21, yaad_auto_iso1210 34/34, yaad_auto_adv_t1 17/17,
  yaad_padhai_iso1208 31/31, ui_yaad_auto1210 34/34 (340 px, Android, laptop).


## 2026-12-10 UTC (11 Dec India): Run Your Institute hidden from students; only the owner's number 7004186276 sees it
- Owner: "remove the jeelive coaching institute option from the frontend of the student. Only one account should be able to access
  it, and that is 7004186276 ... build an option where I can just put it live for all." Super Admin unchanged otherwise.
- New mode "chosen" (Super Admin › Institutes: Off / Test accounts / Chosen numbers / Everyone) with a phone list (10 digits, up to
  20). inst_store.open_for: 'chosen' = the account's last 10 phone digits in the list. Everyone else: no top bar item, no Home
  section, every /api/institutes/* answers 404 (the frontend is driven by /api/institutes/state). Public pages need 'all' (hidden).
  Saving other settings without `phones` keeps the list; "chosen" with no number 422. Test accounts were NOT used (they are hidden
  from ranks and stats). Nothing deleted: institutes, members, parts and Super Admin's list stay.
- switches_once.chosen_once() at server start, once (tejas_migrations 'institutes-chosen-2026-12'): mode chosen, phones
  [7004186276]; the owner's later "Everyone" stays. Tests: institute_chosen_iso1211 18/18, institute_p1_iso 88/88 (expects `phones`),
  switches_once_iso1210 11/11, ui_institute_chosen1211 17/17 (340 px Super Admin, laptop chosen student, 340 + Android other student).


## 2026-12-14: PYQ Google pages no longer show the import's stand-in sentence; Lighthouse 66 explained; cleanup audit (read-only)
- Reviewer: all 46 live PYQ question pages showed "The original supplied explanation or key is shown in the source regions." as the
  solution and in the structured data. Cause: "Sirf mera hal dikhao" is On in production, so the page shows the question's own written
  solution, and the PYQ import (tools/build_jee_pyq_bundle.py) had stored that stand-in as the written solution. Fix: seo_pyq.STAND_IN is
  never given as `own`; pyqMarkup.js also drops it (a build answered by an older server) and leaves answerExplanation out when there is no
  text. The page keeps the answer key and the paper's own solution picture. Stored data unchanged, nothing deleted.
  Tests: pyq_standin_iso1214 20/20; one_solution_iso1209 31/31; seo_pyq_api 32/32; test_t1_seo_pyq_gate 12/12.
- Reviewer's "home scores 66, Head.js noindex" checked with Lighthouse 12: prod home with Lighthouse's own UA (a plain Android phone, no
  "Lighthouse" word any more) = 66 because App-first sends a signed-out Android visit from / to /home, which is noindex. Same page with
  Googlebot's UA = 100 and stays on /. Local production build of preview = 100. Head.js not changed (page list and pages ship in one build).
- Owner pasted a "find what to cut" prompt: read-only audit done, nothing cut; waiting for his yes (plan in ROADMAP top).
