# Phase 42 · Proof of content · G4 closed

Phase version: phase-42
Context: `../overview.md` › "Lean re-plan"; guide `07_GATES.md` §G4.

What G4 delivered:
- Phases 33–39: reader, cutter v4, publish with picture proof, Key sudhaaro and the lifted hold, ChapterSplit, PYQ / Write / paste, the 2027 one-paper lock, Picture badlo, the Library and delete, big books, robust uploads, all five PDF paths sealed, and the NeetLive inner folder for new writes.
- Builder iterations 391–399. Routes are 495 / 538.
- Phases 40–41 (the owner's real papers) are parked as owner-pending.

## Overall goal
One end-to-end proof that every content road works together on a fresh isolated database:
- base TEST NEET book → read → cut → Fix list → Draft → preview → publish with proof → Live
- a TEST student takes it, gets scored, and the result is correct
- Key sudhaaro correction → re-grade → note
- a ChapterSplit chapter test (switch On in TEST)
- PYQ with key import and mismatch
- Write a mock
- pasted paper
- the 2027 paper
- Picture badlo on Live
- Library restore / ZIP / delete

Close the open notes, write the G4 gate record and owner summary, and get the preview ready for my independent G4 check.

Decisions:
- **Content suite:** one combined script, `tests/g4_proof_iso42.py`, reusing the existing makers, not new ones. Add it to `REGRESSION_SET.txt`.
- **Preview data for my check:** keep the existing fixture `TEST_NEET_FIXTURE_MOCK_1`. Also leave one TEST Draft mock (cut, not yet Live) and one TEST PYQ 2025 Live, so the owner-side screens can be checked on the preview. Record them under "TEST fixtures" in `/app/memory/test_credentials.md`, and keep the Chapter-wise switch Off on the preview.
- **Stuck uploads:** a one-tap "Remove" is allowed only if it's trivial and isolated, scoped to the item's own folder. Otherwise it goes to FIX_LIST.
- **Records:** write `memory/neetlive/G4_OWNER_SUMMARY.md` in plain words, including what the owner does when he uploads his first real paper (the short verification pass replacing Phases 40–41).
- Same rules as before: guards green, routes ≥ 495 / 538, speed ≤ +5% (interleaved), TEST data only.

## Functional requirements
- REQ-349 [always] The combined G4 proof suite shall pass every content road end to end on a fresh isolated database.
- REQ-350 [always] The preview shall carry the stated TEST fixtures, recorded for testing.
- REQ-351 [always] The G4 gate record, the owner summary and the first-real-paper instructions shall be written. Guards green. Routes ≥ 495 / 538. Speed ≤ +5%.

## Journeys
- id: JRN-323
  steps: Run `g4_proof_iso42.py` on a fresh isolated DB.
  expected: Every road passes, with the scores matching the keys before and after the correction.
- id: JRN-324
  steps: As owner on the preview, open the Draft TEST mock in the Fix list and Master, the Live TEST PYQ, the Library, Key sudhaaro and the Machine screen at laptop and 390 px.
  expected: All open with NEET wording, no sideways scroll, no page errors.
- id: JRN-325
  steps: Check the gate record and the owner summary; run every guard; count routes; run the speed comparison.
  expected: Present. Green. Routes ≥ 495 / 538. Speed ≤ +5%.
