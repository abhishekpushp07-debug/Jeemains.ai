# Phase 94c journeys: timed rounds and the owner's look

- id: JRN-94c01
  steps: As a JEE student (dev routes on), open Match, pick Laws of Motion at L1 and tap Play.
  expected: The world is light teal, with droplets and wave lines. The HUD shows LEVEL 1, 5 hearts, SCORE 0, BEST, a TIME badge at 30s and a MOVES badge. The second row shows the hint button, "n tiles left" with a bar and 3 grey stars, plus undo and help. The board is a frosted 5×5 with 3 circle anchors and fact squares.

- id: JRN-94c02
  steps: Switch the exam to NEET and start a round.
  expected: The same layout appears in baby pink, matching the owner's reference in detail.

- id: JRN-94c03
  steps: Start an L17 round.
  expected: TIME starts at 46s and counts down with a depleting ring; it pulses softly in the last 5 s.

- id: JRN-94c04
  steps: Let the time run out with lives left.
  expected: One heart drains, a "+15s" bubble flies into TIME, play continues, and the status line reads "+15s".

- id: JRN-94c05
  steps: Clear every dealt set.
  expected: A bubble burst plays, stars fill (★★★ for no life lost and ≥50% time left), and the score includes the time bonus. "Next level" appears, and setup now shows the chapter at the old level +1.

- id: JRN-94c06
  steps: Lose all 5 lives through time-outs or stuck boards.
  expected: The round fails, the level stays the same, "Try again" is offered, and the learned sets are shown.

- id: JRN-94c07
  steps: Use undo once, then try to undo again, and try to undo straight after a trap.
  expected: The first undo reverts the last move. A second undo is unavailable, and an undo after a trap is refused.

- id: JRN-94c08
  steps: Tap the hint button.
  expected: One correct fact and its anchor glow, the score drops by 10, and the hint button is spent for this round.

- id: JRN-94c09
  steps: Finish a round, then submit the same log with a tampered time (total below the deltas, or a time-out at the wrong move).
  expected: The genuine round stores the server-verified score, stars and next level. The tampered one is flagged and stored with the replayed values.

- id: JRN-94c10
  steps: Play 3 rounds of the same chapter at nearby levels.
  expected: Each deck prefers sets not seen before. A set failed in round 1 reappears within the next 3 rounds.

- id: JRN-94c11
  steps: Swipe repeatedly and quickly on a 20+ tile board (production web build).
  expected: Tiles glide smoothly with spring motion and no stutter (≤2 dropped frames in 30 swipes). Absorb flows into the anchor with a ripple, and input never blocks.

- id: JRN-94c12
  steps: At L≤20, then at L≥21, read the status-line tip.
  expected: It says "Bring matching colours side to side" at low levels and "Match each fact to its formula" at higher ones. The colour rules stay as in v4.2.

- id: JRN-94c13
  steps: Pause, background the app, open help.
  expected: The timer stops in each case and resumes exactly where it stopped.

- id: JRN-94c14
  steps: Replay an old 1.0.1 move log, and play the lab.
  expected: The old log replays identically and the lab still works. Production builds can't reach Match. Home, Stories, Rapid Fire and the other main features are unchanged.
