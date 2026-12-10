# Phase 19 · Contrast, crispness, layout proof (G2 part 9 of 10)

Phase version: phase-19
Context: `../overview.md`; pockets: `../plan/G02.md` › Phase 19; fixed A / Y / Z: `../plan/README.md`. Phases 11–18 + 11.1 + 16.1 delivered: logo (traced master), light / dark tokens, teal glass, every stylesheet and JS / chart / PDF / share colour on tokens (COLOUR_MAP phases 15–18 left 0), colour helper `lib/colours.js`, `brand_palette.py`, raw-hex guard, contrast walks covering full pages and gradients.

## Overall goal
One complete, independent proof pass over the whole branded site, plus the small fixes it finds. **This is the only G2 phase allowed small layout fixes**, limited to the items listed below.

Items to fix (decided):
1. **High Chance page sideways scroll at 340 px** (FIX_LIST from Phase 17): find the overflowing element and make it wrap or scroll inside its own box. Before/after pictures.
2. **Copy that names a colour** must match the colour (owner rule overrides REQ-183 for these lines only): "Laal column mein aap ho", "laal patti" and any other line naming red / pink / laal / gulabi for something that is now blue or teal. Rename to the right colour word in the same language style (e.g. "Neela column mein aap ho"). Use a script to find every colour word in student / owner text and list them in the gate.
3. **Series hub "Today's marks" tile** (pre-existing low contrast) and **rank tool cards** (came out flat blue): readable solid tone for the tile; a soft two-tone royal-blue gradient for the rank cards (≥ 4.5 : 1 text).

## Functional requirements
- REQ-184 [always] A full contrast walk (student + Super Admin + Matched; 340 / 390 / 1440; light + dark; glass and gradients measured on the worst case) shall find 0 body text below 4.5 : 1, 0 large text / icons below 3 : 1, 0 white-on-orange, and teal text only as Teal Ink.
- REQ-185 [always] Every interactive control shall show a visible focus ring (keyboard walk on landing, Home, player, result, Super Admin home).
- REQ-186 [always] The logo shall be crisp at DPR 1 / 2 / 3, light and dark; favicon visible in the tab; og:image 1200×630 valid.
- REQ-187 [always] Layout boxes vs before-pictures ± 2 px except items 1 and 3 (explained); `data-testid` counts equal; 0 sideways scroll at 340 px on every walked screen (after item 1).
- REQ-188 [always] Tap targets ≥ 44 px on student screens, no worse than the Phase 4 baseline; reduced-motion behaviour unchanged.
- REQ-189 [always] No rendered line shall name a colour that doesn't match what it describes (script + list).
- REQ-190 [always] Results written to `memory/neetlive/G2_PROOF.md` (counts, fixes, pictures), covering 06 §6 proof items 1–5.

## Journeys
- id: JRN-165
  steps: Run the full contrast walk; read G2_PROOF.md.
  expected: 0 failures per REQ-184; counts recorded.
- id: JRN-166
  steps: Open High Chance at 340 px.
  expected: No sideways scroll; content readable; before/after pictures.
- id: JRN-167
  steps: Run the colour-word script; open the lines it lists.
  expected: Every colour word matches its colour; "Laal column" lines renamed.
- id: JRN-168
  steps: Open the series hub Today's marks tile and the rank tool cards, light and dark.
  expected: Readable solid tile; soft two-tone blue rank cards; ≥ 4.5 : 1.
- id: JRN-169
  steps: Keyboard-walk landing, Home, player, result, Super Admin home; screenshot the logo at DPR 1/2/3.
  expected: Visible focus on every control; logo crisp.
- id: JRN-170
  steps: Boxes, testids, tap targets, sideways scroll at 340 px on all walked screens; speed median of 3.
  expected: Per REQ-187/188; speed ≤ +5 %.
