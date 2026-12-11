# A2. Backend modules (generated)

Every file of `backend/tejas/` with its own first line of purpose, its size and its API prefix.

| Module | Lines | API prefix | What it is (its own docstring) |
|---|---|---|---|
| `__init__.py` | 0 |  |  |
| `abhyaas.py` | 283 |  | Matched › Abhyaas (plan 1C.4–1C.5): the owner picks one already-published JEE Main shift and it is matched against Yaad as if it were held today. Every Yaad card holding any of that paper's own questions is left out, so  |
| `account_delete.py` | 125 | /api | Account delete (the Play Store's and the App Store's rule; the owner's decision of 30 Nov 2026). The student asks for it himself: signed in, with his PIN again; never while a timed test of his is running. At once: signed |
| `activity.py` | 31 | /api | A small usage log for the CEO dashboard: which pages and Rank tools people open. Short words and ids only, never answers, scores, phone numbers or sessions. Staff visits are not kept. |
| `admission.py` | 133 |  |  |
| `ai_solutions.py` | 105 | /api/attempts | Versioned AI explanations supplement, never replace, sealed scoring ledgers. |
| `analysis.py` | 461 |  | Analysis engine v1: one pure function turns a graded attempt (plus its optional time record and class statistics) into the analysis JSON. No database, no clock and no AI in here: the same inputs always give the same numb |
| `analysis_api.py` | 355 | /api | Analysis 2.0 API: one request opens the whole analysis. The website and the app use the same calls. Only the attempt's owner, only after release; other students appear as a name, a score, totals and times, never as answe |
| `analysis_build.py` | 326 |  | Analysis v2 builder: the whole analysis JSON from one graded attempt, its time record and the class statistics. Pure: no database, no clock and no AI in here, so the website, the app and the PDF always show the same numb |
| `analysis_pdf.py` | 606 |  | Analysis report (A4 PDF) and the share image, drawn only from the analysis JSON: no question text, no phone number. |
| `analysis_rules.py` | 99 |  | Analysis rulebook v1: one set of definitions for the website, the app and the PDF. Change a number here and raise VERSION. |
| `analytics.py` | 201 |  | Source guide04 metric identities and formulas. Never infer missing observational evidence. |
| `answers.py` | 164 | /api/attempts | Atomic practice save + durable body-bound receipt + attempt sequence. This implements the custom autosave policy, NOT the V5 explicit-commit/lease protocol. |
| `app_connect.py` | 244 | /api | Website <-> JEELIVE.AI app server connector (Rank + Mission + Dream college), from the app team's hand-off pack. All college data and every Rank answer, Mission count and Dream list live on the app server; this file only |
| `app_first.py` | 114 | /api | App-first on Android (owner, 2 Dec): one owner switch (Off until the owner turns it On), and a signed-out "glimpse" of Home's first pages. Each glimpse read is the page's own read made as a signed-out visitor (audience " |
| `astra.py` | 180 |  | Bounded exact-model Astra gateway. Never logs prompts, responses or credentials. |
| `attempt_papers.py` | 300 | /api | JEE Main attempt papers (2027 Jan): the real papers of one attempt, memory-based or NTA, in their own JEE Main mock type. Students reach them only through their Home card. Per date + shift one paper is shown: the NTA pap |
| `attempt_status.py` | 44 | /api/attempts |  |
| `attempts.py` | 933 | /api |  |
| `auth.py` | 415 | /api/auth |  |
| `bank_api.py` | 523 | /api/admin/matched | Matched from the whole database (Phase 2–3, pocket 5): the owner's doors and the publication. Matched › Yaad: per section cards and reads, "Padhai chalao / Roko", today's AI calls. Matched › Poora database: every counted |
| `bank_match.py` | 343 |  | Matched from the whole database (Phase 3, pocket 3): the AI work per real JEE question and the one worker. Per real question: the five code routes list at most 40 Yaad cards (no AI); Claude Opus 5.5 shortlists at most 15 |
| `bank_pick.py` | 83 |  | Matched from the whole database (Phase 3, pocket 2): "sabse paas" (closest), the 38–51 choice of a shift and its five checks. Pure. Closest, first difference decides: 1 rung (Same question > Twin > Mirror > Close variant |
| `bank_removed.py` | 42 |  | Owner's "Hataye hue" screen (read only): every match, whole question and whole paper the owner has taken off the students' page and not put back yet, newest first. Undo uses the doors that already exist (bank remove with |
| `bank_routes.py` | 91 |  | Matched from the whole database (Phase 3, pocket 1): the five code routes that find a real JEE question's nearest Yaad cards. Pure. 1 CHAPTER every card of its chapter families, measured by the fingerprints 2 TEXT words  |
| `bank_view.py` | 100 |  | Matched from the whole database (Phase 3, pocket 4): one shift as the owner and the publication see it. Reads only. Each real question: its nearest 4 database questions (AI-checked pairs with the server's grade; else wha |
| `bitsat_branches.py` | 110 | /api/bitsat |  |
| `book_ai.py` | 69 |  |  |
| `book_cuts.py` | 117 |  | PDF Engine 2.0: the saved cut of every question (its question picture and one picture per option). Worked out once per page region and kept. No AI anywhere. |
| `book_cutter.py` | 976 |  | PDF Engine 2.0 cutter: one question region -> five pieces (question, A, B, C, D). Uses only where the text sits and where the page is blank. No AI, no guessing: a cut that fails any check is held with its reason. |
| `book_delete.py` | 203 | /api/admin/master/uploads/book | Delete for good an upload that never reached students: its record, its Draft mocks and their fixes, the PDF pieces on the server and its own folder in Supabase. The row leaves at once; the clean-up runs behind (Supabase  |
| `book_imports.py` | 594 | /api |  |
| `book_models.py` | 254 |  |  |
| `book_pdf.py` | 69 |  |  |
| `book_pdf_worker.py` | 189 |  |  |
| `book_publish.py` | 540 |  |  |
| `book_reader.py` | 599 |  |  |
| `book_replace.py` | 506 | /api | The owner's "Picture badlo": one picture of a mock question (the question, one option, or one solution picture) is replaced by a part of an image or PDF the owner uploads and crops right here. Draft mock: the new picture |
| `book_store.py` | 187 |  |  |
| `book_worker.py` | 288 |  |  |
| `brand_page.py` | 85 | /api | Super Admin › Brand (NeetLive Phase 20, REQ-193..195): the owner's read-only brand page — the colour board, the logos and the side-by-side sheet (Phase 4 before pictures next to the Phase 20 after pictures), plus a Downl |
| `brand_palette.py` | 46 |  | MACHINE: the colours of the backend picture makers (A4 analysis PDF, share picture). There is no CSS there, so they read this. JeeLive's values are the default; a site sets its own in assets/brand/palette.json (LOCAL). H |
| `cache.py` | 45 |  | Byte-bounded, thread-safe read-through cache. Never an authorization boundary. |
| `canonical.py` | 58 |  |  |
| `capacity.py` | 135 |  | Exact workload arithmetic; planning evidence, never measured capacity. |
| `card_api.py` | 129 | /api/admin/matched | Matched engine, Phase 2: the owner's card doors (owner only). Matched › Yaad › one card "Badlo" (the owner's own edit of chapter path, tags, scores, level); the card Excel (all cards, one section, one upload) and the fil |
| `card_fields.py` | 100 |  | Engine, pocket 2: one database card's fields from everything already known about its question. Pure: no database, no AI. Each piece of evidence says what kind it is (the owner's edit, the owner's sheet, an AI reading, th |
| `card_join.py` | 169 | /api/admin/matched | Matched Phase 3 · "Ek sawaal, do bhasha": the owner joins two cards that are one question (its Hindi and its English copy, or the same question written twice) into one card, in any exam's database (JEE Main: tejas_yaad_c |
| `card_student.py` | 90 | /api/admin/matched | Phase 2 · "AI wale level aur tags students ko": the one gate every student-facing use of a card goes through. A field the AI filled (its source "ai:...", or a level worked out by the formula from at least one AI score) r |
| `catalog.py` | 97 |  | Bounded, source-free catalogue projections and access filtering before pagination. |
| `ceo.py` | 491 | /api/ceo/v1 | CEO dashboard API: read-only numbers for the owner's separate dashboard project. Every call needs the header X-CEO-Key equal to CEO_DASHBOARD_KEY. Students only (staff, TEST_ names and CEO_EXCLUDE_PHONES left out), days  |
| `ceo_signups.py` | 77 | /api/ceo | CEO dashboard's signups export (docs/14_CEO_DASHBOARD.md §4 and §6): read-only, server-to-server only. Bearer WEBSITE_CEO_TOKEN (24+ characters), compared in constant time; closed (503) while unset. Never a PIN, never wr |
| `chapter_book_organiser_worker.py` | 130 |  | Bounded chapter-book parser. No solutions generated; source regions are authoritative. |
| `chapter_books.py` | 342 | /api | Single-PDF chapter books: frozen sources, independently checked chapters, personal timers. |
| `chapter_name.py` | 83 |  | One chapter, one name, without its number: "08 Redox Reactions" is "Redox Reactions" in the analysis, the result, Misfire and the Misfire Mock (the app's rule: All India, shift and PYQ papers have no chapter-test number) |
| `chapter_reader.py` | 335 |  | Chapter-wise PDFs: chapter headings, PDF bookmarks and subjects. Pure functions; no I/O and no AI. |
| `chapter_split.py` | 208 | /api/admin/master/chapters | Chapter-wise PDFs in Master: see how a PDF was split into chapters, rename them, pick subjects, or mark where each chapter starts. |
| `chapter_time.py` | 54 |  | Chapter-wise tests of the home exam: time by the profile ratio a question (JeeLive: Physics 2.4, Chemistry 1.6, Mathematics 3.2; NEET UG 1.4 / 1.0 / 0.8 / 0.8), the sum rounded up, 180 at most (owner 28 Nov, app list A4) |
| `choice.py` | 757 | /api | Student Choice (JEE Main): a student makes his own paper from the live JEE Main chapter-wise questions. Door A GET /api/choice/bank, door B GET /api/choice/chapters/{id}/questions, door C POST /api/choice/papers: the exa |
| `choice_shuffle.py` | 121 |  | Student Choice "Random sawaal" (door C, mode "shuffle"): the student ticks chapters and only says how many questions of each subject; the website draws them at random from those chapters, new questions first. Two optiona |
| `class_levels.py` | 83 | /api/admin/levels | Class 11 / 12 of each JEE Main chapter-wise test (charan 5): by the app's list (chapter_name.CLASS), the owner may change one chapter in Super Admin › Level aur Tags. Kept in its own collection: the test itself is never  |
| `class_stats.py` | 210 |  | Class statistics for one paper: what everyone did on each question, and the topper / top 10% / average totals. Built in a background job, never on a request. One entry per student: their first released attempt on the sam |
| `cohorts.py` | 208 | /api/attempts | Anonymous materialized peer statistics. Frozen scores are never modified. |
| `command_contracts.py` | 208 |  | Reference v1 contracts. Not a live-cell transaction or legacy API migration. |
| `competitions.py` | 102 | /api/competitions | Competition read models from real immutable attempts; no seeded ranks or percentile claims. |
| `contacts.py` | 71 | /api/mission | Mission 'Contacts se invite': friends a student picks on their own phone (the browser's contact picker, Android Chrome). Only what the student picked is sent, saved with their consent so the team can see who was invited. |
| `content.py` | 797 | /api |  |
| `contracts.py` | 32 |  | Stable API v1 envelopes and request correlation. Binary assets are never JSON-wrapped. |
| `corrections.py` | 202 | /api | Explicit score correction versions. Original attempts, ledgers and reports are immutable. |
| `db.py` | 263 |  |  |
| `derivatives.py` | 87 |  | Authorized immutable crop cache. Callers MUST authorize before invoking this helper. Byte bound + striped locks coalesce duplicate cold requests without unbounded lock tables. This is a pilot CPU optimization, not a CDN  |
| `documents.py` | 17 |  | Mongo boundary models for new durable records; public IDs are UUID strings. |
| `draft_preview.py` | 89 | /api/admin/master/preview | Draft preview: a private copy of an uploaded Draft mock, built the same way publishing builds it, so the owner or a reviewer can take it like a student. |
| `dreams.py` | 77 | /api/dream | The result celebration (own best broken or 40%+) and the released full mocks this website sends to the app server's Dream College Meter. Dream lists themselves live on the app server (app_connect.py). |
| `duplicates.py` | 102 | /api/admin | Red alert for the Super Admin: the same question twice inside one section and one subject (any chapter of it). Plain matching of the words the PDF reader already took from the page; no AI. Different sections or subjects  |
| `engineering.py` | 46 | /api/internal | Authenticated read-only baseline; no runtime readiness or capacity claims. |
| `exam_cards.py` | 158 | /api/admin/matched | Matched Phase 3 · NEET UG and BITSAT: each exam has its own pack (tejas/exam_packs/<id>.json: subjects, question types, shifts, sections, chapter list, level rules) and its own database of cards. JEE Main keeps its cards |
| `exam_navigation.py` | 144 | /api/exam-navigation | Exam-scoped navigation. Never infer a full mock from its title or length. |
| `exam_pack.py` | 306 |  | Exam pack: every fact about one exam that the matching engine needs, read from a data file (tejas/exam_packs/<id>.json): subjects, question formats, shifts, database sections, where the chapter list lives, the tag fields |
| `exam_profile.py` | 96 |  | MACHINE: the home exam's subject profile — subjects in order, short names, chapter-test minutes a question, paper size, the Score-N name and its maximum. JeeLive's JEE Main profile is the default; a site sets its own und |
| `exam_site.py` | 27 |  | MACHINE: which built-in exams this site seeds, and its home exam. JeeLive's values are the default; a site sets its own in assets/exams/site.json (LOCAL). Exams known to the code but not listed stay in code, unseeded and |
| `excel_organiser_worker.py` | 162 |  | Bounded, text-only XLSX parsing. No formula evaluation, macros or external links. |
| `final_check.py` | 74 | /api/admin/final-check | Super Admin "Final check" (plan charan 12): the owner's steps before "deploy", in order, each with what this server holds now. Read only: it changes nothing, makes no AI call and never shows a secret (only whether it is  |
| `guides.py` | 302 | /api | JEE Guides (owner, 5 Dec): the owner uploads articles in Super Admin (a .md / .txt / .docx file, or pasted text); a published one is public at /guides/<slug> for everyone, signed out too. Text is cut into plain blocks (h |
| `hc_ai_read.py` | 256 |  | High Chance "Poori PDF, AI se" (Phase 5A), pocket 1: reading one page with AI and joining the pages into questions. AI reads a page picture as DATA only (never solves, never invents a key): its questions with their box o |
| `hc_chapters.py` | 189 | /api/admin/high-chance | High Chance 900, Phase 2: each subject's chapters, clean. One rule matches names (case and extra spaces never make a new chapter); an empty or made-up chapter ("Physics", "General") is "Chapter nahi diya"; a chapter-wise |
| `hc_coverage.py` | 47 | /api/high-chance | High Chance 900: coverage for the student, "48% list dekh li". Of each open subject's list today (the questions the list can show), how many came in a High Chance mock he started, over all his started mocks (the chapter- |
| `hc_cw.py` | 262 | /api/high-chance | High Chance 900, Phase 3: chapter-wise for students, server only (the screens come in Phase 4). Behind the chapter-wise switch (Off / only the test account / all). Chapters follow the owner's rule (Phase 2); a question w |
| `hc_fix.py` | 99 | /api/admin/high-chance | High Chance "Theek karo" (Phase 5A, point 6): the owner fills a held question's answer and chapter right on his page. The question is cut from the same original PDF into the same private pictures, joins the subject's lis |
| `hc_gaps.py` | 91 | /api/admin/high-chance | High Chance 900, Chapter gaps (owner only, reads only): which chapters and which official JEE Main syllabus units have too few questions, so the owner knows which PDFs to upload next. "Too few" is a number the owner sets |
| `hc_label.py` | 88 | /api/admin/high-chance | High Chance "Machine se kaato" (pocket 2): the worker and the "AI se padho" door. A High Chance PDF sent with "Machine se kaato" is received by the main machine as usual; then this reads every page's printed text (free,  |
| `hc_label_read.py` | 284 |  | High Chance "Machine se kaato" (pocket 1): a label-style book (PHY-001, CHE-001, MAT-001 ...) read from its own print, free, no AI. Input is the safe PDF reader's page text (lines with their place on the page). Each page |
| `hc_mine.py` | 75 | /api/high-chance | High Chance 900, Phase 5: "Mere High Chance mocks". The student's own High Chance mocks of every way (Random, Subject, Weightage, Khud chuno; made on the website or in the app, one door makes them all), newest first, in  |
| `hc_pdf.py` | 215 | /api/admin/high-chance | High Chance 900, Phase 1: a wrong High Chance PDF (or an older upload) leaves High Chance, and can come back. Hatao: the machine stops at once (like delete-for-good: removed, and the running step's lock taken away so it  |
| `hc_sheet.py` | 146 | /api/admin/high-chance | High Chance 900, Phase 2: the tags sheet with each question's id. Download: id, number, chapter, tag, score of the list as it is now (the chapter as stored, or the chapter-wise PDF's own name). An uploaded sheet (high_ch |
| `hc_switch.py` | 85 | /api/admin/high-chance | High Chance 900, Phase 2: the chapter-wise switch, three states, Off as it starts: Off / only the owner's test account (the phone account marked "Test account" and "Aage ke AITS") / all students. Nothing reads it for stu |
| `hc_syllabus.py` | 157 |  | High Chance 900, Chapter gaps: the official JEE Main 2026 Paper 1 syllabus units (NTA, jeemain.nta.nic.in, syllabus PDF of 31 Oct 2025; a copy is in /app/memory/hc900/src/). Each unit carries the usual chapter names (NCE |
| `hc_tagbank.py` | 149 | /api/admin/high-chance | High Chance Tag Bank (new Phase 1, pocket 3): the owner's "High Chance 900 Tag Bank" .xlsx (sheet "Question Tags": AITS ID PHY-001 ..., Primary / Secondary chapter, Primary topic, Difficulty /100, Answer format) put on t |
| `hc_weight.py` | 44 |  | High Chance 900, Phase 3: the weightage of a chapter-wise mock, alone and pure (no database). Each chapter's part follows its number of questions in the list (twice for a "Zyada x2" chapter); rounding gives the next ques |
| `hc_whole.py` | 169 |  | High Chance "Poori PDF, AI se" (Phase 5A), pocket 2: the worker. A High Chance PDF sent as "poori" is received by the main machine as usual (parts, original in private storage, page count); then this reads EVERY page wit |
| `high_chance.py` | 732 | /api | High chance questions (JEE Main): the owner's ~100 questions a subject on the most repeated concepts (plan.md part 10, memory/APP_HIGH_CHANCE_HANDOFF_2026-11-29.md). The owner uploads a subject's PDFs through the unified |
| `historical_rank.py` | 99 | /api/attempts | Evidence gate for real-exam rank context: missing mappings never become invented ranks. |
| `http_limits.py` | 147 |  | Bounded JSON ingress before FastAPI parsing, using the mounted route contract. Missing/mislabelled media types cannot bypass budgets. Protected multipart paths remain held by ContentSafetyHold; this module is not the fut |
| `idempotency.py` | 63 |  | Canonical request identities; never log the underlying body. |
| `import_guard.py` | 63 |  | Authenticate and cap streamed multipart bytes before form spooling; protect imported truth. |
| `import_models.py` | 63 |  |  |
| `imports.py` | 335 | /api/studio/imports | Unified importer. Immutable sources, fenced one-shot processing, single-document publication. The pilot uses request-triggered background dispatch, not a distributed worker fleet. Interrupted processing is recoverable by |
| `insights.py` | 16 |  | Descriptive analytics only, with transparent denominators and no unsupported readiness claims. |
| `integrity.py` | 317 | /api/admin/integrity | Database integrity: read-only checks that return counts only (never student details), plus safe, idempotent repairs. A submitted result is never re-invented: the frozen ledger is the single source of truth for a score. |
| `jee_chapter_parser.py` | 133 |  |  |
| `jee_transfer.py` | 263 | /api/studio/jee-transfer |  |
| `jl_track.py` | 68 |  | JLive Command server events: facts the website is sure of, sent only after its own database write succeeded. Fire-and-forget: one background task per event, 2 s timeout, never raises, never delays a response. Sent only f |
| `jobs.py` | 548 | /api | Durable bounded pilot jobs. No scheduler loop; existing platform cron repairs dispatch gaps. Separate lanes are NOT independent worker fleets or failure domains. |
| `learning_progress.py` | 119 | /api/attempts | Private, original-score practice journeys. No national-rank inference or AI calls. |
| `levels.py` | 338 | /api/admin/levels | Level aur Tags (JEE Main), Super Admin: the owner's switches for where a question's level comes from, and the card's level for the analysis. With a home's switch On, a question of that home shows the level of its own car |
| `library.py` | 498 | /api | Owner Library: tests taken away from students, kept with every student's old score, restorable and downloadable. |
| `live_series.py` | 530 | /api |  |
| `live_window.py` | 43 |  | Live exam start window: new starts stay open 15 minutes and every starter keeps the full duration. |
| `machine.py` | 70 | /api/admin/machine | Machine status for the owner: storage, the scheduled check, failed work and uploads stuck for 15 minutes. |
| `manual_solutions.py` | 272 | /api/studio | Explicit owner-consented solving only. No content discovery or student dispatch. |
| `master.py` | 478 | /api/admin/master | Master: exam › mock type › mock. One list per type with five states (Draft, Live, Scheduled, Off, Library). |
| `matched_ai.py` | 700 |  | Matched: AI reads each question once. An AITS question is read when its mock is on the website (its card has joined): the AI writes its fingerprint from the question itself, with Source A's solution as data. A real JEE M |
| `matched_api.py` | 424 | /api/admin/matched | Matched (AITS JEE Main), Super Admin routes. Owner only. Reads and writes only tejas_matched_* (and reads the website's papers and question records). Students see nothing of it yet. |
| `matched_cards.py` | 89 |  | Matched: one card per AITS question, resolved from its sources. Per field the owner's edit wins, then Source A (ChatGPT workbook), then Source B (Claude workbook); B's own scores stay B's (shown beside, never used in pla |
| `matched_engine.py` | 253 |  | Matched: the real JEE Main papers and the count. A real paper is a paper of the 2027 Jan Attempt (matched_intake brings it in by itself) or a website PYQ paper of 2027 or later the owner adds by hand as memory-based or N |
| `matched_grade.py` | 156 |  | Matched (AITS JEE Main): rule version 1. The server's score and grade of one pair from the AI's field verdicts (the AI never gives a score or a grade), the pool of AITS cards one real question is checked against, and the |
| `matched_intake.py` | 271 |  | Matched: the real papers of an attempt (2027 Jan) come in by themselves. Once such a paper is a test (Live, Scheduled or Off; never a Draft) it is registered here with its kind and its questions are queued for the AI: ea |
| `matched_pack.py` | 114 |  | Matched: the owner's Engine Pack (.zip of CSV files from the Build Book) read into reference tables: chapter families and the names that map to them, Source A's topic lists, each AITS question's resolved family, the anch |
| `matched_pairs.py` | 240 |  | Matched, count v2: every match is a named pair with a match % ("Mock 12 · Q34 ↔ 24 Jan 2027 · Shift 2 · Q51 · 82%"). A pair the AI checked: the server's score of its seven verdicts. A pair it did not check: what the tags |
| `matched_publish.py` | 516 | /api | Matched to students (charan 11). The owner publishes a shift ("Publish" / "Wapas lo"): one document per shift for the app's server (GET /api/matched, GET /api/matched/{id}) and the shift's own paper ("Attempt all matched |
| `matched_review.py` | 272 |  | Matched, the owner's review table (charan 10): every pair of the count with its %, filters, "Pass" / "Hatao", "X% se upar sab pass", "Khud jodo" (the owner names the AITS question; the AI checks it once), one pair side b |
| `matched_rubric.py` | 102 |  | Matched (AITS JEE Main): the card's fixed rules. Field ids, Difficulty, its bands, the AITS id. Pure; no database, no AI. |
| `matched_sources.py` | 321 |  | Matched (AITS JEE Main): the owner's two tag workbooks read into rows of typed values. Pure: no database, no AI, and no formula is ever run (openpyxl read-only with saved values: a formula cell gives its saved value as d |
| `matched_store.py` | 678 |  | Matched (AITS JEE Main), Super Admin: the owner's files come in by parts, are checked, kept privately (Supabase), read as a dry run first and applied only on the owner's word, into one card per AITS question where every  |
| `me_prefs.py` | 86 | /api/me | A student's own choices on Profile: usage analytics on/off, marketing consent per channel, and his invite link. |
| `media.py` | 189 | /api | Question pictures of a paper as signed, public, cache-friendly parts, so a CDN serves the exam-start rush instead of the API. A link is handed out only to a student whose paper is open; it carries no answers and expires  |
| `misfire.py` | 241 | /api/my | Misfire: every question a student got wrong or left, from all their papers, in one revision list, and the chapter report across papers. Built from graded attempts a few at a time (newest first) when the student opens it, |
| `misfire_mock.py` | 331 | /api/my | Misfire Mock (JEE Main): a student's own open Misfire questions as one timed private paper (owner switch, default Off). Made through door C (POST /api/choice/papers, mode "misfire", the app's contract of 28 Nov). The pap |
| `mock_books.py` | 47 | /api | BITSAT full mocks imported from the owner-supplied combined PDF; Studio sees live and held-back status. |
| `mock_parser.py` | 151 |  | Parse the TEJAS200 BITSAT 50 full-mock PDF into source-region questions with two independent key extractions. |
| `mock_solutions.py` | 410 | /api | Saved owner-side AI solutions and answer review. Automatic solving is paused. Students only read saved tags; keys and scores are never changed by AI. |
| `my_tests.py` | 209 | /api/my/tests | Saved papers and private attempt history; never starts a timer or substitutes content. |
| `names.py` | 62 | /api | Display name: what a student is called on leaderboards, in Compare and on their own report. Never the phone number. |
| `office.py` | 86 |  | Automatic Office -> PDF conversion with a disposable restricted filesystem. |
| `office_worker.py` | 38 |  | Single-process trusted launcher for a disposable, non-root office jail. No application paths, environment secrets, network or host proc filesystem enter the jail. |
| `one_solution.py` | 99 | /api/admin | Phase 2 · "Ek hi hal": where a question has its own solution (written in the upload, or its picture), students see only that one; the AI's solution is kept, never deleted, only not shown. Behind the owner's switch "Sirf  |
| `origins.py` | 70 |  |  |
| `packs.py` | 227 |  | Content-addressed, immutable private question packs shared across attempts. Students never receive this payload directly: delivered-question allowlists gate all reads. |
| `papers.py` | 85 |  | Per-process cache of question-derived paper data keyed by (set id, revision, version). Every question edit bumps the set revision with a CAS, so an entry can never serve edited questions. Status, live windows and permiss |
| `pdf_organiser_worker.py` | 291 |  | One-shot PDF organiser. Invoked by sandbox.py, never as a server. Loads trusted libraries/input bytes, then seals filesystem/network/process access before opening an untrusted PDF. Returns bounded JSON and rendered PNGs  |
| `phone.py` | 317 | /api/auth |  |
| `picture_hold.py` | 240 |  | A built test that is switched on again (Off to Live or Scheduled, a series day's paper, a return from the Library) is shown to students only after every picture of it is proven in storage, all in one store. Until then it |
| `picture_proof.py` | 160 |  | Proof that every picture of a paper exists, all in one store, before students can see the paper (Live or Scheduled). Supabase: each picture is in Supabase's own list of its folder, with the size noted when it was saved.  |
| `pictures.py` | 178 |  | Lighter, faster pictures for the app: "has it changed?" answers (ETag, 304, 206), asset_revision and a lossless WebP copy. On for every student by default. PICTURE_PILOT_PHONES can narrow it to some mobile numbers (comma |
| `png_small.py` | 86 |  | Lossless PNG shrinking (oxipng): the same pixels in fewer bytes. oxipng keeps Python's lock while it works, so it never runs inside the server: each group of pictures goes to a short-lived process of its own. Every resul |
| `profiles.py` | 104 | /api/studio/profiles | Versioned exam profile contracts. Practice only until official-year evidence is approved. |
| `pyq.py` | 75 | /api/pyq |  |
| `pyq_import.py` | 186 | /api/studio/pyq-import |  |
| `qa_cleanup.py` | 53 | /api/admin/qa | Owner-only removal of load-test / QA student accounts made through public sign-up, with everything they wrote. |
| `question_link.py` | 153 |  | One question, one record (pocket C1): where a question was printed from ('AITS Mock 04 / Q68'), its own words without the heading lines, and the locks that prove two printed copies are the same question: same kind, same  |
| `question_records.py` | 369 | /api/admin/links | One question, one record (pocket C1a). Every question of the All India papers and of the chapter-wise books gets one record under the address printed on it ('Source: AITS Mock 04 / Q68'). The paper's question and the cha |
| `question_reports.py` | 145 | /api | Private student issue receipts and authorised editorial triage, never key changes. |
| `question_tags.py` | 255 | /api | The tags door (charan 5): GET /api/question-tags/<set_id>, no sign-in. Each question's tags come from its own card (the Excel), joined by the address printed on it and the same three locks as its level (subject, MCQ / nu |
| `question_versions.py` | 179 | /api/admin/links | Charan 8, "Badle hue sawaal" (JEE Main): 3 Chemistry questions in each of the 50 AITS mocks changed at the same printed numbers. The old chapter-wise tests keep them as they were; the new ones come as chapter-wise tests  |
| `rank_details.py` | 79 | /api/profile | "Meri details" kept with the account (the app's rank.profile.v1): one per account, the same on the phone and in the browser. GET /api/profile/rank-details -> {rank_details: <shape> / null, at: <ms>}; PUT the same body. T |
| `rapid_fire_link.py` | 271 | /api | Rapid Fire with no sign-in wall, Phase 1: the website's half (owner's plan, 7 Dec 2026). Rapid Fire lives on the app's own address, so it cannot see the jeelive.ai sign-in; these doors let it follow that sign-in without  |
| `rate_limits.py` | 54 |  |  |
| `reports.py` | 257 |  | Faithful paginated report composition; equations are rendered, never flattened or guessed. |
| `request_contracts.py` | 511 |  | Allowlisted JSON request contracts for the current pilot API. These protect HTTP ingress, not the later transactional live-cell repository. No coercion of booleans, numbers or unknown fields is permitted. |
| `required_config.py` | 36 |  | Settings the server cannot run without: a missing or empty one stops the start with one line naming it (never a default). |
| `reviewers.py` | 61 | /api/studio |  |
| `reviews.py` | 122 | /api/attempts | Private post-release study records; never mutate answers or academic ledgers. |
| `route_contracts.py` | 491 |  | Executable route catalogue built from actual FastAPI routes/dependencies. No per-request database/global-catalogue dependency. Every mounted API operation must have a reviewed local contract entry; unknown operations fai |
| `runtime.py` | 41 |  | Application budgets only: not a claim of provisioned fleet capacity. |
| `safety.py` | 62 |  | Packet 1 safety holds. Containment is not a fix, role system or worker fence. |
| `sandbox.py` | 54 |  | Bounded, finite subprocess supervision for private PDF processing. |
| `scoring.py` | 182 |  | Exact, transparent score ledger. Unknown policies fail closed. |
| `seo_indexnow.py` | 112 | /api | SEO Phase 1 · pocket 9 (7 Dec 2026): IndexNow. Once an hour (.emergent/crons.yml 'seo-indexnow') the live server reads its own sitemap (INDEXNOW_SITE_URL + /sitemap.xml) and tells IndexNow (Bing and the other IndexNow en |
| `seo_pyq.py` | 362 | /api | SEO Phase 1 · pocket 2 (owner, 6 Dec 2026): the public data of the JEE Main PYQ Google pages. Reads only: the published PYQ papers and the readings Matched › Real papers has already saved (tejas_matched_reals.read: stem, |
| `seo_students.py` | 52 | /api | SEO Phase 1 · pocket 10 (7 Dec 2026): Super Admin "Search se students" card. Reads only what sign-up already saves on each student (signup_source: the site that sent them and the first page they opened, tejas/phone.py si |
| `series_admin.py` | 623 | /api | All India Test Series for any exam: one paper a day on its own dates and times. Students open it inside its exam; only the home exam's series (series_const: JeeLive JEE Main, NeetLive NEET UG) has the Home banner and the |
| `series_board.py` | 172 | /api/series/all-india-jee | All India series: the whole-series leaderboard (GET /api/series/all-india-jee/leaderboard, signed in; ?q= a name or a Rank). Counts only live attempts of days whose result is out, and a student's first attempt of a day.  |
| `series_const.py` | 32 |  | MACHINE: the home exam's All India series constant, in one place (front: frontend/src/lib/exams.js SERIES). JeeLive's JEE series is the default; a site sets its own under "series" in assets/exams/site.json (LOCAL; NeetLi |
| `series_insights.py` | 130 | /api/series/all-india-jee | All India Series, every day together, for one student: subject trend, accuracy and time trend, where marks keep going, and each day's class average and topper (the same live attempts the day's rank counts, shown once the |
| `series_streak.py` | 142 | /api/series/all-india-jee |  |
| `shared_cache.py` | 135 |  | Speed plan (5 Dec): a short-lived read-through cache for PUBLIC data every student reads alike (owner-set catalogues, schedules). Never personal data and never an authorization boundary. Order: this server's memory -> th |
| `shift_papers.py` | 331 | /api | 2027 Jan Attempt for the app (charan 9): the list door GET /api/shift-papers, each paper's own level sheet (owner), the time rule and the kind 'shift'. Reads the attempt papers, the student's own attempts and the class;  |
| `site.py` | 12 |  | This site's own address, from FRONTEND_URL (required at start): every link or text that sends someone somewhere uses it. |
| `smart_imports.py` | 418 | /api/studio/auto-imports | Document-inferred, issue-gated publishing. No fixed test-size or marking defaults. |
| `smart_models.py` | 86 |  |  |
| `smart_pdf.py` | 20 |  | Bounded PDF worker RPC. All untrusted PDF parsing stays in the sealed worker. |
| `smart_pdf_worker.py` | 37 |  | One-shot sealed PDF inspection/rendering for the smart upload pipeline. |
| `solution_live.py` | 264 | /api | Solution button during a JEE Main paper (Phase 6, pocket 2): the doors. Rules and clock in solution_rules.py. Student: GET /api/attempts/{id}/solution (the paper's solution state), POST .../solution/open (locks that answ |
| `solution_rules.py` | 241 |  | Solution button during a JEE Main paper (Phase 6, pocket 1): the rules, with no database writes. Which papers offer it (only JEE Main; never AITS, an "Aage ke AITS" TEST copy, a live exam, a competition or another exam), |
| `source_repaint.py` | 350 | /api/admin/pictures/source-line | Pictures saved before the printed address ('Source: AITS Mock 04 / Q68') was hidden still show that line. Here the whole-question and solution pictures of the tests made from PDFs are cut once more from the same PDF with |
| `staff_credentials.py` | 99 |  | Staff credential fencing and an explicit operator-only rotation primitive. Not an HTTP endpoint. Phone-only student sessions are a separate identity plane. No password, hash, token, email or phone is returned in receipts |
| `step_guard.py` | 147 |  | A PDF step that goes silent is let go (the PDF lane only; grading, scores and reports are not watched). Every sign of life is a beat: the lock checked or renewed, the book saved, a 6 MB piece sent, a picture saved. A ste |
| `storage_health.py` | 455 | /api/admin/storage | Storage health for Super Admin. What is known about the stores is ONE record in the database, so every server shows the same: Supabase's small-file route (pictures), Supabase's big-file route (PDFs), Emergent storage (fa |
| `storage_move.py` | 229 | /api/admin/storage/move | Old files from Emergent storage copied into Supabase, one at a time. A file switches to Supabase only after Supabase gives back exactly the same bytes (same hash): the app sees the same picture, ETag and asset_revision a |
| `structure.py` | 918 | /api | Owner-managed exam → section → test placement. Students only reach shown exams and live tests. |
| `students.py` | 93 | /api/admin |  |
| `syllabus.py` | 174 |  | MACHINE: the home exam's syllabus, read from its pack (tejas/exam_packs/<slug>.json · chapters.families). Each chapter is keyed by subject plus name, never by name alone (NEET UG has "Biomolecules" in Chemistry and in Zo |
| `t200_admin.py` | 362 | /api/admin/score200 | Score 200 (Bloodline, Wing Fire) Super Admin routes. Owner only; reads and writes only tejas_t200_*, its own picture records and its own score200 papers. |
| `t200_check.py` | 297 |  | Score 200: joins the PDF reading with the DNA (Wing Fire text / Bloodline workbook) by exact Question ID and accounts for every item as matched, held or unresolved. Held / unresolved items are ineligible for new papers;  |
| `t200_engine.py` | 337 |  | Score 200 weightage paper ("Make my paper"): a fresh 75-question paper on one published mock's recipe, drawn only from the same series' eligible released items. Hard rules (never relaxed): per subject the recipe's alloca |
| `t200_machine.py` | 96 |  | Score 200 · the main upload machine's own cutting engine (PDF Engine 2.0, book_pdf.run, same sandbox) cuts every question a second time, independently of the Score 200 reader. Both agree when the machine finds the same p |
| `t200_meta.py` | 118 |  | Score 200: the structured DNA of a release. Wing Fire comes as Wing_Fire_Source_Text.txt (one JSON record a line: a manifest, table_row records, question records); Bloodline as Bloodline_Final_DNA.xlsx (published tabs).  |
| `t200_papers.py` | 392 |  | Score 200 papers: the 24 original mocks (supplied order, opened to every signed-in student only after Live) and the student's own weightage papers. Both go into the Student Choice papers collection as test_kind 'score200 |
| `t200_read.py` | 337 |  | Score 200 (Tejas 200) · Bloodline and Wing Fire: reads one released question-bank PDF, page by page, without a database. Gives each item's printed header (ID, mock, position, subject, allocation chapter, score, format, l |
| `t200_store.py` | 403 |  | Score 200 store: owner uploads (4 MB sha-checked parts), the private originals, the dry run, "Lagao" (a numbered bank version), the crop job (every item's question block, option pieces and worked-solution picture saved o |
| `t200_student.py` | 87 | /api/score200 | Score 200 student routes: the open series, their Live original mocks and the student's own weightage papers. |
| `test_accounts.py` | 93 | /api/admin | Test accounts: the owner marks a student account in Super Admin › Students to check screens with it. Such an account is left out of other students' leaderboards (a day's and the whole series'), of the day's series rank a |
| `test_pass.py` | 151 | /api | Test pass (owner, 1 Dec): a phone account the owner marked "Test account" and then "Aage ke AITS" may take an upcoming All India day before its date, as its own private copy ("TEST · ..."). The real paper, its day and wi |
| `timeline.py` | 101 | /api/attempts | Time capture for an attempt: on-screen stretches, answer changes and mark toggles, kept apart from the attempt record. Each device numbers its own events; the server keeps a cursor per device, so sending the same events  |
| `timeline_models.py` | 21 |  | Time-capture request models. No other app imports here, so every route module can use them without import cycles. |
| `written.py` | 612 | /api/admin/master | Mocks written in Master: one question at a time, or a whole pasted paper split into questions. No AI. |
| `yaad_cards.py` | 82 |  | Matched › Yaad (Phase 2, pocket 1): one card per question of the whole JEE Main database. Pure: no database, no AI. A question's identity (its Yaad id) is its subject, kind, words, options, answer and pictures: the same  |
| `yaad_edit.py` | 109 |  | Matched engine, Phase 2 · the owner's own edit of one database card: chapter path, the 10 tags, any score, the level. Kept in the card's 'owner_fields', which beat the owner's sheets and every AI reading (card_fields); a |
| `yaad_fill.py` | 212 |  | Matched engine, pocket 2: every JEE Main database card's fields from what the website already holds. No AI, no money. Reads (never writes) the Matched AITS cards with the owner's two workbooks and edits, the readings alr |
| `yaad_padhai.py` | 322 |  | Matched engine, pocket 4: the database's AI reading (money, only when the owner presses). First a mixed sample of 100 cards, then the whole: each card still missing a field is read once by the website's Astra model (pict |
| `yaad_read.py` | 149 |  | Matched › Yaad (Phase 2, pocket 3): each Yaad card is read once by Claude Opus 5.5 and kept for ever. Opus reads text only, so a card with a printed figure first gets its figure written in words, once, by the website's o |
| `yaad_sheet.py` | 263 |  | Matched engine, Phase 2 · the card Excel. Out: every card, one section's, or one upload's as one fixed sheet; each row's address (card id, places, subject, format, printed key, the question's start) comes filled in, besi |
| `yaad_sync.py` | 187 |  | Matched › Yaad (Phase 2, pocket 2): the cards come in from every section of the JEE Main database. Reads the website's tests, the High Chance list and the Score 200 original mocks; writes only tejas_yaad_cards. A questio |
