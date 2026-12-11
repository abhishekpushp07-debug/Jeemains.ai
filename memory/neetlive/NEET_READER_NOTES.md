# NEET reader notes (Phase 33, Dec 2026). What the book reader supports in a NEET book

These notes are about synthetic TEST books from `backend/tests/neet_pdf_maker33.py` (test-only, every page says TEST). Proof: `backend/tests/reader_neet_iso33.py`, isolated DB. Measured numbers: `READER_MEASURE_P33.json`.
The reader reads printed text with fixed rules. No AI reads or cuts anything (the suite counts AI calls: 0).

## Supported prints (measured: 180 of 180 questions found, keys equal to the printed keys)
| Print | Result |
|---|---|
| One column, subject headings Physics / Chemistry / Botany / Zoology, questions `1.` … `180.`, options `(A)`–`(D)` | ready, 180 / 180, keys, worked solutions and options cut |
| Options printed `(1)`–`(4)` | (1)→A, (2)→B, (3)→C, (4)→D (Phase 26 MCQ rule). Keys `(2)` read as B. The cutter still finds the printed digits, and the pieces are named A–D. `printed_labels` stays on the question |
| Numbering restarting per subject (1–45 four times), with the key table and solutions headed by subject | ready. Numbering is per_section, and keys and solutions bind per subject |
| Diagrams (drawn boxes / circles / lines) and ruled tables inside a question | ready. Every diagram and table lies inside its own question's region |
| Chemical formulas with Unicode sub- and superscripts (H₂SO₄, Fe³⁺, x², SO₄²⁻) | ready. The text keeps the characters exactly |
| Bilingual book with a separate Hindi page after each English page | ready. Each Hindi page is recognised (≥ 50 % Devanagari letters), classed `other_language` with its reason and skipped. Its numbers never touch the English sequence |
| Answer key as a grid of `number (key)` cells, 10 pairs a row | read. Since Phase 33, a tight cell such as `100 (D)`, which the PDF gives as one line, is split back into two cells |
| Solutions: a `Solutions` heading, then `Solution N` | read. Since Phase 33, the heading on the page names that page's role |

## Read, but held for the owner (held with a reason, never Live unchecked)
| Print | Reason shown |
|---|---|
| Two-column question pages | "Two-column layout: confirm column boundaries…". All 180 are found and keyed. The owner confirms the columns in the review desk (the JeeLive safety rule, kept) |
| A Hindi line inside an English page | the line is left out of every question, and the page is held with "N Hindi line(s) on this English page were left out…" |
| Answer key printed as four columns of `Q1. (A)` lines | not supported: 92 of 180 keys are read. The rest are held as "missing or conflicting supplied key". No key is guessed |
| Picture-only pages after the paper (the 100 MB TEST book's appendix) | unresolved pages → "Unmapped pages…". The mock is held, with no crash |

## Reader version
- Each book records `reader_version` (now 7), and each page records its own reader in `provenance.reader`.
- LOCAL NeetLive (`site.json auto_reread: false`): a new reader version never re-reads a book on its own. The old version stays on record. The owner can still choose "Dobara padho".
- MACHINE JeeLive default: `auto_reread: true` (unchanged).

## Upload and storage
- New books are sent in 6 MB parts (`book_store.PART`), each checked against its sha256. A part with the wrong sha256 → 422, and nothing is saved.
- Books whose upload began before Phase 33 keep 512 KB parts. Their record names no part size.
- A 6 MB part may take 3 minutes on the server and in the browser.
- The original goes to NeetLive's own storage root (`STORAGE_ROOT=neetlive`). The key is `neetlive/jeelive/books/{id}/original.pdf`: "jeelive" is only the code's folder name. It is never shown in any view, and there is no public URL.

## Sealed worker
- `book_pdf.run` → `book_pdf_worker.py` runs with chroot, uid 65534, seccomp, CPU 35 s, 1 GB address space, no file writes and 32 files.
- `WORKER_ENV` holds only PATH / LANG / thread settings, so there is no secret, database or storage name.
- Asserted: network, socket, reading `.env` / `/etc`, listing `/app` and writing a file are all refused.
- PDF-opening paths still in the API process (FIX_LIST L1–L5) remain for Phase 39:
  - `t200_store.py` `_check` (L1)
  - `render_many` / `page_png` (L2)
  - `t200_read.read_pdf` (L3)
  - `t200_machine` (L4)
  - `matched_store` page count (L5)
- None of the five is on the NEET book-reading path.

## Measured (READER_MEASURE_P33.json)
- 100 MB TEST book: 103,886,848 B, 62 pages, sent in 17 × 6 MB parts.
- Time: the full pipeline took 3.7 s (0.06 s a page), and the worker's text read took 0.014 s a page. The base 40-page book took 0.065 s a page.
- Memory peak of one sealed worker (10 pages, as the reader works): 184.5 MB for text and 187.6 MB for a page picture, within the 1 GB limit.
- The API process grew from 262 to 480 MB. That includes the mocked storage copy of every TEST book.

## Owner-pending
- A real NEET PDF is needed to confirm the print styles: PENDING_OWNER.md, Phase 33, non-blocking.

## Phase 34: the cutter (CUT_VERSION 4)
- Each question gets five pieces (question + A–D) as PNG, plus a lossless WebP copy made from the PNG (`pictures.webp_of`, pixel-checked, cached by hash).
- Pictures are deduplicated by file id: book + picture sha + role. Building a paper again stores nothing new.
- A held cut always carries the cutter's own reason, naming the option, what was printed and where. Example: "Option C ke bahut door daayin taraf kuch chhapa hai…". The owner fixes it in FixMock with the hissa boxes, and the question is cut again and re-checked.
- Phase 34 adds one new hold: a tall figure or table printed right against an option label, with no blank line between them, is held. Before, it was silently put into that option's picture; the eye check found this.
- Measured on the 180-question TEST paper (`CUT_MEASURE_P34.json`): 0.0048 s a question in the sealed worker, 1260 pictures (900 pieces plus a whole-question and a solution picture per question), 3.9 MB PNG and 3.0 MB WebP.
- For Phase 39 (big books):
  - Building a paper's pictures takes about 11 s for 180 questions, because every picture is saved, 8 at a time. A 100 MB book's pictures would be much heavier: measure it there.
  - The cut cache is keyed on CUT_VERSION. Any cutter change re-cuts held and unpublished mocks when they are next matched; published mocks are frozen.
