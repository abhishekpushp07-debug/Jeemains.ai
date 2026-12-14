# Phase 33 · The reader on a NEET book (G4 "Content in", part 1 of 10)

Phase version: phase-33
Context: `../overview.md`; pockets: `../plan/G04.md` › Phase 33 (B–X); fixed A / Y / Z: `../plan/README.md`; guide `03_SUPER_ADMIN.md`, `08_SAFETY.md`.

G3 is closed:
- Builder independent tests: iterations 374 to 390.
- Orchestrator gate check: `/app/e1_test_reports/iteration_4.json`, 8 of 8 passed, 0 bugs.
- Routes are 492 / 534.
- Preview fixture `TEST_NEET_FIXTURE_MOCK_1`: Live, 180 questions.
- Studio accepts NEET UG. The publish hold stays ON until Phase 35, where it's lifted together with the key-correction picker.

G4 rule: content enters only through the owner's Super Admin screens. Every road is proven with synthetic TEST PDFs on isolated databases. No AI in reading or cutting. The owner's real NEET files are owner-pending pockets that never block other work.

## Overall goal
The book reader correctly reads a NEET book. The proof is a test-only maker for synthetic TEST NEET PDFs, with these variants:
- 180 questions across 4 subjects
- options A to D and the (1) to (4) print style
- an answer key and solutions
- two-column layout
- diagrams and tables
- chemical formulas with sub- and superscripts
- bilingual Hindi + English pages

On these, the reader:
- uploads in 6 MB sha-checked parts
- keeps the original private in NeetLive's own storage
- reads inside a sealed worker (no network, no files, no secrets, asserted)
- finds 180 questions, the subject boundaries, the numbering (including per-subject restarts), the options, the answer-key pages and the solution pages
- writes a page-by-page read record, with held pages and their reasons

Decisions:
- **Reader version:** recorded per book. No automatic re-read when the version changes.
- **Measurements:** reader time per page, and the memory peak on a 100 MB TEST book. Both recorded, honestly measured.
- **Failures:** root-caused. No guessing, no AI.
- **Supported prints:** recorded in `memory/neetlive/NEET_READER_NOTES.md`.
- **Hindi + English pages:** the English text is the one read. Hindi pages are recognised and skipped or held with a reason, never mixed into an English question.
- **(1) to (4) options:** mapped to A to D, consistent with the Phase 26 MCQ rule.
- **Sealed worker:** if the existing reader isn't sealed yet, seal the NEET reading path now, in an isolated pocket. Record which of the five PDF-opening paths remain for Phase 39.
- **Owner-pending:** a real NEET PDF to confirm print styles goes in `PENDING_OWNER.md` (non-blocking).
- Same rules as before: re-run every guard (including the Phase 32 G3 check and the fixture), routes ≥ 492 / 534 with none removed, speed ≤ +5%, TEST data only, isolated databases.

## Functional requirements
- REQ-293 [always] A test-only maker shall generate synthetic TEST NEET PDFs in every variant listed above.
- REQ-294 [event] When the owner uploads a book, it shall go up in 6 MB sha-checked parts, with the original kept private in NeetLive storage.
- REQ-295 [always] The reader shall run in a sealed worker with no network, file or secret access, asserted by a test.
- REQ-296 [event] When reading a TEST NEET book, the reader shall find 180 questions, the 4 subject boundaries, the numbering (including restarts), options A to D (and 1 to 4), the answer-key pages and the solution pages.
- REQ-297 [always] The reader shall write a page-by-page read record, with held pages and their reasons, and record its reader version, with no automatic re-read.
- REQ-298 [always] Reader time per page and the 100 MB memory peak shall be measured and recorded.
- REQ-299 [always] An isolated suite shall pass on every variant. Failures shall be root-caused.
- REQ-300 [always] The reader notes and the owner-pending item shall be written. Guards green. Routes ≥ 492 / 534. Speed ≤ +5%.

## Journeys
- id: JRN-269
  steps: Generate the base TEST NEET PDF (180 questions, 4 subjects, key, solutions); upload as owner on an isolated DB.
  expected: Uploaded in sha-checked 6 MB parts. The original is private in NeetLive storage.
- id: JRN-270
  steps: Read the base book.
  expected: 180 questions, P / C / B / Z boundaries right, numbering 1 to 180, A to D options, key and solutions found, and a page-by-page record.
- id: JRN-271
  steps: Read the two-column, diagrams / tables and formulas variants.
  expected: 180 questions each. Diagrams and tables stay with their question. Sub- and superscripts are intact. Anything unreadable is held with a reason.
- id: JRN-272
  steps: Read the bilingual and (1) to (4) option variants, and a per-subject numbering restart.
  expected: English questions read with no Hindi mixed in. (1) to (4) maps to A to D. The restarts are numbered correctly.
- id: JRN-273
  steps: From inside the reader worker, try network, file and secret access.
  expected: All refused, asserted.
- id: JRN-274
  steps: Change the reader version; reopen a read book.
  expected: The old version is kept on record, with no automatic re-read.
- id: JRN-275
  steps: Read a 100 MB TEST book; measure time per page and memory peak.
  expected: Recorded, with no crash.
- id: JRN-276
  steps: Check the reader notes and the pending item; run every guard; count routes; run the speed median of 3.
  expected: Present. Green. Routes ≥ 492 / 534. Speed ≤ +5%.
