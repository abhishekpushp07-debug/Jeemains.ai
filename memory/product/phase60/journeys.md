# Phase 60: Journeys

- id: JRN-716
  steps: Open Physics → Laws of Motion → Wit Cards and swipe through the whole deck.
  expected: At least 120 cards. Every card shows a real figure in the top half (not the Phase 59 placeholder). n / N shows the new total. Nothing clips at 340×720 or 390×844, light or navy.

- id: JRN-717
  steps: On 30 random cards, look at the figure and read the title, core, and the Power sheet (shortcut, insight, example, trap).
  expected: The figure matches the card's idea, is sharp, has no watermark and no foreign-language or misspelled text; labels on AI figures are app-drawn text. Physics, numbers, units and signs are correct. Each card shows its NCERT reference. At most 2 of 30 figures are weak; 0 physics errors.

- id: JRN-718
  steps: On a card with a free figure, read the credit line, then open the chapter's "Figure credits" screen and open 10 source links.
  expected: The credit names the source and licence (e.g. "Wikimedia Commons · CC BY-SA"). Credits list author, licence and link for every free figure. All 10 links open the figure's own page, and every licence is PD, CC0, CC BY or CC BY-SA.

- id: JRN-719
  steps: Read the pilot run report and spend ledger.
  expected: One row per card: figure source (cache / Commons / OpenStax / NROER / other free / AI), licence, $; refused sites with reasons. Pilot AI total ≤ $3. Projected 15,000-card figure cost ≤ $100. Free figures ≥ 50 %. No Pinterest, Reddit, Quora or scanned NCERT-book figures.

- id: JRN-720
  steps: Run the Laws of Motion chapter a second time.
  expected: 0 new source fetches and 0 new AI calls for unchanged cards; the same figures and cards result.

- id: JRN-721
  steps: Force the spend cap low (test setting) and start a run.
  expected: The run stops at the cap with "Spend cap reached" in the report; cards already done stay; nothing half-written is published.

- id: JRN-722
  steps: As a student who had starred 2 of the old Laws of Motion cards, open the new deck and the Important section.
  expected: Both stars are still there on the same cards (same ids); Important lists them.

- id: JRN-723
  steps: Swipe 30 cards quickly on the production build.
  expected: Each next card's figure is fully shown within 400 ms (p95); figures are WebP ≤ 80 KB.

- id: JRN-724
  steps: Re-run the regression: the other 3 Wit Card chapters, Home, Rank JEE + NEET, Rapid Fire, Colleges (IIT Bombay, AIIMS New Delhi), Chapter Stories.
  expected: All unchanged, with 0 page errors.

- id: JRN-725
  steps: Owner on his phone (Fast mode): swipe the Laws of Motion deck, open Power on a few cards, check figures.
  expected: The owner rates figures + content ≥ 85 / 100. (human)
