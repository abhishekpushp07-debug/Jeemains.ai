# Phase 141 journeys: clean glass UI

superseded: P133b "static liquid glass" look journeys that assert sheen/tint/art layers, and any pixel-review baseline from before this phase (a new baseline is taken).

- id: JRN-14101
  steps: Open Home in light mode, then dark mode.
  expected: Plain background (white / near-white; dark navy in dark mode) with no art, blobs or multi-colour gradient. Entry tiles are larger, soft and CRED-like, with line icons and plain labels. Section labels are quiet grey caps.

- id: JRN-14102
  steps: Open Wit Cards and read 3 cards.
  expected: Each card is one large clean glass panel (translucent fill, one hairline rim, one soft shadow) with bigger plain text and the figure. Only the essentials and at most one small tag are visible. Rapid Fire, Open card and Agla chapter still work, and the chapter chooser / tabs / strip from Phase 138 still work.

- id: JRN-14103
  steps: Open Match first screen, a Match board, Rapid Fire, a Rank screen and a Story.
  expected: They use the same clean surfaces and plain background, everything is readable, and nothing is hidden behind the dock. Games play the same.

- id: JRN-14104
  steps: Run the contrast check and the pixel review on 12 screens in both modes.
  expected: 0 text below 4.5:1. Each glass surface has only fill + 1 rim + 1 shadow.

- id: JRN-14105
  steps: Measure Home repeat open and Wit Cards open (5 runs each, before vs after, the P135 lab profile).
  expected: Not slower beyond noise.

- id: JRN-14106
  steps: View on a phone width (360–390) and the unfolded Fold7 width.
  expected: Tiles and cards scale cleanly, with no crowding, wrapping clutter or overlap.

## Revision 2 (owner, 31 Dec 23:28)
superseded: JRN-14101 (its "line icons" and "grey caps" wording only; the plain background still holds)

- id: JRN-14107
  steps: Open Home in light mode, then dark mode.
  expected: Explore shows 2 columns of large rounded-square tiles with the original colourful subject art and coloured labels (Physics, Chemistry, Maths, English, LR, College). Each tile is clear and transparent with only a thin light border and at most one very soft shadow. There is no thick bevel, frost/sparkle, coloured wash or glow. The background is plain.

- id: JRN-14108
  steps: Look at the story rings, the Rank cards and the dock's Quiz key on Home.
  expected: The original colourful art and the red Quiz key are back, drawn static (nothing spins, sweeps or glows), and every label is readable at 4.5:1 or better in both modes.

- id: JRN-14109
  steps: Open a Wit Card, the Match first screen and Rapid Fire.
  expected: They use the same clear glass with hairline borders. The Phase 141 Wit Cards viewer layout (big card, "…" for extras) and the Phase 138/140 behaviour are unchanged.
