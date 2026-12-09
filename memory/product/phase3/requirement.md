# Phase 3 · Isolated suite baseline II: engines (G0, part 3 of 4)

Phase version: phase-3
Context: `../overview.md`; pockets: `../plan/G00_G01.md` › Phase 3; fixed A / Y / Z: `../plan/README.md`. Same method and rules as Phase 2 (`../phase2/requirement.md`, REQ-25..36 apply here unchanged, with "engine" in place of "exam-core"). Phase 2 delivered: ledger `/app/memory/neetlive/suite_ledger.csv` (140 rows: 43 PASS, 23 FAIL, 61 SKIP, 13 OBSOLETE; 0 proven defects), runners `scripts/neetlive/{a6_index,run_suites,build_ledger,fail_digest}.py`, `FIX_LIST.md` leads C1–C3, rule "old pytest suites run serially (-n0)".

## Overall goal
Run every remaining A6 suite (the engines) once, alone, through the lock, add one ledger row each, and complete the "needs content" list. **No application code changes.** Re-use the Phase 2 scripts; extend, don't rewrite.

Engine scope (A6 rows whose module is one of): book_reader, chapter_reader, book_cutter, book_cuts, book_publish, draft_preview, picture_proof, picture_hold, sandbox, pdf_organiser_worker, smart_pdf_worker, chapter_book_organiser_worker, excel_organiser_worker, office_worker, book_replace, book_delete, step_guard, chapter_split, chapter_books, written, master, structure, catalog, series_admin, live_series, series_board, series_streak, series_insights, test_pass, test_accounts, qa_cleanup, choice, choice_shuffle, high_chance, hc_*, t200_*, solution_rules, solution_live, levels, class_levels, question_tags, matched_*, yaad_*, card_*, bank_*, exam_pack, exam_cards, card_join, seo_*, guides, ceo, ceo_signups, app_connect, rapid_fire_link, app_first, storage_health, storage_move, integrity, machine, final_check, shared_cache, competitions, contacts, dreams; plus every A6 row not yet in the ledger (the ledger must end with one row per A6 suite: 596).

## Functional requirements
- REQ-37 [always] Every A6 suite not yet in the ledger shall be run exactly once in this phase, through the lock, on its own `tejas_isolated_*` database.
- REQ-38 [always] At phase end the ledger shall hold exactly one row per A6 suite (596 rows), with every column filled.
- REQ-39 [always] `/app/memory/neetlive/NEEDS_CONTENT.md` shall list every suite of class "needs content" with the content it needs (kind, e.g. "JeeLive AITS book PDF") and the NeetLive phase where NEET content of that kind arrives.
- REQ-40 [always] Every suite that opens a PDF shall do it only inside the sealed worker, as the code already does (record any suite that bypasses the sandbox as a lead, without changing code).
- REQ-41 [always] Every paid-AI path exercised by a suite shall be stubbed: 0 real AI calls, 0 spend.
- REQ-42 [unwanted] If an engine suite needs JeeLive data (a real book, a real workbook, a live URL), then the ledger shall mark it "needs content" or OBSOLETE with that reason, never fetch it.
- REQ-43 [always] Phase 3 shall change no file under `backend/tejas/`, `backend/server.py` or `frontend/src/`; tracked test evidence files rewritten by old suites shall be restored from git (copies kept under /root/p2/).
- REQ-44 [always] The G0 entry shall get a Phase 3 block with totals across all 596 rows (PASS, FAIL by class, SKIP, OBSOLETE).

## Quality requirements
Q-7, Q-9, Q-10, Q-11 from Phase 2 apply unchanged.
```
Q-12 Tag: Coverage.AllSuites
     Scale: A6 suites without a ledger row
     Meter: script comparing A6 to the ledger
     Must: 0
     Plan: 0
```
```
Q-13 Tag: Money.NoSpend
     Scale: real AI calls during the phase
     Meter: AI key swapped for a dead stub + log grep
     Must: 0
     Plan: 0
```
