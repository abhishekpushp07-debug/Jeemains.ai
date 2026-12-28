# Phase 131 journeys: NEET Rank "Meri chances"

superseded: none (the P126–P130b state views stay reachable; "Meri chances" is built on top).

- id: JRN-13101
  steps: As a NEET student, open Rank, open the state picker, search "ker", and pick Kerala.
  expected: 12 states plus Other, each with an official / andaza / not-found tag. The search filters. Kerala stays picked after reopening the app.

- id: JRN-13102
  steps: Open "Meri chances" for Kerala with only an AIR in the profile.
  expected: The rank sheet asks for a KEAM rank, offering the "Official Kerala list" lookup. After it is saved, the list appears. It is still filled in after a reload.

- id: JRN-13103
  steps: Pick Uttar Pradesh with an AIR and General, and open "Meri chances".
  expected: One list with AIQ-tagged MCC rows and State-tagged UP rows, grouped Safe / Possible / Reach. The UP rows are andaza ranges with the chip, and their bands are labelled "andaza". The band rule line is shown and opens on tap.

- id: JRN-13104
  steps: Tap a college row in "Meri chances".
  expected: A rounds view R1 → final for that college, quota and category, with official cells plain and andaza cells chipped. Missing rounds show "Not published".

- id: JRN-13105
  steps: Use the Govt/Private, MBBS/BDS and quota filters, and sort by closing rank and by city.
  expected: The list updates correctly and the counts in Safe / Possible / Reach update. No fee sort appears.

- id: JRN-13106
  steps: Open the Sources card and the Domicile card for Bihar, then for Gujarat.
  expected: Bihar lists its BCECEB documents with dates and links, and the domicile text with its source or only the link. Gujarat lists its andaza sites separately and the official link.

- id: JRN-13107
  steps: Open a names-only college page (e.g. Patna Medical College), and Compare if available.
  expected: The state rows for all rounds appear with source lines. There is no logo or photo box.

- id: JRN-13108
  steps: View Bihar, go offline, and reopen "Meri chances".
  expected: The last Bihar list shows with "Offline · last saved <time>".

- id: JRN-13109
  steps: Tap Share on "Meri chances".
  expected: The native share opens with an image card showing the state, band counts and top 3 colleges, and only a rank band (no name, phone or exact rank).

- id: JRN-13110
  steps: Check dark mode, the 673 px fold width, the largest font size and the screen reader labels on the new screens.
  expected: No white gaps, no clipped text, and every control has a label.

- id: JRN-13111
  steps: Fling through 300 rows at 4× CPU, and time the state pick → list.
  expected: 0 blank rows, ≥ 50 fps, ≤ 600 ms.

- id: JRN-13112
  steps: Open JEE Rank, Home, Match, RF and Battles.
  expected: Pixel-identical to before the phase.
