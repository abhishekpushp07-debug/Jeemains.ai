# Phase 2: Content copied into our own server + the syllabus backbone

**Version:** phase-2
**Goal:** Wit Cards' own server holds every piece of content from the JEELIVE reference. It's copied once, unchanged, checksummed, with nothing fetched from JEELIVE at runtime, and hung on one clean, official **syllabus backbone** (exam → subject → Class 11 / 12 → chapters → subtopics) that every later feature uses. Home's Stories row moves to the owner's subject-and-class model. Context: [overview](../overview.md) (F-7, F-47, F-48).

## Sources in this project (read-only reference)
- `/app/jeelive_reference/backend/rapidfire/cards/*.json`: 142 chapter files. JEE Main Physics 5,292, Chemistry 4,492, Mathematics 4,046. NEET Biology 2,880. BITSAT English 1,416, Logical Reasoning 912.
- `/app/jeelive_reference/neetlive/content/`: NEET cards (Physics 2,610, Chemistry 2,095, Biology 2,880), chapters.json, diagrams.json. The Biology cards may be the same as the backend ones, so dedupe by id.
- `/app/jeelive_reference/backend/rapidfire/chapters.json`, `neet_chapters.json`, `expansion/syllabus.json` and `tags.json`: starting points for the backbone. Each must be checked against the official syllabus.
- `/app/jeelive_reference/backend/rank_data/`: Rank files (`jee_main_2026.json.gz`, `jee_main_2025_close.json.gz`, `jee_adv_2026.json.gz`, `wbjee_2026.json.gz`, `jee_main_2026_seat_matrix.json`, `bitsat_cutoffs.json`, `comedk_2026.json`, `fonts/`).
- Rapid Fire tables in the reference backend: store items, avatars, rewards, bot players, art manifest.

## Pockets (a–z)
- a. Inventory of the sources with checksums
- b. Rapid Fire card copy (dedupe by id)
- c. NEET card copy
- d. BITSAT card copy
- e. Brand scrub report (texts mentioning JEELIVE)
- f. Rapid Fire tables copy
- g. Rank files copy
- h. Official syllabus sources collected
- i. JEE backbone: Physics
- j. JEE backbone: Chemistry
- k. JEE backbone: Mathematics
- l. NEET backbone: Physics
- m. NEET backbone: Chemistry
- n. NEET backbone: Botany
- o. NEET backbone: Zoology
- p. Subtopics for every chapter
- q. Card → chapter linking
- r. Content APIs
- s. ETag caching
- t. Content report API
- u. Indexes and speed
- v. Idempotent re-run
- w. Stories row config, JEE (6 rings)
- x. Stories row config, NEET (8 rings)
- y. Built-in offline row copy
- z. Phase 1 regression

