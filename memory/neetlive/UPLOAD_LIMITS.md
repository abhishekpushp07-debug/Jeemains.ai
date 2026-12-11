# NeetLive upload limits (Phase 39, measured from the code; MACHINE values unless marked LOCAL)

| What | Limit | Where |
|---|---|---|
| Book PDF (mock book, chapter-wise book, PYQ paper PDF) | 100 MB, unlocked, starts with `%PDF-` | `tejas/book_pdf.py` LIMIT, `book_pdf_worker.py` |
| Upload part (new books) | 6 MB, each sha256-checked; wrong sha → 422 and nothing saved; a dropped part is resent after choosing the same file again | `tejas/book_store.py` PART, `book_imports.part` |
| Upload part (books started before Phase 33) | 512 KB | `book_store.CHUNK` |
| Time for one part on the server | 180 s for 6 MB (30 s for 512 KB); then 408 "Retry this part" | `book_imports.part` |
| Half-sent upload | kept; shown on the Machine screen after 15 minutes without a part ("15 min se ruke upload") | `tejas/machine.py` upload_row |
| Pages read per step | 100 (a stopped step carries on from the saved pages) | `book_worker.PAGES_PER_STEP` |
| Page size | 1–4000 pt each side; page text ≤ 150,000 characters; one picture ≤ 8 MB | `book_pdf_worker.handle` |
| Sealed reader worker | 1 GB memory, 35 s CPU, 32 open files, no file writes, no network, uid 65534; 90 s wall per call of ≤ 40 items | `pdf_organiser_worker.seal`, `book_pdf.run` |
| Score 200 / 650 release PDF, Matched PDFs (Phase 39 S1 worker) | 150 MB (the Matched Question Atlas); release read 270 s CPU / 300 s wall; pictures 120 s CPU / 150 s wall; other checks 35 s / 60 s | `tejas/pdf_seal.py`, `pdf_seal_worker.py` |
| Score 200 / 650 upload part | 4 MB sha-checked | `t200_store.CHUNK` |
| Matched files | Source A / B workbook 40 MB each, Engine Pack zip 20 MB, Question Atlas PDF 150 MB, Tag Cards PDF 80 MB | `matched_store.ROLES` |
| Picture badlo source | image or PDF up to 20 MB, chunked | Phase 38 |
| Paper organiser (pasted / PDF papers) | 100 MB per file, 1–300 pages, pages ≤ 2000 pt, 55 s | `tejas/sandbox.py`, `pdf_organiser_worker.open_pdf` |
| Storage keys (LOCAL NeetLive) | root `neetlive/`; new objects `neetlive/books/<id>/…`, `neetlive/written/<id>/…`; objects written before Phase 39 stay at `neetlive/jeelive/…` and are read back as stored | `site.json` storage_root + inner_folder |

Measured capacity: see `BIG_READ_P39.json` and the Phase 39 capacity notes in `CAPACITY_P39.md`.
