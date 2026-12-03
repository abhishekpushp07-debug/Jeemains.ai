# Phase 5A — High Chance "Poori PDF, AI se" (2026-12-03, preview only, NOT deployed)

Why: live RCA — all 3 HC lists empty (tejas_hc_items 0). Physics 978f63d7 stopped at 100/502 (chapter mark on solution page), Maths 9e7b58aa 436 pages but questions on 5 pages + 3 held (no keys), Chemistry fb8fbf58 stuck uploading.

## Built
- `tejas/hc_ai_read.py`: AI reads a page image as DATA (questions + box, inline answer, answer keys, solutions, heading, continued_box). Raw reply tidied item-by-item here (`tidy`/`_fit`; not inside astra) → extra fields dropped, long text cut, 'numerical'→'integer', broken items counted as `dropped`. `assemble`: continuation only to the very next page (questions and solutions), numbering restarts = new run, keys go to earliest question without an answer (else checked against an inline answer → conflict), `answer_of` finite plain numbers only, `bare()` strips "Chapter 3:" / "03 " but not "3D". `chapters()`: printed heading → official NTA unit, else AI 40/batch, each batch saved in `tejas_hc_sorted`, tick() keeps book alive. `take_page` 600/day own allowance (DuplicateKey retry), `give_page` on real outage.
- `tejas/hc_whole.py`: worker step — 4 pages/step into `tejas_hc_pages`, unreadable page kept as not-read and goes on; then join, crop each question/solution into private rendered_png files, items into `tejas_hc_items` (import_id = book id), unusable into `tejas_hc_held` (upsert, no deletes). Result in `payload.hc_result`.
- Hooks: `book_models.UploadInput.hc_whole`; `book_imports.create` (HC + jee-main:mocks only; place `high-chance:<subject>:whole`); `book_worker` `WholeDone` right after receive (nothing else of machine runs); `hc_pdf.facts` owners include book id (Hatao/Wapas lao); `high_chance.machine_books_of` + `whole_of`.
- UI: `HcMachine.js` single upload button (Chapter-wise/Mock-wise choice removed), `WholeRow` (Hindi waiting text, x/y page, result once, Theek karo list read-only), wording in `HcAdmin.js`; `uploadBook.sendBook({whole})`.

## Tests
- hc_ai_read322 14/14, hc_whole322 17/17 (student makes/takes/scores a mock from AI-read questions; budget stop + resume), test_hc_whole_review_t1_323 30/30 (pytest, dummy MONGO_URL), ui_hc_whole_t1_323 27/27, ui_hc_remove318 23/23 (adapted to one-button flow), ui_hc277 46/46; 21 API suites passed before the review fixes (book machine untouched by fixes).
- Real AI: synthetic page PASS; real Chemistry book page 707 + key page 723 → question + 4 options, 16 keys, joined key A, chapter "Redox Reactions and Electrochemistry".
- NOT verified: a full real 400–500 page book end-to-end (cost/time); production.

## Next
- "Theek karo": owner fills the answer / chapter there.
- Owner-settable daily AI page limit.
- After publish: owner re-uploads the 3 live PDFs with the new button.
