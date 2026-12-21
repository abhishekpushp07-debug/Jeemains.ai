# Phase 94a journeys: Match setup flow

- id: JRN-9401
  steps: With dev routes on and exam JEE, open /match?subject=physics.
  expected: Physics is preselected, its chapters show grouped Class 11 / Class 12 with "New" badges, and Play is disabled.

- id: JRN-9402
  steps: Also select Chemistry, tap Select all for Physics, then Clear for Chemistry.
  expected: Every Physics chapter is checked, Chemistry's are cleared, and Play is enabled.

- id: JRN-9403
  steps: Select a single chapter whose remembered level is 37 (seed it in local storage), then select a second chapter remembered at 12.
  expected: The slider starts at 37, then moves to 12, with a line explaining "starting from your lowest level".

- id: JRN-9404
  steps: Drag the level slider to 63, then tap + twice.
  expected: It shows 65, with the tier label "Advanced".

- id: JRN-9405
  steps: Tap Play.
  expected: The play screen opens with the chosen exam, subjects, chapters and level visible (placeholder board).

- id: JRN-9406
  steps: Switch the exam to NEET and open /match.
  expected: The subjects are Physics, Chemistry, Botany and Zoology, and Botany/Zoology chapters follow the NEET groups.

- id: JRN-9407
  steps: In the production web build, try /match.
  expected: It's unreachable, and Home and every existing feature are unchanged.
