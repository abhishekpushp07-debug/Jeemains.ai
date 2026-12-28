# Phase 125 evidence: R1 official file intake (28 Dec 2026)

## Results
- **58/58 official URLs have a definitive outcome (Q-12501).** Outcome counts for the 58: {'fetched': 38, 'needs_ocr': 1, 'failed': 11, 'rejected': 8}. Iteration 106: 4 UP index pages showing the 2026 cycle (one an empty page) were moved to rejected.
- The owner's text adds 20 more URLs:
  - truncated duplicates (line breaks)
  - 2024/2026 paths
  - 2 non-official news pages, rejected
- **Fetched official PDFs by state:** {'BR': 6, 'WB': 3, 'KL': 10, 'MP': 1, 'MH': 3, 'TN': 8}. All are 2025-cycle, confirmed from the file's own text, plus the official index pages.
- **Stored:** 50 originals, 61 MB, unchanged, in private `research-cache/state-quota-2025/<STATE>/<sha12>-<name>`. JRN-12502: a re-download hashes back to the same SHA-256 (test).
- **Methods:**
  - **pod:** httpx, 60 s.
  - **crawl tool:** KEA answers only as extracted text (no original bytes, so nothing can be hashed or stored). The Gujarat ncode host fails with a proxy tunnel error.
  - **Wayback:** availability API + `id_` original bytes. No captures exist for the KEA, Gujarat, MP-cutoff or DMER failures.
- **Blocked states:**
  - **Karnataka (KEA):** every file times out from the pod, and crawl gives text only.
  - **Gujarat (ncode.in):** pod and crawl both fail.
  - **UP:** only web pages were found, and they show the 2026 cycle.
  - **RJ / PB:** no official 2025 file.
  - The owner can upload these (`ingest.md`, `ingest_upload.py`).
- **Image-only PDF:** one MH s3waas PDF (2025/06) has no text layer. It is stored and marked `needs_ocr`, because the 2025 cycle can't be confirmed from its own text yet.
- **Privacy (Q-12502):** 0 names / roll numbers in `register.json` / `register.md` (scan + test). Candidate-wise lists are flagged `aggregate_only`.
- **Hints (REQ-12506):** 437 lines from the owner's aggregator-built ranges PDF are in Mongo `sq2025_hints` (`served: false`). No API reads them.
- **Nothing student-visible changed (REQ-12508):** NEET states ON are still MH and BR (test).
- **Toolchain:** pdfplumber (the table reader) + poppler `pdftotext -layout` (the second, independent reader for 20/20 spot-checks). Big files run `nice -n 10 prlimit --as=3 GB`. `register.json` is the restart-safe checkpoint (one write per URL).
- **AI spend:** $0.

## Files
- `intake.py`: the three-way fetch, hash, store and classify.
- `build_register.py`: `register.md`, the hints table and the privacy scan.
- `ingest.md` + `ingest_upload.py`: the owner upload path.
- `register.json`, `register.md`.
- `/app/backend/tests/test_phase125_register.py`: 7 tests.
