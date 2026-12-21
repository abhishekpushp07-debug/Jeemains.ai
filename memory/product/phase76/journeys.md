# Phase 76 journeys: premium glass key-fact faces

- id: JRN-7601
  steps: Open a Biology chapter with many concept cards (e.g. Sexual Reproduction in Flowering Plants) in Chapter Stories, in the dark theme, and tap through 10 slides.
  expected: Every key-fact card shows a glossy smoked-glass panel tinted in the Biology colour, with the subject orb and the key term in large type, then either a glowing glass chip or the full gist. No plain white boxes, and the diagrams and photos on the other slides look as before.

- id: JRN-7602
  steps: Do the same in the light theme.
  expected: The panels are pearl glass with the same tint family, and the text is crisp and easy to read.

- id: JRN-7603
  steps: Open face cards from Physics, Chemistry and Maths.
  expected: Each panel takes its own subject colour, matching that subject's Home glass card.

- id: JRN-7604
  steps: Open a face whose chip is empty and whose gist is long, at 340 wide.
  expected: The whole gist is shown, wrapped, with no "…", nothing cut and nothing spilling outside the panel. If it truly cannot fit, the old face image is shown instead.

- id: JRN-7605
  steps: Open the Important deck with a starred face card and swipe right and left.
  expected: The live glass face shows, and swiping (right = next, left = previous), stars and the counter behave as before.

- id: JRN-7606
  steps: Open a Stories ring slide that comes from a face card, then tap Open card.
  expected: The live face shows on the slide and on the opened card.

- id: JRN-7607
  steps: Browse 30 face cards with the network log open.
  expected: No kit/*.webp requests are made for faces rendered live.

- id: JRN-7608
  steps: Open the Sources sheet on a face card.
  expected: It still credits "Drawn by Wit Cards from the card".

- id: JRN-7609
  steps: Turn on Reduce Motion and open face cards.
  expected: No sheen animation plays, and everything else is the same.

- id: JRN-7610
  steps: With a screen reader (or the accessibility tree), focus a face.
  expected: It reads the term and then the chip or gist as real text.

- id: JRN-7611
  steps: Tap through 30 Stories slides quickly, at least half of them faces.
  expected: Taps register at once, with no stutter and no freeze, and the place counter advances on every tap.
