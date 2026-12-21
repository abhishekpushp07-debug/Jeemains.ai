# Phase 94b journeys: Match game UI v1

- id: JRN-9421
  steps: With dev routes on, open /match?subject=physics, pick Laws of Motion at level 20, tap Play.
  expected: Within 1.5 s a real 5×5 board appears. 3 droplet anchors and fact tiles come from real content; the HUD shows score 0, 5 lives, level 20, moves 0.

- id: JRN-9422
  steps: Swipe a fact into its own anchor.
  expected: It flows in with an absorb animation, the anchor's fill rises, the score rises and one new tile appears.

- id: JRN-9423
  steps: Complete a set.
  expected: A splash plays and the set appears in the learned strip. Tapping it opens a peek with anchor, facts, why line and source card title.

- id: JRN-9424
  steps: Long-press any fact tile.
  expected: Its full text appears; releasing closes it.

- id: JRN-9425
  steps: Play Chemical Bonding at level 60 until a trap fires (or use a seed known to deal the trap pair).
  expected: The fact frosts, and a correction toast stays at least 2.5 s while play continues.

- id: JRN-9426
  steps: Play at level 40 until ice appears.
  expected: Frosted text-less droplets show a thaw ring, block slides and later melt.

- id: JRN-9427
  steps: Play until a stuck board costs a life (lab force-stuck may be used to set up).
  expected: One life droplet dims, the correct pairings flash, at least 5 tiles evaporate and play continues.

- id: JRN-9428
  steps: Finish a game by clearing or by running out of lives.
  expected: The results show the server-verified score (equal to the engine score), sets learned, unfinished sets, traps with corrections, lives used and the next level.

- id: JRN-9429
  steps: Clear a Laws of Motion game at level 20 with 5 lives, then reopen setup.
  expected: Laws of Motion shows L 25; after an out-of-lives game with under half the sets done it drops by 3; it never goes above the content ceiling.

- id: JRN-9430
  steps: Pause, resume, then quit with confirm.
  expected: Pause freezes input and resume restores the same board. Quit returns to setup with no level change, and the session closes as abandoned.

- id: JRN-9431
  steps: Block the API, then tap Play on a chapter played before.
  expected: An offline practice game starts from the cached pack with a "Practice · not scored" badge; nothing is submitted.

- id: JRN-9432
  steps: Start your first ever Match game.
  expected: Coach marks of 20 s or less explain swipe, matching, ice and lives. They're skippable and don't appear on the next game.

- id: JRN-9433
  steps: At 360×640, swipe on the board, then drag outside it.
  expected: Board swipes move tiles and never scroll; outside drags scroll the page.

- id: JRN-9434
  steps: Open setup for JEE Maths.
  expected: Chapters with 0 sets show "Coming soon" and can't be selected.

- id: JRN-9435
  steps: Select Laws of Motion and Motion in a Plane, tap Play.
  expected: If the backend accepts chapter_ids, the board mixes both. Otherwise the first chapter plays with a one-line note.

- id: JRN-9436
  steps: Turn on Reduce Motion and play.
  expected: Movement becomes fades and every tile and control has a label.

- id: JRN-9437
  steps: View setup, play and results at 340, 430 and tablet width, in dark and light.
  expected: Nothing clips or overlaps, and the glass matches Home.

- id: JRN-9438
  steps: Open the app as a student in a production build or with the flag off, then use Home, Stories, a Chapter Story, the Important deck, Rapid Fire, Rank and Colleges.
  expected: Match is unreachable and everything else works as before.
