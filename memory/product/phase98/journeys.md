# Phase 98 journeys: Match learning depth

- id: JRN-9801
  steps: Play a verified round where one fact gets trapped and one set is left unfinished, then fetch your Match revision queue.
  expected:
    - The trapped fact's set and the unfinished set are in box 1, due tomorrow (IST).
    - The stored outcomes match the server replay of that round exactly.

- id: JRN-9802
  steps: Submit a round log that fails verification.
  expected: No outcome rows are added and the revision queue is unchanged.

- id: JRN-9803
  steps: The next IST day (dev clock), open Match setup for that chapter.
  expected: The setup screen shows "Revise · 2 sets due", and the count appears within 800 ms.

- id: JRN-9804
  steps: Tap Revise and play the round.
  expected:
    - The deal contains both due sets.
    - Rules, verification and rewards are the same as a normal round.
    - The session is marked revise.

- id: JRN-9805
  steps: Clear a due set without a trap in a verified round. Then trap it again in a later round.
  expected: The set moves to box 2 (due in 3 days) after the clean clear. After the trap it goes back to box 1.

- id: JRN-9806
  steps: Move a set through boxes 1→5 (dev clock), then clear it once more.
  expected: The set graduates and no longer counts as due.

- id: JRN-9807
  steps: Open Match setup with nothing due.
  expected: The Revise entry reads "Nothing to revise — nice!" and is disabled.

- id: JRN-9808
  steps: On the results screen of a failed round, tap "Open card" on a NOT FINISHED row and on a TRAPS row.
  expected:
    - Each opens the correct source Wit Card; the TRAPS row opens the card of the set the fact belongs to.
    - Back returns to the results screen.
    - A row whose card can't be resolved shows "Card unavailable".

- id: JRN-9809
  steps: Tap the star on a TRAPS row, then open Wit Cards → Important for that subject.
  expected: The source card is in the Important deck. It is still there after an app reload (account-synced).

- id: JRN-9810
  steps: Complete a set mid-round while swiping quickly.
  expected:
    - A "Learned" card shows the anchor, the why line and the source title for about 1.8 s.
    - No swipe is lost and the clock keeps running.

- id: JRN-9811
  steps: On level 3, wait 9 s without swiping. Then wait again.
  expected:
    - One gentle pulse shows a direction that makes progress.
    - It does not appear a second time in the round.
    - No score is lost and the hint button is unchanged.
    - It does not appear at level 11+.

- id: JRN-9812
  steps: Long-press a tile, tap Report, pick "Typo or symbol problem", add a note and send. Then report the same tile again.
  expected:
    - The first report shows "Thanks — we'll check this tile."
    - The second shows "You already reported this tile".

- id: JRN-9813
  steps: Send 21 reports in one day as one player.
  expected: The 21st report shows "Report limit reached for today".

- id: JRN-9814
  steps: Three different real players report the same tile. Two test players and one repeat reporter also report it.
  expected:
    - After the 3rd distinct real player, the set is paused and is no longer dealt in new rounds.
    - The test players and the repeat reporter alone never pause it.

- id: JRN-9815
  steps: The owner runs `python -m features.match.reports resolve <set> keep`, then repeats on another paused set with `retire`.
  expected:
    - The kept set returns to decks.
    - The retired set is retired through the importer and never dealt again.
    - Its source card stays visible in Wit Cards.

- id: JRN-9816
  steps: Play a solo round, a duel, a room and a cup; then play Rapid Fire.
  expected: Everything behaves as in phase 97. Rapid Fire is unchanged.
