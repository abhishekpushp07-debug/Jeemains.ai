# High Chance 900 · Phase 1 (approved 2026-12-03: "Code start"; switches Off / test account / all; counted confirm box; Random = last 200 mocks)

Only Phase 1 is approved. Phases 2-10 each need the owner's approval after Phase 1 is independently verified.

## Built (2026-12-03)
| Pocket | What | Where |
|---|---|---|
| 1 | Look-only map: 34 places, findings | `P1_01_WHERE_HC.md`, `p1_where_hc.json` (before), `tests/hc_where317.py` |
| 2 | Hatao for a main-machine HC PDF: machine stops at once (removed + lock taken away, the running step cannot save), its private tests withdrawn, only its own listed sawaal off (marked `removed_with`) | `tejas/hc_pdf.py` `remove_pdf` |
| 3 | Same for an older upload (`tejas_imports.hc_removed`, hidden from "Purane uploads", cannot join again) | `hc_pdf.py`, `high_chance.uploads_of/add_upload` |
| 4 | Count first, nothing written: tests to hide, sawaal to leave, already off, "machine on it" | `GET /api/admin/high-chance/{exam}/pdfs/{book|upload}/{id}/remove` |
| 5 | Wapas lao: only that removal's sawaal, at the end in their old order, chapter/tag/score kept; 2000 cap (422) | `POST .../restore` |
| 6 | An unfinished PDF carries on from its saved pages after Wapas lao (state worked out as Resume does, dispatched) | `restore_pdf` |
| 7 | Removed HC PDF in no list (type pages, Fix, Ready, Library, machine status, books, question records); its page 404; old buttons do nothing. Old "Remove access" on any HC PDF now refused (409) pointing to High Chance "Hatao" | `book_imports.control` (1 guard line) |
| 8 | Owner log: `tejas_audits` ("High chance PDF removed/restored") + `tejas_hc_pdf_removals.events` | `hc_pdf.py` |
| 9 | Red "Hatao" on each PDF and old-upload row, counted confirm box ("Nahi" / "Haan, hatao (N sawaal)") | `components/highchance/HcRemove.js` |
| 10 | "Hataaye hue (n)" closed area with "Wapas lao"; a sawaal gone with its PDF shows "PDF ke saath gaya" (cannot be put back alone, 409) | `HcRemove.js`, `HcAdmin.js`, `high_chance.remove/owner_items` |
| 11 | "Saare tests list mein jodo" per PDF: PDF order, once each, counts in the message | `POST .../pdfs/book/{id}/add-all` |
| 12 | Names Physics 300 / Chemistry 300 / Math 300 (HC only; Student Choice names unchanged); owner header "~300 sawaal" | `lib/highChance.js` BOX, `AdminHighChance.js` |
| 13 | A pick made from a list read before Hatao: existing clear 422 "List dobara kholo"; the pick page now reloads the list itself and says so | `HcParts.MockSheet onStale`, `PickList.js` |
| 14 | Isolated checks | `tests/hc_remove318.py` (87/87), `tests/hc_remove318_t1.py` (34/34, independent testing agent), `tests/ui_hc_remove318.py` + `runners/hc_ui_remove318.sh` (23/23 desk + 390 px) |

## Independent verification (2026-12-03, /app/test_reports/iteration_316.json)
No critical issue. Hardening done after it: Hatao checks the PDF really changed (else 409, its mark set `void`); Wapas lao refuses (409) if the PDF row changed, before touching anything; a test the machine published at the last moment after Hatao never lists or joins (`high_chance.gone_books`); restored sawaal always go after every existing position. Left as is (cosmetic): the confirm box is edge to edge on phones (shadcn default).

Students' made mocks are copies (`tejas_choice_papers`) and are never touched. Nothing is erased by Hatao (no storage, no record).
New collection: `tejas_hc_pdf_removals` (one row per removal: kind, id, subject, items, tests with their old status, book's old state/paused, events).
Additive response fields only: owner page `subjects[].removed_pdfs`, `items[].with_pdf`.

## Notes for later phases
- `hc_machine308.py` is SUPERSEDED since 1 Dec (Pocket 6); its 4 failures are expected and not from Phase 1.
- Random mode can also get "List dobara kholo" for up to 15 s on another server (cache TTL); unchanged old behaviour, rare.
- Library "fresh start" can move HC PDFs to the Library (see P1_01 note 5): owner decision, untouched.
- Nothing published to jeelive.ai; the app is not changed.
