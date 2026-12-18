# Phase 110 journeys · Quiz

- id: JRN-612
  steps: The owner uploads a tampered package (one checksum changed), one with a card that has 3 options, and one without `public_use`.
  expected: Each is refused with a plain Hinglish reason, and nothing is imported.
- id: JRN-613
  steps: The owner uploads the real v2 package on a disposable DB, imports it, and imports it again.
  expected: The import reports 11,199 cards, 84 chapters and 1,798 held ids recorded. Pictures are fetched once and checked, then stored. The second import changes nothing. The stored cards match the package exactly.
- id: JRN-614
  steps: Import with one picture failing its check or its fetch.
  expected: Only the cards using that picture are hidden and listed for the owner. A re-import fetches only the missing picture.
- id: JRN-615
  steps: With the switch Off, open Home, the NEET hub, a result and `/quiz`.
  expected: There is no Quiz tile or link anywhere, and `/quiz` shows the calm off state. Everything looks as before.
- id: JRN-616
  steps: Switch On. A signed-out visitor opens Quiz → Physics → Kinematics, reads a card, taps a wrong option, then a right one on the next card.
  expected: Subjects and chapters show counts in NCERT order. The card shows prompt + options only. After the tap: right/wrong, the correct option, the explanation and the formula. The page source and the APIs show no answer before the tap.
- id: JRN-617
  steps: Open cards with pictures, one with `credit_needed: true` and one without.
  expected: The first shows its one-line credit in small text under the picture. The second shows no credit line. Pictures load lazily at the right size, light and dark.
- id: JRN-618
  steps: A signed-in TEST student practises 5 cards in a chapter, then reopens the chapter list.
  expected: The chapter shows 5 attempted and the right number correct. Signed-out practice still works, with one quiet "progress save karne ke liye sign in" line.
- id: JRN-619
  steps: The visitor presses "Galti batao", picks a reason and adds a note. Then the owner opens Super Admin › Quiz › Reports.
  expected: The report appears with card id, reason and note, and no personal data. The owner marks it seen, or hides the card, which then stops appearing.
- id: JRN-620
  steps: A TEST student finishes a NEET paper with a weak chapter mapped to an app chapter that has cards, plus one mapped to null.
  expected: The result shows "Is chapter ke Quiz" for the mapped chapter (it opens that chapter) and nothing for the null one. The result is otherwise unchanged.
- id: JRN-621
  steps: The owner opens Super Admin › Quiz and downloads "Credit list (Excel)".
  expected: The screen shows the counts by subject / source / chapter, held count, picture status, reports and switch. The .xlsx lists the 919 credit pictures with id, title, credit, licence, page and cards. A student gets 403 and signed-out 401.
- id: JRN-622
  steps: Walk the Quiz screens at 340 / 390 / 1440, light and dark, run the accessibility scan, and run a ≤ 200-student card load.
  expected: 0 console errors, 0 horizontal scroll and 0 serious accessibility issues. Answer check and next card p95 ≤ 300 ms (Plan ≤ 150 ms).
- id: JRN-623
  steps: Full regression (guards, e1_tests, smoke104, app_api_parity_iso107, site_flags_real_iso107, chapter_crosswalk_iso108, rank_relay_iso108, JeeLive suites, A/B, yarn build, weight budget).
  expected: All green, existing paths ≤ +5 % and JeeLive has no Quiz.
