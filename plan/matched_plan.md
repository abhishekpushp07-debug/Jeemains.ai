# Matched Admin — Phase 1 plan (owner-only, zero AI, student pages and publishing Off)

Requirements: the owner's book (memory/MATCHED_TAG_BANK_NOTES.md). Owner decisions, 28 Nov 2026:
- The owner uploads in Super Admin (Excel and PDF); tags join by themselves. A paper not on the website yet waits ("Paper ka intezaar") and joins when its upload's questions are read.
- A match from an AITS day after the exam shift counts like any other (overrides the book's pre-exam-claim exclusion; Phase 2).
- Data in MongoDB (the website's database), originals in Supabase private storage, as the rest of the website. New collections only (tejas_matched_*).

Identity: AITS ID `AITS-M01-Q01` = mock 1, Q 1; the website's question record (tejas_question_records, "Jod") under the address `AITS Mock 01 / Q1`,
id = identity('question-record', 'jee-main', 'aitsmock', mock, q). Locks before joining: subject, MCQ/numerical, printed key.
Precedence per field: owner > Source A (ChatGPT workbook) > Source B (Claude workbook). Difficulty = floor((25C+24R+21E+10F+10I+10T+50)/100), server only.

Pockets (each: new checks + old suites + browser walk where there is a screen; nothing outside its own files unless listed):
- M1 rules + readers (pure): tejas/matched_rubric.py, tejas/matched_sources.py. Real workbooks + broken fixtures. No database, no route.
- M2 files: upload slots (chunked, sha-256, idempotent), originals to Supabase private; owner-only routes; tejas/matched_files.py.
- M3 import: dry run (ready / paper waiting / needs review / rejected), apply, source rows append-only, cards with provenance, owner edits survive re-import.
- M4 join: cards ↔ question records with the locks; waiting rows join after "Jod banao" (one guarded call added to question_records.rebuild); issue list seeded with the book's defects.
- M5 screens: Super Admin › Matched (intake, 50-mock grid, cards, A vs B, edit, history, issues).
- M6 export (xlsx, formula-safe) + PDF page view (Atlas / Tag Cards page of a card).
- M7 full regression, testing agent, handover notes. Deploy only on the owner's word "deploy".
