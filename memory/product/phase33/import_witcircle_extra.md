# Phase 33b — Witcircle extra import (A + B) — 17 Dec 2026

CTO decision: import A `backend/wc_cards_sourced.json` and B `backend/rapidfire/expansion/candidates/` from branch **Wit-circle** (commit d4806c5). $0: code-only gates, no AI. Applied idempotently; nothing deleted.
Tool: `cd /app/backend && python -m features.sync.extra --dry-run | --apply` (features/sync/extra.py; tests tests/test_phase33_extra.py, 9 passed).

## Totals
- Read: A 3,693 cards · B 110 files, 21,541 candidates.
- **Imported 14,819: 14,692 in play, 124 held (out of play, kept for review)** · 415 duplicates not imported (same normalised prompt + options as a card we hold or an earlier one in the import); 10,003 B candidates already held under the same id (the live Rapid Fire bank).
- Pictures: 985 Wikimedia Commons pictures re-hosted in our object storage (`witcards/rf/pictures/`, WebP, largest 79,910 B ≤ 80 KB), author + licence on each (PD / CC0 / CC BY / CC BY-SA only), served by GET /api/rf/pictures/{id}; letters (A, B …) are drawn by the app over the picture. 556 cards we already held got their Commons picture (source `attach`). NCERT (©) pictures: never copied — 69 questions that need one are held; 11 attachments with no free licence skipped. examside: no pictures in the file; past-paper text is labelled with the file's year (e.g. “AIPMT 1996”, “NEET 2024”).
- Review flag: every imported card has review_status `pilot_review_pending`; B cards also carry wc.candidate = true (Phase 70 audits them).

## Per lane → exam → subject
| Lane | Exam | Subject | In play | of which with picture | Held | Duplicates not imported |
|---|---|---|---|---|---|---|
| A | JEE | Chemistry | 91 | 91 | 1 | 49 |
| A | JEE | Physics | 25 | 25 | 2 | 22 |
| A | NEET | Biology | 2,940 | 2,306 | 94 | 258 |
| A | NEET | Chemistry | 146 | 0 | 23 | 49 |
| A | NEET | Physics | 39 | 0 | 3 | 22 |
| B | BITSAT | English | 1,251 | 0 | 0 | 4 |
| B | BITSAT | Logical Reasoning | 1,843 | 0 | 0 | 22 |
| B | JEE | Chemistry | 1,835 | 0 | 0 | 13 |
| B | JEE | Mathematics | 3,044 | 0 | 1 | 39 |
| B | JEE | Physics | 3,478 | 0 | 0 | 8 |

## Held: reasons
| Reason | Cards |
|---|---|
| needs a picture we do not have / may not copy | 71 |
| no explanation | 26 |
| two options are the same | 25 |
| explanation names option C, key says D | 1 |
| explanation names option A, key says C | 1 |

## Served now (after apply)
- Before: JEE 13,830 · NEET 13,093 · BITSAT 2,328 → after: JEE 22,303 · NEET 21,647 · BITSAT 5,422.
- Picker (catalog) totals — NEET: Physics 9,061 · Chemistry 6,777 · **Biology 5,809 (was 2,869)**; JEE: Physics 8,795 · Chemistry 6,418 · Mathematics 7,090 · English 2,667 · Logical Reasoning 2,755.

## Smoke (after apply)
- Sprints (guest, 30 cards each) all HTTP 200 with imported questions: NEET Biology · Animal Kingdom 11/30 new (e.g. AIPMT 1996), JEE Physics 9/30, Mathematics 15/30, English 13/30, Logical Reasoning 23/30, NEET Chemistry 8/30.
- Picture question (wcf-9fe9b695eb9567ca, Geiger–Marsden figure) renders in the app with 5 drawn letters and the line “Picture: Kurzon · CC BY 3.0 · Wikimedia Commons”; GET picture → 200 image/webp 27 KB.
- Re-run dry run after apply: 0 new (idempotent).

## Detail
Per chapter (new in play / held / duplicate / already held) and every held card with its reasons: `/app/backend/data/sync/reports/2026-12-17T202831Z-extra-apply.md`; dry run: `…/2026-12-17T202729Z-extra-dry-run.md`.

## Guards added
- `features/sync/jeelive.py`: `picture` is a local field (LOCAL_FIELDS), so the main card sync never sees the 556 attached pictures as "changed" or strips them (deep snapshot dry run: 0 / 0 / 0 / 0 again; GitHub dry run 0 new · 0 changed · 23,761 unchanged).
- A failed picture upload holds its card ("picture could not be re-hosted"); the next apply re-hosts it and releases the card (2 upload timeouts this run → released on the re-run).
- Tests: tests/test_phase33_extra.py (9) + tests/test_phase33_sync.py (10, branch mock fixed to Wit-circle) = 19 passed.
