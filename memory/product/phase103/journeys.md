# Phase 103 journeys: Home art v3 and wide screens

superseded: none. The 22 Dec art slots are replaced only where new owner art exists. Layout, routes and tile order are unchanged.

- id: JRN-10310
  steps: Open Home on JEE and on NEET, phone and tablet sizes.
  expected: Physics, Chemistry, Maths, LR and English show the v4 small-word tiles. College, Botany, Zoology and Profile show v3 until their v4 files arrive. All tiles are the same size, with no white edge.

- id: JRN-10301
  steps: On a phone (412×915), in light mode with JEE selected, open Home.
  expected: Six tiles in the usual order. Physics, Chemistry, Maths, English, LR and College show the new clear-glass art with red labels. No tile shows a white square around its glass. The background is lighter than before, with the droplets at the sides and none behind the tiles.

- id: JRN-10302
  steps: Switch to NEET on Home.
  expected: Botany, Zoology, Physics, Chemistry, College and Profile appear, all six in the new clear-glass art with no white square edges.

- id: JRN-10303
  steps: Look at the Stories row on JEE, then on NEET.
  expected: On JEE, all six bubbles use the new art: Dream/College (pink cap), Physics (gold Atom), Chemistry (teal Flask), Maths (blue π), English (violet A) and LR (orange puzzle). Each is cleanly round, with no square corners, no leafy background corners and the name pill readable. On NEET, all five bubbles (Dream, Physics, Chemistry, Botany leaf, Zoology paw) use the new art, and the Zoology label under its sphere is readable.

- id: JRN-10304
  steps: Open Home at fold-open size (673×841) and at tablet sizes (800×1280 portrait, 1280×800 landscape, 1024×1366).
  expected: The background covers the whole screen edge to edge. The tiles are size-capped and centred with even gaps, with no stretched tile, no bare white band and no tile stuck to one side. Every tile stays fully visible and tappable.

- id: JRN-10305
  steps: On a fold-size screen, resize between closed (360×800) and open (673×841) widths, then rotate a tablet.
  expected: Home re-lays immediately, with no white flash, no overlap and no clipped tile.

- id: JRN-10306
  steps: Look at the English and LR tiles.
  expected: The "Soon" badge sits in a corner and does not cover the printed "English" or "LR" label.

- id: JRN-10307
  steps: Tap each tile on JEE and on NEET.
  expected: Each tile opens the same screen as before. English and LR keep their current Soon behaviour.

- id: JRN-10308
  steps: Switch to dark mode and repeat JRN-10301 and JRN-10304.
  expected: Navy droplet background, the same new art with no white square edges, and the same wide-screen layout.

- id: JRN-10309
  steps: Cold-open Home at 4× CPU slowdown, 3 runs, then scroll.
  expected: First paint is no slower than 2,598 ms (JEE) and 2,702 ms (NEET), and the scroll median is ≥ 58.5 FPS.
