# Phase 54 · Proof of the student core · G5 closed (G5 part 3 of 3)

Phase version: phase-54
Context: `../overview.md` › "Lean re-plan"; guide `07_GATES.md` §G5.

What G5 delivered:
- Phase 43: accounts and public pages (`g5_accounts_iso43` 117 / 117).
- Phase 46: the whole student journey on NEET (`g5_journey_iso46` 57 / 57), plus:
  - the latest key version as the default score everywhere, with the original one tap away
  - subject maximums after a dropped question
  - the A to D keys after Next
  - a reliable iPad walk
  - quiet handling of untagged papers and of the Dream / invite 503s
  - 44 px info hit areas
  - the "PYQ Papers" heading
  - the share picture using neetlive.ai
- Builder iterations 401–403. Routes are 495 / 538.

## Overall goal
Close G5. Two small orchestrator corrections first, then one proof run, then the gate record. After G5 closes, mobile-app work may begin (decided earlier). The website stays the primary surface.

Corrections:
- **C1 · Compare with a friend and cohort compare:** these use the SAME score basis as rank and the leaderboard (the latest key version). Otherwise a student could see a friend ahead in Compare but behind on the board. The one-time celebration stays on the original as submitted (accepted). Back it with a test.
- **C2 · My Tests default tab:** when the student has no in-progress attempt, open on the completed list, so a student who just finished never lands on an empty "In progress". Keep the current tab order and labels unchanged.
- **C3 · Old iOS walk:** strip the JeeLive-only word checks (AITS, Rapid Fire) from the NeetLive run (MACHINE / LOCAL aware) and keep the iPad tap checks.

Proof:
- Run `g5_accounts_iso43`, `g5_journey_iso46`, `g4_proof_iso42` and the G3 check together, plus one final full walk at 340 px, 390 px, iPad and laptop, in light and dark.
- Write `memory/neetlive/G5_GATE.md` and `G5_OWNER_SUMMARY.md` in plain words.
- Prepare the preview for my independent G5 check. Keep the fixtures, and make sure the TEST student has one completed attempt with a key correction applied (TEST paper only) and one in-progress attempt. Record these in `test_credentials.md` under "Phase 54 G5 fixtures".
- **App readiness note:** write `memory/neetlive/APP_START.md`, a short list of what the mobile app can rely on from the website and API today (auth, catalogue, player, submit, result, analysis, PDF), and what stays off (Rank, Dream, Rapid Fire).

Same rules as before: guards green, routes ≥ 495 / 538, speed ≤ +5% (interleaved), Hinglish labels unchanged, TEST data only.

## Functional requirements
- REQ-364 [always] Compare with a friend and cohort compare shall use the latest key version, consistent with rank.
- REQ-365 [always] My Tests shall open on the completed list when there is no in-progress attempt.
- REQ-366 [always] The NeetLive iOS walk shall check only NEET-relevant words and keep the iPad tap checks.
- REQ-367 [always] All G3–G5 proof suites and the final walk shall pass. The G5 gate record, owner summary, fixtures and APP_START note shall be written. Guards green. Routes ≥ 495 / 538. Speed ≤ +5%.

## Journeys
- id: JRN-338
  steps: Two TEST students submit the same paper; as owner, correct one key so their order flips; open Compare between them and the leaderboard.
  expected: Compare and the leaderboard agree, both on the latest key.
- id: JRN-339
  steps: A TEST student with no in-progress attempt opens My Tests; then starts a paper and reopens My Tests.
  expected: It opens on Completed first, then on In progress once there is one.
- id: JRN-340
  steps: Run the NeetLive iOS walk 3 times.
  expected: It passes with no JeeLive-only word checks, and the taps are reliable.
- id: JRN-341
  steps: Run the proof suites and the final walk; check the gate record, owner summary, fixtures and APP_START; run every guard; count routes; run the speed comparison.
  expected: All green and present. Routes ≥ 495 / 538. Speed ≤ +5%.
