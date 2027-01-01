# Phase 142 journeys: chapter-wise Formula

superseded: the Phase 66 journeys that assert a Formula ring of 30–60 slides spread across chapters (the ring-per-subject Formula viewer). The other story rings on Home are unchanged.

- id: JRN-14201
  steps: On Home (JEE), tap the "Formula" ring.
  expected: A Formula chapter chooser opens with Physics, Chemistry and Maths chips and Class 11 / Class 12 chapter lists. Switch the exam to NEET and the chips become Physics, Chemistry, Botany and Zoology.

- id: JRN-14202
  steps: Pick JEE Physics → Laws of Motion.
  expected: The page shows "Formulas (N)" and "Zaroori facts (M)". N equals the number of live, de-duplicated formula cards for that chapter in the DB, far more than 3. The formulas sit under topic headers in NCERT section order, render as images, and show no raw LaTeX.

- id: JRN-14203
  steps: Scroll the largest JEE chapter by formula count top to bottom, then open it 5 times.
  expected: Every formula appears, with no blank or frozen screen, and the first formulas are visible within 1200 ms each time.

- id: JRN-14204
  steps: Open "Zaroori facts" on the same chapter.
  expected: At most 20 facts, with past-paper ("Asked in …") ones included first, then shown in section order. None of them is a formula card.

- id: JRN-14205
  steps: Tap a formula, then go back.
  expected: That Wit Card opens in full, and back returns to the same section and scroll position.

- id: JRN-14206
  steps: Pick another chapter from the Formula page.
  expected: The new chapter's Formula page loads with its own counts.

- id: JRN-14207
  steps: Pick a NEET Botany chapter.
  expected: Only "Zaroori facts" shows, with no empty Formulas section or "Formulas (0)".

- id: JRN-14208
  steps: Compare a chapter's Formula page with the DB (API check).
  expected: 0 duplicate formulas, 0 hidden, retired or alias cards, and every item's text equals its card's verified fields.

- id: JRN-14209
  steps: Look at the chooser for a chapter with no live cards.
  expected: It shows "Soon" and is disabled.

- id: JRN-14210
  steps: Open a chapter while the cards API fails (offline or blocked).
  expected: "Load nahi hua" with a "Retry" button. Retry loads the page once the API is back.

- id: JRN-14211
  steps: View the chooser and a Formula page in light and dark mode at 390 px and ~760 px.
  expected: Clean glass look, 0 text under 4.5:1 and nothing hidden behind the dock.
