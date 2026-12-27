# Phase 108 journeys: Colleges names only

superseded: [JRN-10415]
- JRN-10415 (after choosing a dream college the Home bubble shows its photo) is replaced by JRN-10804 (target art plus the college's short name).

- id: JRN-10801
  steps: Open Colleges on JEE. Scroll the list, open the Top cards and search "IIT".
  expected:
    - No row or card has a monogram, cover or photo box.
    - Each row shows the name (up to 2 lines), city · state, a type chip and its figures, neatly aligned with no empty gap.

- id: JRN-10802
  steps: Open an engineering college page, then a NEET medical college page.
  expected: Each hero shows the college name large, with type and city · state. There is no monogram box, and the chips and actions work as before.

- id: JRN-10803
  steps: Open Compare with 2 colleges, the shortlist/favourites, and a JoSAA/COMEDK/NEET Rank result list.
  expected: Colleges appear by name only, with no picture slots.

- id: JRN-10804
  steps: Choose a dream college (one that had no photo, e.g. IIT Delhi), then return to Home on JEE and on NEET.
  expected: The Dream bubble shows the 3D target art with the college's short name in its label. It is never a plain disc. The Colleges Dream card shows the name, "Mera Dream" and the target figures.

- id: JRN-10805
  steps: Fling the Colleges list 8 times at 4× CPU and watch the network.
  expected: 0 blank rows, ≥ 57 fps, and 0 college image requests.

- id: JRN-10806
  steps: Compare the Colleges list payload size before and after, and run an older client against the new API.
  expected: The payload is no bigger (Plan −10 %), and the older client still renders.

- id: JRN-10807
  steps: Take shots of Home, the Physics subject, Match setup, Rank and Quiz, and pixel-compare them with the baseline.
  expected: 0 differing pixels, except the Home Dream bubble when a college is chosen.
