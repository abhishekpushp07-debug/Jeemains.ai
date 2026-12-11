# G4 "The content" — gate record (Phases 33–39 + 42), Dec 2026

| Phase | What | Independent test |
|---|---|---|
| Phase 33 | The reader on a NEET book (100 MB, 6 MB parts, sealed reader worker) | iteration_391 |
| Phase 34 | Cutter v4, checks and the Fix list | iteration_392 |
| Phase 35 | Draft → preview → publish with picture proof → Live; status menu; Key sudhaaro + versioned re-grade + note; hold lifted | iteration_393, retest iteration_394 |
| Phase 36 | ChapterSplit for Physics / Chemistry / Botany / Zoology | iteration_395 |
| Phase 37 | PYQ with key import + mismatch, Write a mock, pasted paper | iteration_396 |
| Phase 38 | Picture badlo, the Library (restore / ZIP / delete for good), the 2027 one-paper lock, NEET A–D only | iteration_397, retest iteration_398 |
| Phase 39 | Big books, robust uploads, all five PDF paths sealed, NeetLive inner folder for new writes | iteration_399 |
| Phase 42 | Proof of content: every road on one fresh database; preview fixtures; owner summary | see NEETLIVE_GATES.md › Phase 42 |
| Phases 40–41 | The owner's real papers | parked, owner-pending (replaced by the first-real-paper pass in G4_OWNER_SUMMARY.md) |

Proof (Phase 42): `tests/g4_proof_iso42.py` runs the eight content roads one after another on ONE fresh isolated NEET database, reusing each road's own makers and checks:
Fix list (read + cut + fix) · Draft → preview → publish with proof → Live → two TEST students scored 360 / 400 → Key sudhaaro → re-grade 359 / 395 → note ·
ChapterSplit (switch On in TEST) · PYQ key import + mismatch, Write, paste · PYQ Live · the 2027 paper (after the PYQ road's 2027 paper goes to the Library) ·
Picture badlo on Live · Library restore / ZIP / delete. It is in REGRESSION_SET.txt.

Preview fixtures for the owner-side check: TEST_NEET_FIXTURE_MOCK_1 (Live), one TEST Draft mock (cut, not Live), one TEST PYQ 2025 Live; Chapter-wise Off. See test_credentials.md › TEST fixtures.

Closed notes: FIX_LIST L1–L5 (sandbox-bypass leads) closed by Phase 39 S1; stuck uploads get "Library mein bhejo" (Phase 42).
Open for the owner (not blocking G4): PENDING_OWNER.md (real papers, production storage capacity in Phase 91, production 6 MB part limit, series dates, landing words).
Numbers: routes 495 / 538; speed within +5 % (interleaved A/B, see NEETLIVE_GATES.md › Phase 42).
