# Phase 25 · Scoring proof (G3 "The exam", part 5 of 12)

Phase version: phase-25
Context: `../overview.md`; pockets: `../plan/G03.md` › Phase 25 (B–X); fixed A / Y / Z: `../plan/README.md`; guide `docs/neetlive/05_JEE_TO_NEET.md`.

What Phases 23–24 delivered:
- 180-question, 4-subject attempts, scored +4 / −1 out of 720.
- Player and result screens for four subjects, including the Biology total.
- Independent tests: iteration 376 (backend) and iteration 379 (frontend), both with 0 bugs.

NEET answer-key policy needs to be checked against the latest NTA bulletin and recorded in `DECISIONS.md` with its source. The plan assumes:
- **dropped / bonus_all:** +4 to every candidate who appeared, blank included.
- **multiple_accepted:** +4 for any accepted key. With all four keys accepted, +4 to attempted candidates only.

## Overall goal
Prove with an isolated fixture that NEET scoring is exactly right in every case: extremes, mixed answers, key policies, corrections and re-grades. Prove that results, class stats, analysis, PDF and series rank all agree with the frozen score ledger, and that it stays safe under double or concurrent submits. Add the suite to the permanent regression set. This phase is mostly proof; change code only where a check fails.

Decisions:
- **Fixture:** 180 questions, 45 a subject, TEST students only, on an isolated DB.
- **Unknown policy:** a key policy the code doesn't know fails closed: no score, and a clear owner-facing error.
- **Frozen ledger:** the ledger is frozen at submit. A key correction creates a new version beside the old one, never overwriting it. A re-grade then uses the new version.
- **`dropped` disposition:** shrinks the maximum, so for NEET it shows a warning in Super Admin (the owner may still choose it). The disposition picker uses NEET wording.
- **Maximum:** stays 720 after `bonus_all`.
- **Double submit:** produces one ledger. A concurrent submit and save produce a consistent single result.
- **Bugs:** any bug found is fixed with a test that fails before the fix and passes after.

## Functional requirements
- REQ-229 [always] All correct shall give 720, all wrong −180, all blank 0. A mixed answer set shall give exactly 4 × correct − wrong, and the subject totals shall add up to the total.
- REQ-230 [event] When a question is `bonus_all`, every candidate who appeared, blank included, shall get +4, and the maximum shall stay 720.
- REQ-231 [event] When a question is `multiple_accepted` with two keys, either key shall score +4. When all four keys are accepted, only attempted candidates shall get +4.
- REQ-232 [always] An unknown policy shall fail closed, with no score and a clear error.
- REQ-233 [event] When a key is corrected, a new ledger version shall be stored beside the old one, and a re-grade shall use it.
- REQ-234 [always] Class stats, analysis, the PDF report and series rank shall match the ledger, including with a bonus question.
- REQ-235 [always] For NEET, choosing the `dropped` disposition shall warn the owner, and the picker shall use NEET wording.
- REQ-236 [always] A double submit shall produce one ledger, and a concurrent submit and save shall produce a consistent result. The scoring suite shall be in the regression set and green.

## Journeys
- id: JRN-207
  steps: TEST students submit all correct, all wrong, all blank and a mixed set on the 180-question fixture.
  expected: 720, −180, 0 and the exact expected mixed score. Subject totals add up to the total.
- id: JRN-208
  steps: Owner marks one question `bonus_all`; re-grade.
  expected: Every candidate who appeared gets +4 on it, blank included. The maximum stays 720.
- id: JRN-209
  steps: Owner sets one question to `multiple_accepted` with two keys, and another with all four; re-grade.
  expected: Either key gets +4. For the all-four question, only attempted candidates get +4.
- id: JRN-210
  steps: Inject an unknown policy on a question and grade it.
  expected: No score, a clear error, nothing partially written.
- id: JRN-211
  steps: Correct a key after submit; re-grade.
  expected: The old ledger is kept and a new version sits beside it. The scores follow the new key.
- id: JRN-212
  steps: Compare class stats, analysis, the PDF and series rank against the ledger, with a bonus question present.
  expected: All match exactly.
- id: JRN-213
  steps: As owner, open the disposition picker on a NEET question and choose `dropped`.
  expected: NEET wording and a warning that the maximum shrinks. Saving is still allowed.
- id: JRN-214
  steps: Double-submit the same attempt; race a submit against a save; run the regression set, count routes, run the speed median of 3.
  expected: One ledger and a consistent result. Suite green. Routes ≥ 483 / 525. Speed ≤ +5%.
