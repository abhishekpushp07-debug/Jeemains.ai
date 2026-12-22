# Phase 96 journeys: Match live duels

- id: JRN-9601
  steps: Player A (guest 1) and player B (guest 2) each tap Quick Match on the same chapter at nearby levels.
  expected: They are paired, a countdown appears, and both boards open with the identical deck, seed, level and time limit (same config hash).

- id: JRN-9602
  steps: Player A taps Quick Match alone and waits 20 s.
  expected: A "practice rival" bot joins and plays the same deck. Its live score rises at a believable pace.

- id: JRN-9603
  steps: Player A taps Challenge a friend, then shares the code. Player B joins by code (or from the friend inbox banner if they are friends).
  expected: The duel starts for both.

- id: JRN-9604
  steps: Both play.
  expected: Each sees the other's score, tiles left, lives and progress bar update within about 1.5 s. Neither can see the other's tiles.

- id: JRN-9605
  steps: Both finish.
  expected: The result shows the winner by the rule (cleared → score → stars → time), both verified scores, stars, time, head-to-head, Rematch and Share.

- id: JRN-9606
  steps: Player B reloads mid-duel and returns within the time.
  expected: B's board resumes from the local log, and the duel continues and settles normally.

- id: JRN-9607
  steps: Player B forfeits.
  expected: A wins immediately, and B's result shows a forfeit.

- id: JRN-9608
  steps: Player A submits a tampered finish (inflated summary, a time sum above wall clock, after ends_at, or someone else's duel).
  expected: The verified score is the replay's. Late or foreign finishes are rejected, and the winner is unaffected.

- id: JRN-9609
  steps: Player A blocks B, then both try Quick Match or invites.
  expected: A and B are never paired, and invites fail politely.

- id: JRN-9610
  steps: A friend C opens the live list while A and B duel.
  expected: C can watch both players' progress live, read-only.

- id: JRN-9611
  steps: Tap Rematch after a result.
  expected: The opponent gets an invite. The new duel uses a fresh deck from rotation, and the head-to-head updates after it.

- id: JRN-9612
  steps: Add a friend in Rapid Fire, then open Match "Challenge a friend". Add a friend from Match, then open the Rapid Fire friends page.
  expected: The same friends appear in both places.

- id: JRN-9613
  steps: Play a Rapid Fire duel, open a room, a gang and a cup, and use the Badla strip.
  expected: Everything works exactly as before.
