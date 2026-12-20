# Phase 66 journeys: Stories rings live

Superseded: any earlier journey expecting a "soon" ring with sample slides on a ring this phase makes live now expects the live ring (JRN-6601).

- JRN-6601
  - steps: as a fresh JEE guest, open Home and look at the story rings
  - expected: the Physics, Chemistry and Maths rings (per class, as built) show as live, not "soon"; seen state is unread
- JRN-6602
  - steps: tap the Physics ring; tap through 15 slides; hold to pause; swipe to the next ring
  - expected: the slides show real formulas (rendered, no raw LaTeX) with a short title; they're grouped by chapter in syllabus order; tap, hold and swipe behave exactly as before
- JRN-6603
  - steps: on a slide whose card was asked in a past paper, look at the slide
  - expected: "Asked in JEE Main <year>" (or NEET/AIPMT) is visible
- JRN-6604
  - steps: tap "Open card" on a slide
  - expected: the matching Wit Card opens in its chapter's Stories at that card
- JRN-6605
  - steps: switch the exam to NEET; open the Biology ring
  - expected: the Biology slides are key facts (title + gist) from verified cards, with "Asked in NEET <year>" where linked and the Beyond NCERT chip where relevant
- JRN-6606
  - steps: watch half of a ring, close it, reopen it
  - expected: it opens at the first unread slide, as before
- JRN-6607
  - steps: retire a card used by a slide (test fixture), rebuild the rings, open that ring
  - expected: the slide is gone; no slide points to a missing card; the seen state still works
- JRN-6608
  - steps: run the ring build twice in a row
  - expected: the second run reports 0 changes
