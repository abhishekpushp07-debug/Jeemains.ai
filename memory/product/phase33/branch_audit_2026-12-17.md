# Phase 33 — every-branch audit (17 Dec 2026, $0, dry runs only, nothing applied)
Repo abhishekpushp07-debug/Jeemains.ai · we hold content_cards = 23,761 (JEE Main P 5,292 · C 4,492 · M 4,046 · BITSAT Eng 1,416 · LR 912 · NEET UG P 2,610 · C 2,095 · NEET Biology 2,898 = 2,880 + 18).

## 1. Sync dry run per branch (paths: backend/rapidfire/cards, neetlive/content/cards, backend/rank_data)
| branch | last commit | new | changed | unchanged | removed |
|---|---|---|---|---|---|
| Wit-circle | 14 Dec 07:30 | 0 | 0 | 23,761 | 0 |
| App | 11 Dec 07:07 | 0 | 0 | 23,761 | 0 |
| emergent-dec-17 | 17 Dec 19:36 | 0 | 0 | 23,761 | 0 (+1 rank file staged: backend/rank_data/neet_2026.json.gz) |
| main, Neetlive, Witcards, emergent-dec-14, emergent-dec-16, claude/agent-rules-and-skills | — | 0 | 0 | 0 | 23,761 |
"Removed" on those six only means the three card folders do not exist there (different apps: JeeLive/NeetLive "tejas" code, Witcards app code). They hold no Rapid Fire card files — never apply them.
Card-file blob SHAs: Wit-circle == App == emergent-dec-17 (142 + 84 files).

## 2. Card/question content OUTSIDE our synced paths
A. Wit-circle (also App, emergent-dec-17, identical): backend/rapidfire/expansion/candidates/ — 110 files, 11–18 MB total, fields prompt/options/answer/explain/subject/chapter/topic.
   21,541 items; ~11,320 not held (by prompt): JEE Physics 3,472 · Maths 3,000 · Chemistry 1,817 · BITSAT LR 1,839 · English 1,192. Zero Biology.
   Plus expansion/coverage.json, syllabus.json, tags.json (metadata).
B. Wit-circle + emergent-dec-17 only: backend/wc_cards_sourced.json (4.68 MB; same blob copy at plan/witcircle/v8/factory/data/wc_cards_sourced.before_tmp_wipe.json). Made 13 Dec, batches pilot-1, bio-pictures-1, bio-text-1, pc-pictures-1; 1,229 pictures, 1,309 attachments.
   3,693 MCQs, 0 held: Biology 3,292 (all 32 NEET chapters; sources wikimedia-commons 2,031 all subjects, neet-pyq-examside 1,516, ncert-exemplar 88, ncert-figure), Chemistry 310 (Chemical Bonding 184), Physics 91 (Kinematics 42).
   Biggest Biology chapters: Animal Kingdom 326, Plant Kingdom 261, Cell 214, MBI 203, Morphology 198, Human Reproduction 183, Body Fluids 181, Sexual Repro FP 171 (we hold 90–96 each).
C. main, Neetlive, emergent-dec-14, claude/agent-rules-and-skills (same blobs): backend/resources/jee_pyq.json.gz (30 JEE Main PYQ shift sets, ~4,500 question objects) and backend/resources/jee_chapters.json.gz (78 chapter sets, ~3,900 question objects) — JeeLive mock/PYQ tests, a different product, not Rapid Fire. data/jee_pyq/source_audit = 914 json + 32 pdf (OCR audit, ~462 MB), data/chapter50/*.parsed.json, reference/github/*.parsed.json (parsed chapters, not cards).
   Neetlive: no NEET question bank anywhere in the tree; memory/neetlive and scripts/neetlive are ledgers, inventories and tools (per A4_COLLECTIONS: "NeetLive starts with an EMPTY database of its own").
D. Witcards, emergent-dec-16: app data only (backend/data/bundle, rank, colleges, syllabus); no question banks.
E. Zips: handoff/JEELIVE_Partner_Code.zip (329 entries, 1 rapidfire json), JEELIVE_Rank_RapidFire_Stories_Build_Guide.zip (8 example json) — samples only.
F. DB dumps: no *.bson, mongodump or seed exports on any branch; only small test fixtures (tests/fixtures/aits_analysis, website_analysis_samples, backend/tests/fixtures/exam_pack_test.json, tests/fixtures/tejas200_keys.json).
Reports: /app/backend/data/sync/reports/2026-12-17T2015*-dry-run.md
