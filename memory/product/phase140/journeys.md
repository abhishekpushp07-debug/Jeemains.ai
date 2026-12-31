# Phase 140 journeys

superseded: any earlier journey or golden that asserts the old Match round time or the old wall values.

- id: JRN-14001
  steps: Start a solo JEE Match round.
  expected: The clock starts at 5:00 and the round ends at 0:00 after 300 seconds.

- id: JRN-14002
  steps: Play a round and watch the wall.
  expected: The wall is 40 % of its old size / speed / pressure, as described in evidence.md.

- id: JRN-14003
  steps: Start a duel (Challenge a friend) and a Gang War round.
  expected: Both sides get 300 s and the reduced wall.

- id: JRN-14004
  steps: Open a replay saved before the change.
  expected: It replays exactly as before, with its old rules and score.

- id: JRN-14005
  steps: Run the Match goldens.
  expected: All pass. The changed vectors are listed with their old and new values.

- id: JRN-14006
  steps: Play a NEET Match board (dev path) and a daily round.
  expected: 300 s and the reduced wall there too.
