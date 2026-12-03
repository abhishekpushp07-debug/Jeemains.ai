# High Chance 900 · Phase 1 · Pocket 1: where a High Chance PDF shows today (look only, nothing changed)

Checked 2026-12-03 by reading the code and by `backend/tests/hc_where317.py` (isolated test DB, 28/28, 34 places; raw lines in
`p1_where_hc.json`). No app file was changed in this pocket.

## How a High Chance PDF is stored
- New machine PDF: `tejas_books` with `payload.destination.high_chance = <Subject>` and `section_id = high-chance:<subject>:<mocks|chapters>`
  (not a real section). Its tests: `tejas_sets` with `high_chance_upload`, `qa_only`, `audience: restricted` (owner only), no section.
- Older "Purane uploads": `tejas_imports` with `high_chance = <Subject>`.
- The list: `tejas_hc_items`; each question keeps `import_id` = the test id (machine) or the upload id (older). "Hatao" on one question
  today only sets `removed: True`. Pictures are read from the PDF's own storage (`c_refs`), so the storage must never be erased.
- A student's mock is a copy (`tejas_choice_papers`, `test_kind: high_chance`): nothing done to the list changes a mock already made.

## Where it shows, and what can be done there
| Place | Shows the HC PDF? | What the owner can do there today |
|---|---|---|
| Super Admin › High chance (subject) | Yes: PDF, its tests, older uploads, list | Test banao, Dobara chalao, List mein jodo, one question Hatao / Wapas lao, tags sheet |
| PDF ke pages `/super-admin/upload?book=` (HC "Pages" link) | Yes (opens) | Pause, Retry, Dobara padho, **Remove access**, per-mock controls |
| Chapters `/super-admin/chapters/:id` (chapter-wise HC) | Yes | Chapter starts and details |
| Fix list and Fix page | Only while a mock waits for a fix (by design: FixList links HC to its page) | Fix the cut |
| Live ke liye taiyaar (Ready desk) | Only while a mock is ready and unpublished (HC makes tests by itself) | Open its list |
| Master › JEE Main types (mocks, chapters, PYQ) | **No** | - |
| Master summary, Library | No (no path today moves an HC PDF to the Library) | - |
| Machine status | Only while the PDF is stuck, failed or waiting for storage | Dobara chalao |
| Delete for good (type DELETE) | Refused once a test was made ("students ke liye test ban chuka hai") | - |
| Question records (JEE Main) | **Chapter-wise HC PDF: yes**, counted as a JEE Main chapter-wise source; mock-wise: no | Owner's question links page |
| `/api/admin/books`, `/api/admin/overview` | Yes / only while reading (the website does not read these) | - |
| Studio imports list | No (older HC uploads are left out) | - |
| `/studio/imports/:id` (HC "Dekho") | Yes (opens) | Schedule and Live are refused for HC uploads (imports.py) |
| Student catalogue `/api/my/sets` | No; a student cannot open or start an HC test | - |

## The gap Phase 1 closes
Today's **Remove access** on the PDF's own page takes the PDF and its tests off the High Chance page, but **its questions stay on the
list**, students still see them and can still make a mock with them (proved in the test). There is no way to bring a removed PDF back.

## What pockets 2-13 must respect (from this check)
1. "Hatao" stops the machine the way delete-for-good does (`removed: True`, the step's lock taken away, so a running step cannot save);
   then every list above already leaves the PDF out (they all read `removed: False`). Nothing is erased: no storage, no record.
2. Only the PDF's own questions leave the list, each marked with this removal, so "Wapas lao" brings back exactly those.
3. Remove access on an HC PDF's page must not be used for High Chance (it leaves the questions behind): it points to High Chance › Hatao.
4. Question records reading chapter-wise HC PDFs as JEE Main sources is today's behaviour; a removed PDF leaves them like any removed
   upload. Whether HC PDFs should be JEE Main sources at all is an owner decision for later (not changed in Phase 1).
5. Found while building (code read, not changed): Library's "fresh start" (`library.clear_uploads`) sends every non-removed upload to the
   Library, High Chance PDFs included; a later Library "delete for good" there could erase the storage the HC list's pictures read.
   Owner decision for later; Phase 1 does not touch it.
