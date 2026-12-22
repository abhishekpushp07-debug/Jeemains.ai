# Phase 95 journeys: JEE PLAYABLE

- id: JRN-9501
  steps: With the server flag portal.JEE on, sign in as a JEE student and open Home.
  expected: JEE subject rings appear as glossy Match portals with level badges. The Dream ring is unchanged. Maths shows "Coming soon" if it has 0 sets.

- id: JRN-9502
  steps: Tap the Physics portal.
  expected: Match setup opens with Physics preselected. Pick a chapter, play a round, and see the results.

- id: JRN-9503
  steps: With the flag off (or as a NEET student), open Home.
  expected: The rings and their behaviour are exactly as before, and there is no Match entry anywhere.

- id: JRN-9504
  steps: Open a Chapter Story from the chapter grid.
  expected: The original tap-through story works unchanged in both flag states.

- id: JRN-9505
  steps: Open the deep link /match?subject=chemistry&chapter=jee-chem-11-redox-reactions with the flag on, then with it off.
  expected: With the flag on, setup opens preselected. With it off, the app goes to Home.

- id: JRN-9506
  steps: Finish 3 rounds in Physics chapters, then open setup.
  expected: The last rounds appear with score, stars and date, and the best per chapter is shown.

- id: JRN-9507
  steps: In the results screen, open a learned set's "Open card".
  expected: The source Wit Card opens in the Chapter Stories viewer, and Back returns to the results.

- id: JRN-9508
  steps: Mid-round, reload the page (or kill the app), then reopen it.
  expected: A "Resume round" prompt restores the board, time and lives; finishing the round verifies on the server. Choosing "Abandon" discards it.

- id: JRN-9509
  steps: Play a chapter once, go offline, and tap its portal.
  expected: An offline "Practice · not scored" round starts from the prefetched pack.

- id: JRN-9510
  steps: Block the API, then open Home with the flag cached on.
  expected: The portals show a calm resting state, and Home doesn't crash.

- id: JRN-9511
  steps: Inspect the production build.
  expected: There is no /match-lab, no force-trap, no auto-play and no instant time-out. Match is reachable only via the flag.

- id: JRN-9512
  steps: Use the Important deck, Rapid Fire, Rank, Colleges, stars and NEET Stories rings.
  expected: Everything works as before.
