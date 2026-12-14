# Phase 34 · Cutter, checks, Fix list (G4 "Content in", part 2 of 10)

Phase version: phase-34
Context: `../overview.md`; pockets: `../plan/G04.md` › Phase 34 (B–X); fixed A / Y / Z: `../plan/README.md`.

What Phase 33 delivered:
- The reader reads synthetic NEET books in 10 variants (`tests/neet_pdf_maker33.py`), with no AI.
- The sealed worker is asserted. Upload is in 6 MB sha-checked parts. The reader version is shown, with no auto re-read on NeetLive.
- 100 MB book: 0.06 s a page, 184.5 MB peak.
- Independent test: iteration 391, 0 critical. Routes are 492 / 534. The publish hold stays ON (lifted in Phase 35).

## Overall goal
The cutter turns each read NEET question into five pictures (question, A, B, C, D):
- a PNG source plus a WebP copy
- deduplicated by hash
- one cut record per question
- a crop-boundary check that never lets a crop cross text or a diagram (failed cuts are held with a precise reason)

The owner's Fix list shows NEET mocks under its "Fix karna hai" and "Live ke liye taiyaar" tabs. The FixMock flow lets the owner adjust a question's hissa (its cut region). Everything works at laptop and 390 px, with the owner's Hinglish labels unchanged.

Decisions:
- **Measurements:** cut time per question, and pictures plus bytes per 180-question paper (about 900 pictures). Both honestly measured.
- **Eye checks (TEST):** check diagram-heavy Botany and Zoology and formula-heavy Chemistry by eye on rendered TEST cuts. Save contact sheets in `memory/neetlive/p34_eye/`.
- **No AI** during cutting, asserted.
- **Records:** the cutter version per book, the cut-failure ledger in `memory/neetlive/LEDGER_P34.csv`, and notes for Phase 39 (big books).
- **Storage name:** clarify the "jeelive"-named storage folder mentioned in Phase 33. Write down exactly where it is, whether anything still writes to or reads from it, and whether it's under NeetLive's own root. If NeetLive code writes new objects there, move new writes to `neetlive/…` now in an isolated pocket (old objects stay readable). Otherwise leave it for Phase 39. G1 claimed storage separation, so check it honestly.
- **Untagged papers:** the question-tags lookup may return an empty list for a paper with no tag file. It's on the Phase 49 list, and can be fixed here only if it's trivial and isolated.
- Same rules as before: re-run every guard (the G3 check, the fixture and reader_neet_iso33), routes ≥ 492 / 534 with none removed, speed ≤ +5%, TEST data only, isolated databases.

## Functional requirements
- REQ-301 [event] When a read NEET book is cut, each question shall get five pictures (question, A to D), as a PNG source with a WebP copy, deduplicated by hash, with a cut record.
- REQ-302 [always] A crop that crosses text or a diagram shall be held with a precise reason (page, question, what was crossed).
- REQ-303 [always] The Fix list shall show NEET mocks under the "Fix karna hai" and "Live ke liye taiyaar" tabs.
- REQ-304 [event] When the owner adjusts a hissa in FixMock and saves, the question shall be re-cut and its pictures and record updated.
- REQ-305 [always] Cut time per question and pictures and bytes per 180-question paper shall be measured. The cutter version shall be recorded.
- REQ-306 [always] Diagram-heavy Botany / Zoology and formula-heavy Chemistry cuts shall pass an eye check on TEST books.
- REQ-307 [always] No AI call shall happen during cutting. The Hinglish labels shall be unchanged.
- REQ-308 [always] The cut-failure ledger, the Phase 39 notes and the storage-name finding shall be written. Guards green. Routes ≥ 492 / 534. Speed ≤ +5%.

## Journeys
- id: JRN-277
  steps: Cut the base TEST NEET book on an isolated DB.
  expected: 180 × 5 pictures (about 900), PNG + WebP, deduplicated, one cut record each. Time and bytes recorded.
- id: JRN-278
  steps: Cut a TEST book with a question whose crop would cross a diagram.
  expected: Held with a reason like "Page 5: Q1: crop boundary crosses…".
- id: JRN-279
  steps: As owner, open the Fix list at laptop and 390 px.
  expected: NEET mocks appear in "Fix karna hai" / "Live ke liye taiyaar". Labels unchanged. No sideways scroll, no page errors.
- id: JRN-280
  steps: Open FixMock on the held question; adjust its hissa; save.
  expected: Re-cut, pictures updated, and it moves to "Live ke liye taiyaar" when clean.
- id: JRN-281
  steps: Open the contact sheets of the Botany / Zoology diagrams and the Chemistry formulas.
  expected: Nothing clipped, and each formula intact.
- id: JRN-282
  steps: Assert no AI call during cutting; run the Hinglish label diff.
  expected: 0 AI calls. Diff = 0.
- id: JRN-283
  steps: Check the ledger, the Phase 39 notes and the storage-name finding; run every guard; count routes; run the speed median of 3.
  expected: Present. Green. Routes ≥ 492 / 534. Speed ≤ +5%.