## Functional requirements
- REQ-115 [always] The server shall hold every Rapid Fire card from the reference sources in Wit Cards' own database, deduplicated by card id.
- REQ-116 [always] Each copied card shall keep its id, exam, subject, chapter, topic, question, options, answer, explanation, formula and review status exactly as in the source.
- REQ-117 [always] Every card shall carry its exam tag ("JEE", "NEET" or "BITSAT").
- REQ-117b [always] A JEE Physics or Chemistry card whose chapter is in the NEET syllabus shall also be served for NEET, carrying both exam tags, with the card itself unchanged. (owner, 10 Dec 2026: the NEET bank must match NEET's weight)
- REQ-118 [unwanted] If a card's text mentions JEELIVE (word or link), then the server shall list it in the content report and serve "Wit Cards" in its place, keeping the source untouched. (interpreted)
- REQ-119 [event] When the copy runs again, the system shall add zero duplicate cards.
- REQ-120 [always] The Rank files shall be copied into Wit Cards' own data folder with checksums identical to the reference.
- REQ-121 [always] The Rapid Fire tables (store items, avatars, rewards, bot players, art manifest) shall be copied into Wit Cards' own database or data folder.
- REQ-122 [always] The backbone shall list, for JEE, the subjects "Physics", "Chemistry" and "Mathematics", each split into "Class 11" and "Class 12" chapters in NCERT order.
- REQ-123 [always] The backbone shall list, for NEET, the subjects "Physics", "Chemistry" and "Biology", with Biology's chapters grouped as "Botany" and "Zoology", each split into "Class 11" and "Class 12" in NCERT order.
- REQ-124 [always] Each exam's chapter list shall contain exactly the chapters in that exam's official syllabus. The sources are NTA's JEE (Main) 2027 information bulletin syllabus and NMC's NEET (UG) syllabus as used for 2026, used until a 2027 one is out.
- REQ-125 [always] Every chapter shall carry its official source (publisher, document, year) and the date it was checked.
- REQ-126 [always] Every chapter shall list its subtopics, following the NCERT sections that fall within that exam's syllabus.
- REQ-127 [always] Every chapter shall have a stable id that later phases (Wit Cards, Stories, Rapid Fire) reuse.
- REQ-128 [always] Every copied Rapid Fire card shall be linked to one backbone chapter.
- REQ-129 [unwanted] If a card cannot be linked to a chapter, then the server shall list it as unlinked in the content report and keep it.
- REQ-130 [event] When the app asks `GET /api/content/syllabus?exam=JEE` or `?exam=NEET`, the server shall answer with subjects → classes → chapters → subtopics, plus the Rapid Fire card count of each chapter.
- REQ-131 [unwanted] If the exam is missing or not "JEE" or "NEET", then the server shall answer 400 with "exam must be JEE or NEET".
- REQ-132 [event] When the app asks `GET /api/content/chapters/{id}`, the server shall answer with that chapter's name, class, subject, subtopics, source and card count.
- REQ-133 [unwanted] If the chapter id is unknown, then the server shall answer 404 with "chapter not found".
- REQ-134 [always] Content answers shall carry a version tag (ETag), so an unchanged request with `If-None-Match` gets 304.
- REQ-135 [always] `GET /api/content/report` shall show:
  - card counts by exam, subject, class and chapter
  - the source counts next to them
  - unlinked cards
  - brand-flagged texts
  - Rank file checksums
- REQ-136 [state] While the exam is JEE, the Stories row shall show six rings in this order: Physics, Chemistry and Maths, each as "Class 11" then "Class 12". Subject on the first line, "Class 11" or "Class 12" on the second.
- REQ-137 [state] While the exam is NEET, the Stories row shall show eight rings in this order: Physics, Chemistry, Botany and Zoology, each as "Class 11" then "Class 12".
- REQ-138 [state] While the rings don't all fit the screen width, the Stories row shall scroll sideways, keeping its height. (JEELIVE's row)
- REQ-139 [event] When the student taps any story ring, the system shall show "Stories jald aa rahi hain". (REQ-28 stays)
- REQ-140 [unwanted] If `/api/app/home` cannot be reached, then Home shall draw the built-in 6-ring or 8-ring row for the chosen exam.

**Superseded:** REQ-27 (four rings named "Class 11 Formulae" … "Class 12 Concepts").

## Quality requirements
```
Q-18 Tag: Integrity.CopyComplete
     Scale: % of source cards (after dedupe by id) present in Wit Cards' database
     Meter: content report vs a fresh count of the reference files
     Must: 100
     Plan: 100
```
```
Q-19 Tag: Integrity.Unchanged
     Scale: random cards whose fields equal the source exactly, out of 500
     Meter: script, 500 random ids across all exams
     Must: 500
     Plan: 500
```
```
Q-20 Tag: Syllabus.Accuracy
     Scale: chapters missing, extra or misnamed against the official syllabus + NCERT lists
     Meter: tester compares the backbone with the named sources, every subject and class, both exams
     Must: 0
     Plan: 0
```
```
Q-21 Tag: Integrity.Linkage
     Scale: % of Rapid Fire cards linked to a backbone chapter
     Meter: content report
     Must: 99
     Plan: 100
```
```
Q-22 Tag: Server.ContentSpeed
     Scale: ms p95 of /api/content/syllabus (both exams) and /api/content/chapters/{id}
     Meter: 50 sequential curl calls each
     Must: 300
     Plan: 100
```
```
Q-23 Tag: Lightness.SyllabusPayload
     Scale: KB (gzip) of one /api/content/syllabus answer
     Meter: curl with gzip
     Must: 80 (estimate)
     Plan: 30 (estimate)
```
