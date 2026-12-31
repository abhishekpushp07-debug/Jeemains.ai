# Iteration P141 revision 2 — Apple-style clear glass, original colours kept

Owner: "Colour design sab sahi hai tiles ka, bas clean transparent ho tiles, side se bas halka border. ... Ekdum Apple UI."
CRED reference dropped. REQ-14111..14115, JRN-14107..14109. Evidence: /app/memory/product/phase141/evidence.md ("Revision 2").

## Implemented
- Home Explore: the original 2-col rounded-square grid (gridLayout restored: 2 / 3 / 6 columns, TILE_ASPECT). Each tile is clear
  glass (white 0.5 / 0.035 fill, a 1 px hairline with a faint hint of the subject colour, one soft shadow), the owner's icon
  (bundled cutout, light/dark variant) and the coloured word as live text; Soon pill top-right for English / LR.
- Icons: memory/product/phase141/cutout_r2.py un-mixes the owner's slab out of his tile bitmaps (no icon-only source existed).
  Output frontend/assets/images/tiles/<id>.webp and <id>_dark.webp (320 px, 4-23 KB each).
- Story rings: BubbleFace art restored; StoryRing = static thin band (original colours, grey once seen) + page gap + face.
- Rank cards: GlassStack / GlassDial / GlassTarget back with an `accent` prop (teal / blood red / tangerine).
- Dock: red Quiz key with light hairline + neutral shadow; gold "QUIZ" label (quizKey.label).
- theme.ts: light text royal blue again, brand #4A63D6, CTA #2341B0; page #F2F4F8; clearer glass and light blue-grey hairlines;
  navy text / brand / CTA restored (flat); storyRing icon colours restored; water ink / chips / hue restored; liquid dock clearer.
- Match world.ts: teal / pink inks, accents, bars, tabs back on the plain page; CTA = world accentLo (flat). SubjectTabs:
  gradient colour orb + coloured rim when chosen.
- Rapid Fire: RaisedButton flat (no lip / gradient / ink shadow); RF Sheet clear dark glass.

## Not changed
Backend, data, tests, API, app.json, dependencies. Match engine / state, Phase 138 chooser, Wit Cards viewer layout ("…").

## Known / deferred
The pale glass icons (English, College) are delicate in dark mode. Rank's own screens keep their jl design. Match stays light
in dark mode. Not checked on a physical device.
