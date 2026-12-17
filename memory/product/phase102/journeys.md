# Phase 102 journeys · content readiness + owner handbook

- id: JRN-551
  steps: The owner opens Super Admin › Handbook at 390 and 1440 and goes through each section.
  expected: The sections cover upload (mock / PYQ / chapter book), keys + corrections + regrade, series + live day, Score 650 / High Chance / Matched / Misfire / Student Choice, Guides / PYQ pages / Google, and the Witcircle + Wit Card connect day. The page is read-only plain Hinglish, matches the memory files, and has 0 console errors.
- id: JRN-552
  steps: On a disposable DB, run the content checker on a correct TEST 180-question paper.
  expected: Every check passes: 45 × 4 subjects, A–D options, a complete key, pictures OK, no empty text, no duplicates, +4/−1 with 720. Publishing is allowed.
- id: JRN-553
  steps: Run the checker on broken TEST papers (179 questions, 46 Physics, a missing key on Q 17, 3 options on Q 50, a broken picture, empty text, a duplicate).
  expected: Each failure is named in Hinglish with its exact question numbers. Publishing is blocked, and the paper is unchanged.
- id: JRN-554
  steps: Run the chapter-wise checker on TEST chapter sets.
  expected: Ready counts appear per subject and chapter. Chapters below the minimum for the Student Choice limits are flagged.
- id: JRN-555
  steps: The owner starts a bulk publish with 3 TEST papers, 1 of them broken.
  expected: A preview lists all 3 with their checker results. Only the 2 passing papers can go live, and the broken one stays unpublished.
- id: JRN-556
  steps: Run the first-real-paper dry run on a disposable DB with a TEST copy of an owner-style PDF.
  expected: Upload → check → fix → publish → a TEST student takes it → the owner corrects one key → regrade. The scores match the hand-computed values exactly, and the student sees the corrected result.
- id: JRN-557
  steps: The owner opens the Super Admin home on a DB with no content, and again on one with partial content.
  expected: "Ab kya karna hai" shows real-state items (for example 0 papers published, key missing, series dates not set, Witcircle / Wit Card key not set), each linking to its screen. The items change when the state changes.
- id: JRN-558
  steps: The owner searches Super Admin for a paper name, a paper id, a masked phone and a display name.
  expected: The right paper or student is found and opens. Full phone numbers are never shown in results.
- id: JRN-559
  steps: A TEST student calls the checker, handbook and search routes, then repeats the calls signed out.
  expected: 403 for the student and 401 signed out, with no data returned.
- id: JRN-560
  steps: Open every student screen on an empty-content DB at 340, 390 and 1440.
  expected: Calm Hinglish empty states everywhere, with 0 errors and 0 broken layouts. The Student Choice tile and its closed state are as the owner decided.
- id: JRN-561
  steps: Open the owner-journey Super Admin screens at 390, then read the label review list.
  expected: The screens are usable at 390 with no overflow. The label review lists only real corrections.
- id: JRN-562
  steps: Full regression (guards, e1_tests, Phase 93–105 suites, Witcircle byte-diff, journey P92, A/B speed, yarn build).
  expected: All green and speed ≤ +5 %. Student pages are unchanged.
