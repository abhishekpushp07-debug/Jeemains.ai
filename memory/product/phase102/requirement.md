# Phase 102 · Content readiness and the owner's handbook

Phase version: phase-102
Context: production has been live at https://neetlive.ai since 14 Dec 2026, with no real content yet. The owner is about to upload the first real NEET papers. This phase makes that safe and easy:
- a plain Hinglish handbook, also readable inside Super Admin;
- a content checker that says whether a paper or chapter set is ready before it goes live;
- a "what to do next" list;
- a fast owner search;
- calm empty screens.

Plan rows: `../plan/FINAL_12_PHASES.md` › Phase 102. Rows L and T are already done in Phase 103e (TEST cleanup command, switch list) and are reused here, not rebuilt. Product definition: `../overview.md`.

## Overall goal
The owner can take a real NEET paper from upload to students without help and without a broken paper ever reaching a student:
- upload → check → fix → publish → the student sees it → correct a key → regrade.

## Functional requirements
- REQ-628 [always] The owner handbook shall be written in plain Hinglish and shall cover:
  - uploading a mock, a PYQ and a chapter book;
  - answer keys, corrections and regrade;
  - series dates, release times and the live day;
  - Score 650, High Chance, Matched, Misfire and Student Choice;
  - Guides, PYQ pages and Google switches;
  - the Witcircle and Wit Card connect day.
- REQ-629 [event] When the owner opens Super Admin › Handbook, the system shall show the handbook read-only, with a section list, in the same words as the files in `memory/neetlive/handbook/`.
- REQ-630 [event] When the owner runs the content checker on a paper, the system shall report each check as pass or fail with a plain Hinglish reason and the exact question numbers. The checks are:
  - 180 questions, 45 each in Physics, Chemistry, Botany and Zoology;
  - every question has 4 options A–D;
  - the answer key is complete, with one valid answer each (or a documented `bonus_all`);
  - every picture loads;
  - no empty question text;
  - no duplicate question in the paper;
  - marking is +4 / −1 with a 720 total.
- REQ-631 [unwanted] If a paper has any failing check, then the system shall block publishing that paper and show the failing checks, with no change to the paper.
- REQ-632 [event] When the owner runs the content checker on chapter-wise sets, the system shall report per subject and chapter how many ready questions the Student Choice pool has, and flag chapters below the minimum needed for the limits in use.
- REQ-633 [event] When the owner starts a bulk publish, the system shall first show a preview listing every paper that would go live, with its checker result. Only papers that pass shall be publishable.
- REQ-634 [always] A dry run of a first real paper shall be proven on a disposable DB with a TEST copy of an owner-style PDF: upload → check → fix → publish → a TEST student takes it → correct a key → regrade, with scores matching the hand-computed value.
- REQ-635 [event] When the owner opens the Super Admin home, the system shall show a "Ab kya karna hai" list built from real state (for example "0 papers published", "answer key missing in 2 papers", "series dates not set", "Witcircle key not set"). Each item links to its screen.
- REQ-636 [event] When the owner types in the Super Admin search, the system shall find papers (by name or id) and students (by masked phone or display name) and open the chosen one.
- REQ-637 [unwanted] If a student session calls the checker, handbook or search routes, then the system shall answer 403.
- REQ-638 [unwanted] If there is no session, then the system shall answer 401.
- REQ-639 [state] While production has no content, every student screen (home, mock tests, PYQ, chapter-wise, Student Choice, series, leaderboard, my tests) shall show calm Hinglish empty-state copy with 0 errors at 340 / 390 / 1440.
- REQ-640 [always] The Super Admin screens used in the owner journey shall be usable at 390 width, and their Hinglish labels shall be reviewed word for word. The review shall correct only real mistakes, and each correction shall be listed.
- REQ-641 [always] The Student Choice tile and its closed state shall still behave as the owner last decided (re-proven).
- REQ-642 [always] Existing student pages, scores, response bodies and testids shall stay unchanged. New routes and testids are additive only, and JeeLive shall be unchanged.

## Quality requirements
```
Q-80 Tag: Safety.BrokenPaperBlocked
     Scale: seeded broken-paper cases (wrong count, missing key, bad option, broken picture, empty text, duplicate) that can still be published
     Meter: new suite content_check_iso102 on a disposable DB
     Must: 0
     Plan: 0
Q-81 Tag: Correctness.DryRun
     Scale: score differences after regrade vs hand-computed values in the dry run
     Meter: dry-run script on a disposable DB
     Must: 0
     Plan: 0
Q-82 Tag: Usability.Handbook
     Scale: owner tasks in the list (pocket A) not covered by a handbook section
     Meter: task list vs handbook index
     Must: 0
     Plan: 0
Q-83 Tag: Regression.Unchanged
     Scale: changed student response bodies / scores / words / testids
     Meter: journey P92 + e1_tests + guards + witcircle byte-diff
     Must: 0
     Plan: 0
Q-84 Tag: Performance.Speed
     Scale: p50 change on student paths and Super Admin home (A/B)
     Meter: ab93 paired runs
     Must: ≤ +5 %
     Plan: ≤ 0 %
```
