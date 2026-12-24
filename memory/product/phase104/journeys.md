# Phase 104 journeys: the Formula section

superseded: none. This phase only adds entry points; the Stories viewer and data are unchanged.

- id: JRN-10401
  steps: With the JEE Match portal ON, as in production, open Home on JEE, then tap the Physics tile.
  expected:
    - The Physics Wit Cards screen shows a "Formula" heading and a row with two rings (Physics bubble art, "Class 11" and "Class 12") directly above the red Important tab.
    - Important, the Class switch and the chapters work as before.

- id: JRN-10402
  steps: Tap "Class 11" in the Physics Formula row, read 2 slides, then close.
  expected:
    - The existing story viewer opens with the Physics Class 11 formula slides, and the formula images render (or fall back to text).
    - After closing, the ring shows as seen if it was finished, the same rule as before.

- id: JRN-10403
  steps: Repeat for Chemistry and Maths on JEE. On NEET, do it for Physics and Chemistry, then for Biology on both Botany and Zoology.
  expected: Each subject screen shows its own Class 11 and Class 12 rings, and each opens the right ring.

- id: JRN-10404
  steps: Open Home on JEE, then on NEET.
  expected:
    - The Stories row starts with "+ Dream College", then a coloured-star bubble labelled "Formula".
    - The JEE Match portal rings and the NEET story rings follow, unchanged.

- id: JRN-10405
  steps: Tap the Home "Formula" bubble on JEE.
  expected:
    - A Formula screen opens, listing all 6 JEE rings: Physics, Chemistry and Maths, each with Class 11 and Class 12.
    - Each ring opens its story, and Back returns to Home.
    - On NEET it lists all 8 NEET rings.

- id: JRN-10406
  steps: Open English and LR (Soon), and open a subject while story rings fail (simulated error).
  expected:
    - No Formula row appears for English or LR.
    - On a failure the Formula row is hidden (or shows a small Retry), and the rest of the screen works.

- id: JRN-10407
  steps: Cold-open the Physics subject at 6× CPU / Fast 4G, 3 runs.
  expected: The open time is within 50 ms of before, and the chapters paint without waiting for the Formula row.
