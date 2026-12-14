# Phase 37 · PYQ, Write a mock, pasted paper (G4 "Content in", part 5 of 10)

Phase version: phase-37
Context: `../overview.md`; pockets: `../plan/G04.md` › Phase 37 (B–X); fixed A / Y / Z: `../plan/README.md`.

What Phase 36 delivered:
- ChapterSplit for 4 subjects (82 names, subject pick, starts, unknowns held, fix flow).
- Chapter tests on the Phase 28 rates.
- The Chapter-wise switch Off hides chapter tests everywhere.
- Immutable caching for hash-named public pictures. Preview's Cloudflare forces no-cache, so production is checked after deploy.
- Speed back within +5% (start 7.4 / submit 5.7 ms).
- Independent test: iteration 395, 0 critical. Routes are 493 / 536.

Earlier facts:
- PYQ titles are "NEET UG PYQ · <year>", with a same-year warning that names Draft or Live (Phases 22 and 24).
- MCQ A to D only, with answer-key import rejecting non-A to D keys per row (Phase 26).
- No shifts (Phase 22).

## Overall goal
Three more ways for NEET content to come in, all proven with TEST data:
1. **PYQ:** a TEST "NEET UG PYQ · 2025" paper with its answer key:
   - A to D import, plus a key-mismatch report between the printed key and the imported one
   - Verified PYQ kind
   - the one-paper-a-year warning, plus the duplicate PYQ warning
   - solutions attached, and the owner's own ("manual") solution attach
   - the student PYQ list by year, with year filters
   - start → submit
2. **Write a mock:** one question at a time, with pictures in a written question, Draft → Live.
3. **Pasted paper:** pasted text split into questions.

The NEET 2027 paper section accepts exactly one paper. `attempt_papers` / `shift_papers` become a list of one for NEET. Note SEO PYQ data readiness for Phase 87.

Decisions:
- **Splitting large phases:** to stay within the builder's working memory, split the phase into **37a** (B–I, M–N) and **37b** (J–X), each with its own clean save point and gate note.
- **Key mismatch report:** shows question number, printed key and imported key. The owner chooses which wins. Never auto-pick.
- **2027 section:** a second paper is refused with a clear reason. A list of one never shows "shift" (Phase 22).
- **Written-question pictures:** use the same storage, hashing and caching rules as cut pictures (`neetlive/` root, immutable only for public hash-named pictures).
- **Pasted-paper splitting:** deterministic with no AI. Unclear splits are held with reasons.
- **Owner-pending:** real PYQs and keys go in `PENDING_OWNER.md` (non-blocking).
- **Records ledger:** `memory/neetlive/LEDGER_P37.csv`.
- Same rules as before: re-run every guard (G3 check, fixture, scoring, reader, cutter, publish, Key sudhaaro, chapter and picture-cache suites), routes ≥ 493 / 536 with none removed, speed ≤ +5%, TEST data only, isolated databases, Hinglish labels unchanged.

## Functional requirements
- REQ-325 [event] When the owner imports a PYQ answer key, A to D shall be accepted and others rejected per row. A key-mismatch report shall list each difference for the owner to decide.
- REQ-326 [always] A PYQ shall carry the Verified PYQ kind. The one-paper-a-year and duplicate warnings shall show and still allow saving.
- REQ-327 [always] PYQs shall carry attached solutions and owner manual solutions.
- REQ-328 [always] Students shall see the PYQ list by year with year filters, and can start and submit a PYQ, scored +4 / −1.
- REQ-329 [event] When the owner writes a mock one question at a time (with pictures), it shall save as Draft and go Live.
- REQ-330 [event] When the owner pastes a paper, it shall be split into questions without AI, and unclear splits held with reasons.
- REQ-331 [always] The NEET 2027 paper section shall accept exactly one paper. `attempt_papers` / `shift_papers` shall be a list of one, with no shift wording.
- REQ-332 [always] The ledger and the SEO readiness note shall be written, and the owner-pending items recorded. Guards green. Routes ≥ 493 / 536. Speed ≤ +5%.

## Journeys
- id: JRN-300
  steps: As owner, create the TEST PYQ "NEET UG PYQ · 2025" and import a key containing A to D plus two keys that differ from the printed key, and one "E".
  expected: "E" is rejected with a reason. The mismatch report lists both differences, and the owner's choice is saved.
- id: JRN-301
  steps: Add a second 2025 PYQ; check the kind.
  expected: The one-a-year and duplicate warnings show, and the save still works. The kind is Verified PYQ.
- id: JRN-302
  steps: Attach solutions and one owner manual solution; as a TEST student, open the PYQ list (filter 2025), start and submit.
  expected: The list is by year and the filter works. Score is +4 / −1. The solutions show, including the manual one. 390 px and laptop clean.
- id: JRN-303
  steps: As owner, open WriteEditor; write 3 questions one at a time, one with a picture; save as Draft, then Live.
  expected: Each saves. The picture is stored under `neetlive/`. Draft → Live works, and a TEST student can take it.
- id: JRN-304
  steps: Paste a TEST paper text with 10 clear questions and 1 ambiguous block.
  expected: 10 questions are split correctly, and the ambiguous block is held with a reason. No AI call.
- id: JRN-305
  steps: Put one TEST paper in the NEET 2027 section, then try a second.
  expected: The first is accepted and the second refused with a reason. It shows as a list of one with no shift wording.
- id: JRN-306
  steps: Check the ledger, the SEO readiness note and the pending items; run every guard; count routes; run the speed median of 5.
  expected: Present. Green. Routes ≥ 493 / 536. Speed ≤ +5%.
