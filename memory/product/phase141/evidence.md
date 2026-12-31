# Phase 141: simple, clean glass UI (evidence)

Preview only. Visual only: no API, backend, data, content, Match engine/state or game-rule change. No new dependency,
image, font or native package. app.json untouched.

## What changed (through the shared tokens / components, so every screen inherits it)

- **Background (REQ-14101).** `Backdrop` is one plain view: light `#F7F8FA`, dark one deep near-black navy `#0A0E1A`.
  The three-stop gradient and the three drifting orbs are gone. Home's full-screen droplet picture (`HomeBackdrop`), the
  study screens' washes (`InnerWash`, `WaterWash`), the story glows (`Glow`), the Match world's gradient / waves / bubbles
  and the Rapid Fire arena's blood-red stage are gone too. The arena stage is now the same navy.
- **Clean glass (REQ-14102).** `LiquidMaterial` (dock, round buttons, pills, fields, sheets), `GlassCard`, `Track`,
  `DropletLens`, `DomeLens`, `WaterSheet`, `WaterCardSkin`, `StoryRing`, the Home circles and the Wit Card panel each draw
  a translucent fill, ONE hairline rim and ONE soft shadow. Removed: sheen, caustic, refraction band, specular line / arc,
  inner rim / inner shade, gradient SVG rim, coloured tint / blush, press glow, the light sweep, Shine's running edge,
  colour swap, gloss, glint and sparkles, and the GlossyCTA gloss cap + sweep. No live blur anywhere now (no BlurView,
  GlassView or backdrop-filter; `LiquidTarget` is a pass-through).
- **Tokens (`src/theme.ts`).** Light: plain near-black labels `#121418` (was royal blue), quiet greys `#454A56` /
  `#5C616E`, the main action is a plain black pill. Dark (navy): white labels, greys `#CDD1DC` / `#A6ACBA`, a white pill.
  ONE accent, red (`brand` light `#D3263A`, dark `#FF6B78`; the Select chapter button keeps `selectRed`). Story-ring
  and bubble icons are monochrome. The classic dark palette (Rank chrome, Rapid Fire) gets the same navy page and glass.
- **Wit Cards viewer (REQ-14103).** `SlideCard` is one big clean glass panel (radius 32, padding 28 / 32, readable width
  max 620 and centred on a wide screen): the subject · chapter line, the figure / formula, the title at 30 px, the text
  at 18 px and at most ONE tag (Beyond NCERT in the accent, else "asked in"). The subject icon chip is gone. The second
  tag and the note sit behind a new 56 px "…" button next to "Is chapter ka Rapid Fire" (`story-more`; shown only when a
  slide has extras; open = the slide holds). Rapid Fire, Open card, Agla chapter, the Chapter / Cards tabs, the strip and
  the Phase 138 chooser are unchanged in behaviour.
- **Home (REQ-14104/14105).** The 6 tiles are CRED-like soft glass circles (100 px on a phone, 3 per row; 104 px, 6 in one
  row from 560 px wide) with a monochrome line icon, the plain label and a quiet line below, and one small "SOON" badge.
  The story rings are clean circles with a small red dot while unread. "EXPLORE" is a quiet grey, uppercase,
  letter-spaced label. The Rank cards lost their teal / blood-red / tangerine skins and glossy 3D objects (a soft circle
  with a line icon now). The dock's Quiz key is a plain red circle with a white line icon (was the animated liquid orb);
  its label is plain "Quiz".
- **Elsewhere.** Match: plain page, black CTA pills, Physics / Chemistry / Maths chips are clean glass with a small
  subject marker dot, the HUD TIME / MOVES badges lost their gloss cap and use one deep fill. Rank tiles keep their own
  faces but lost the running edge / gloss / glint. Rapid Fire's teal buttons ink dark (7.6:1; white was 2.5:1). The
  first-run exam cards lost their tinted water wash. The chapter-stories viewer page is the navy (was true black) without
  the exam glow.

## Files touched (all under /app/frontend)
app/(tabs)/home.tsx, app/choose.tsx, src/theme.ts, src/glass/Glass.tsx, src/glass/liquid/{Material,Droplet,Press}.tsx,
src/background/Backdrop.tsx, src/home/{HomeBackdrop,FeatureCard,StoriesRow}.tsx, src/explore/ExploreGrid.tsx,
src/nav/GlassTabBar.tsx, src/objects/StoryRing.tsx, src/stories/{SlideCard,StoryPage,Viewer,Glow,FormulaRings}.tsx,
src/chapterstories/ChapterViewer.tsx, src/tint/{tint,water}.tsx, src/witcards/SubjectArt.tsx, src/kit/feedback.tsx,
src/account/ui.tsx, src/jl/analysis/Shine.tsx, src/jl/theme.ts, src/jl/rapid/arena.tsx, src/match/ui/{World,world}.tsx,
src/match/ui/setup/SubjectChips.tsx, src/match/ui/portal/MatchBubble.tsx, src/match/ui/game/Hud5.tsx.
Not touched: src/match/engine, src/match/state, src/kit/ChapterChooser.tsx (restyled only through tokens), app.json,
backend, data, content, tests.

## Screens (light + dark, 390 px; Home and Wit Cards also 760 px)
`shots/before/` and `shots/after/`: `<scheme>_<width>_<screen>.png` for home, viewer (a card with a formula figure),
chooser (Wit Cards chapter chooser), match (with the red Select chapter), board (in play), result, rf-question,
rf-result, rank, colleges, story (a chapter story), account (Me), sheet (Rapid Fire's Leave sheet); 30 per side.
Method: `shots141.mjs` (an exported web build on :8235, /api proxied to the preview backend, a fresh guest each).
The before "board" shots show Match's first-round coach card over the board (the after run skips it).

## Contrast (Q-14102)
`contrast141.py`: every visible text node's computed colour (alpha-blended) against the colour painted under it in the
screenshot. Results in `shots/<side>/contrast.json`.
- before: 545 text nodes, **18 under 4.5:1** (gold "QUIZ", teal "Pick a chapter to play", "Sign in" on periwinkle, RF teal
  "Finish & see summary", Match HUD TIME / MOVES, Rank tab label).
- after: 648 text nodes, **0 under 4.5:1** (both modes, all 30 shots).
Limits: text drawn inside images / SVG (formula pictures, the wordmark) is not checked.

## Layers per glass surface (Q-14101), code review
| surface | before | after |
|---|---|---|
| GlassCard | container + shadow + clip + sheen + spec arc + base gradient + gloss + inner-shade/tint + specular + SVG gradient rim (~10) | container (fill + 1 rim) + shadow layer = **2** |
| LiquidMaterial (dock, buttons, pills, sheets, fields) | shadow + clip + blur/glass + base + sheen + caustic + inner rim + refraction + arc + specular (+ sweep) (10–12) | **1** view: fill + 1 rim + 1 shadow |
| Lens (tab / segmented) | 8–9 (rainbow edge, body, 2 gradients, caustic, rim, spec, glint, arc) | **1** (Dome: 2 incl. wrapper) |
| Segmented track | 1 + gradient + seams + arc + sweep | **1** |
| Water sheet / Wit Card skin | 8 / 3 | **2** / **1** |
| Story ring | turning band + pearl + gloss + specular + shine (animated) | shadow + circle = **2** (+ red dot when unread = state) |
| Home tile | art image + deck cards + glass placeholder | shadow + circle = **2** (+ SOON badge) |
| Wit Card (story slide) | Shine: edge gradient + spin + face + backdrop gradient + gloss + glint | shadow + panel = **2** |
| Backdrop | SVG gradient + 3 animated SVG orbs (+ Home photo) | **1** |
DOM proxy (`dom141.mjs`, `runs/dom_*.json`, after first paint + 6 s, Home includes its pre-built screens):
Home 2,102 → **1,110** elements, `background-image` layers 315 → 6 (the wordmark and the pre-built Match level bar /
Important button), images 22 → 2; Wit Cards viewer 304 → **221** elements, running animations 4 → **0**;
`backdrop-filter` 0 on both sides.

## Timing (Q-14103, JRN-14105)
`j141.mjs`, the Phase 135 method (exported production web build served like production on :8235, /api → :8001, 4× CPU,
190 ms, 9 / 1.5 Mbps, 412×915). Differences from P135: guest session (the perf135 heavy users were deleted at that
phase's close), the preview backend on :8001, and "Wit Cards open" defined as a warm direct open of
`/stories/jee-physics-11?chapter=jee-phy-11-laws-of-motion` until the card title is painted on top. J2 = repeat open
after the service worker installed, until the Physics tile is painted on top. 5 runs each, raw in `runs/*.json`.
| run | J2 Home repeat open (ms) | median | JW Wit Cards open (ms) | median |
|---|---|---|---|---|
| before (build of 8c5273f1, no P141 change) | 1754 1785 1769 1766 1759 | 1766 | 1894 1946 1795 1929 1808 | 1894 |
| before2 (re-run, same build) | 1741 1753 1791 1765 1795 | 1765 | 1848 1902 1854 1777 2177 | 1854 |
| after_final (the committed UI) | 1513 1531 1533 1490 1536 | **1531** (−13%) | 1811 1697 1705 1714 1815 | **1714** (−8 to −10%) |
Load average at start: before 1.47, before2 3.54, after_final 4.10 (after was measured under the higher load).
The last fix (choose.tsx, the first-run exam cards) landed after these runs; it is not on either measured path.

## Builds and checks
- `node scripts/check-worklets.js`: **Worklet check passed (492 files)**, zero findings. No gesture handler, animated style
  or withTiming / withSpring callback was added; removed decoration took its hooks with it (Sweep, Glow, orb drift).
- `tsc --noEmit -p .`: 0 errors.
- `npx expo export --platform android --no-bytecode`: exported (/tmp/p141/android). `expo export -p web`: exported.
- The live Expo web preview bundles and renders the new look (first-run exam screen checked).

## Not done / open
- Rank (JEELIVE port, `src/jl`) keeps its own design system: coloured tool tiles and its fonts. Only the moving / glossy
  Shine layers and the arena's blood-red stage went; its faces were left (their words are inked for them).
- The Rapid Fire question card keeps its JL card art (the dark card back with symbols) on the plain navy stage.
- The Match world is light in dark mode too (as before this phase); its tiles keep their set colours (game information).
- The chapter-stories viewer (`/chapter-stories/*`) stays dark in light mode (now the plain navy, no glow).
- Not run on a physical Android / iOS device; checked on the web build and the Android export only.
- Some now-unused code stays in place (StoryRing's spin / shine helpers, World's Background, LiquidOrb) to keep the diff
  small; nothing renders it.

# Revision 2 (owner, 31 Dec 23:28): Apple-style clear glass, original colours kept (REQ-14111..14115, JRN-14107..14109)

Owner: "Colour design sab sahi hai tiles ka, bas clean transparent ho tiles, side se bas halka border. Mera pehle wala
attachment bhul jao. Ekdum Apple UI." The CRED reference is dropped; UI commit **2c8727b5**.

## What changed
- **Home Explore tiles (REQ-14111/14112, JRN-14107)**: the original 2-column large rounded-square tiles are back. They use the
  original gridLayout: the owner's tile shape, 3 columns at 560-1099 px and a shelf of 6 at 1100 px and up. Each tile is clear
  glass: fill white 0.5 in light mode, white 0.035 in dark mode. It has one 1 px hairline, a faint line of the subject's colour
  (alpha 0.22 light, 0.26 dark), and one very soft shadow. There is no bevel, frost, sparkle, wash, inner shade, gloss or glow.
  The owner's colourful icons sit above the coloured word, and English and LR keep their "Soon" pill in the top-right corner.
  Taps are unchanged: a subject opens /subject/..., a "Soon" tile shows the note. Both were checked on the live preview.
- **How the icons were made**: the old tiles were the owner's bitmaps, with the bevelled frosted slab baked in together with the
  icon and the printed word. Neither the repo, its git history nor the asset host has an icon-only file. So each icon is a
  **cutout of the existing asset**, made by `cutout_r2.py` (numpy + PIL, settings in `cutout_r2.json`):
  - It fits the slab's smooth inner background (a robust 2-D polynomial) and un-mixes every pixel against it, using
    C = B + a(F - B). The icon's own colours are kept; nothing is redrawn or recoloured.
  - It finds the icon as the biggest blob in the blurred difference map and drops the printed word. LR's word sits close to its
    puzzle piece, so LR is cut just above the word.
  - It crops one fixed 640/1600 window around each icon, so the icons keep their sizes relative to each other and to the tile
    (the puzzle stays small and the atom stays large).
  - Output is a 320 px webp with alpha. The light set reproduces the icon exactly on the white slab. The dark set uses a steeper
    alpha (k = 26), so the pale glass icons keep their light colours on navy instead of turning see-through.
  - The 18 files (9 icons × light/dark) are bundled in `assets/images/tiles/`. All 18 are in the Android export.
- **Coloured words**: the printed word is now live text in the word's own colour, picked for ≥ 4.5:1 on the clear tile. Red is
  #C8231B light / #FF7A6E dark, Zoology blue #1C66C4 / #8CC2FF, Botany green #23782A / #7FDB88. The words read as the owner's
  tiles print them: Physics, Chemistry, Maths, English, LR, College (and Botany, Zoology, Profile for NEET).
- **Image weight on Home** (the six tiles one exam shows), all ≤ before:

  | | Before (Phase 140, `/api/art/v1/ca/1024` webps) | Revision 2 light | Revision 2 dark |
  |---|---|---|---|
  | JEE tiles | 177,074 B | 88,216 B | 84,950 B |
  | NEET tiles | 164,152 B | 94,250 B | 89,086 B |

  The bundle carries all 18 files: 262,492 B in total; one exam in one mode uses 85–94 KB of them.
- **Original colours restored (REQ-14113/14115, JRN-14108)**:
  - **Story rings**: the owner's bubble art is back (Formula star, Dream target, ∞ Match, English, LR, subjects). The Formula
    star placeholder is gold → pink again and Match's ∞ is purple again.
  - **Ring frame**: a clean thin ring (2.5 px band in the original colours, a calm grey once seen), a 2.5 px gap of the page,
    then the face. It is drawn static: no turn, shine, gloss or glow (decorative motion stays off app-wide, REQ-13336). The red
    unread dot from Phase 141 is gone. Rings are 70 px again.
  - **Rank cards**: the glass objects are back with an `accent` prop in each card's original colour. Cut off is teal
    #12808C / #5FD3E0, Rank World is blood red #C21D3D / #FF7D93, Target is tangerine #E0701A / #FFA24D. The cards themselves
    stay clean glass (no coloured skin) and the dial's needle is still.
  - **Quiz key**: a static red circle (#D3263A) with a light 1 px hairline, one soft neutral shadow (the red-tinted halo is gone)
    and a white icon. "QUIZ" is in the original gold again (#9A6412 light, #FFC24D dark), with no glow.
  - **Headings and text**: the light palette's text is the original royal blue again (#2341B0, #3B4C86, #4A5A8E), so "Good
    evening", "Explore" and the card titles are blue. The accent is the original blue one shade deeper (#4A63D6, for 4.5:1) and
    the main button is the royal-blue pill. Navy restores white headings, #DFE4FF / #C4C9E5 secondary text, the #A9BCFF accent
    and a flat #2363EB main button.
  - **Section titles**: "Explore" is a normal-case section title again, and the Rank cards' eyebrow lost its extra spacing.
  - **Match**: the worlds' teal (JEE) and pink (NEET) inks, accents, bars, tabs and board hairline are back on the plain page.
    The main button is a flat pill in the world's deep accent (#06737A / #B00C5C, white words ≥ 4.5:1). The subject tabs have
    their colour orbs again (static gradient, white icon) and a thin rim in the subject's colour while chosen. The Phase 141
    deep moves/time badges are kept for their contrast.
  - **Wit Cards insides**: the teal / pink hue and the chosen-chip inks are back, and the water ink is the original deep
    blue-slate.
- **Apple style everywhere else (REQ-14114, JRN-14109)**:
  - The light page is one calm #F2F4F8 (iOS grouped grey) and dark is one #0A0E1A.
  - All glass is clearer, with a thin light hairline:
    - light glassTop 0.78 → 0.55, Wit Card 0.86 → 0.66, water sheets 0.8 → 0.6, dock 0.82 → 0.72;
    - dark fills 0.06 → 0.05, rims 0.12 → 0.14;
    - light rims are a faint blue-grey (30,45,110 at 0.09-0.10).
  - Rapid Fire buttons lost their raised lip, gradient face and text shadow (flat face, thin line). The RF sheet is clear dark
    glass (#161B2A 0.96, white 0.14 hairline).
  - Kept from Phase 141: no live blur, sheen, glow or sweeps; fill + one hairline + one shadow; the big Wit Cards viewer card
    with "…" for extras. Phase 138's chooser and the Match engine and state were not touched.

## Screenshots (after, `shots/rev2/`)
- At 390 px, in light and dark: `<scheme>_390_home.png`, `_viewer.png`, `_match.png` (Match first screen),
  `_rf-question.png` and `_sheet.png` (the Rapid Fire leave sheet).
- At 760 px: `<scheme>_760_home.png`, plus `_760_viewer.png` as an extra.
- These were taken with `shots141.mjs` on the exported web build, as a guest.
- The Home Rank cards (the coloured objects) were checked by scrolling on the live preview. That shot is not saved in `rev2/`.

## Contrast (`contrast141.py rev2` → `shots/rev2/contrast.json`)
- **231 text nodes checked; 0 under 4.5:1.**
- Not checked: text inside images (the wordmark, the owner's ring bubble pills and formula pictures). The Match setup's
  disabled Quick Match / Challenge buttons sit at 50% opacity (disabled state) and are skipped by the check.

## Timing (`j141.mjs`, Phase 135 method, 5 runs each, medians, guest)

| Build | Home repeat open (J2) | Wit Cards open (JW) |
|---|---|---|
| Phase 141 after (reported then) | 1531 ms | 1714 ms |
| Phase 141 after, re-run this session (`runs/p141after_recheck.json`) | 1535 ms | 1763 ms |
| **Revision 2, run 1** (`runs/rev2.json`) | 1543 ms | 1607 ms |
| **Revision 2, run 2** (`runs/rev2_run2.json`) | 1529 ms | 1585 ms |

- **J2**: the same as Phase 141 within run-to-run noise. Revision 2 sits 6 ms under to 12 ms over the Phase 141 numbers, and the
  runs spread over ±40 ms.
- **JW**: faster.
- The tile icons load after Home's first paint, as the owner art did before.

## Checks
- `node scripts/check-worklets.js`: **Worklet check passed (492 files)**, zero findings. No animation was added.
- `tsc --noEmit -p .`: 0 errors.
- `npx expo export --platform web`: exported (/tmp/p141r2/web).
- `npx expo export --platform android --no-bytecode`: exported (/tmp/p141r2/android), with all 18 tile icons in its assets.
- eslint on the touched files: 0 errors, 6 warnings. The warnings are unused helpers that were already unused before this
  revision, and the duplicate expo-router import in home.tsx.
- No dependencies, fonts, images or native config were added (the icons are cutouts of the owner's existing art). No backend,
  data, tests or API changes.

## Open
- The cutouts are image processing, not the owner's own icon-only exports. The pale glass icons (English book + A, the College
  cap) are faint by nature, as on his slabs; in dark mode they read lighter but stay delicate. If he has icon-only files, each
  swap is one line in `ExploreGrid.tsx` (ART).
- Rank's own screens (`src/jl`) keep their own design system. The Rapid Fire question card keeps its dark card art.
- Match stays light in dark mode, as before.
- Not run on a physical Android / iOS device: checked on the web build, the live web preview and the Android export only.

## Revision 2 follow-up (tester iteration_152)
- **Contrast fix**: the red control was `selectRed` (#D3263A), and its small subtitle carried opacity 0.9. That made the subtitle
  white at 0.9 on #D3263A, measured at 4.38:1. The red is now one shade deeper, **#C8231B**, shared with the Quiz key. The
  subtitle is full white again.
  - Measured live on the preview, light and dark: "Select chapter" (18 px) and "No chapter chosen yet · 75 available" (12 px)
    are both **5.66:1**. The white icons on the control have the same ratio.
- **Rapid Fire font**: not new from Phase 141 or Revision 2 (no font code was touched in either).
  - Rapid Fire uses Figtree (`src/jl/theme.ts` fonts). On the web its faces load 2.5 s after launch (Phase 102,
    `app/_layout.tsx` whenCalm → loadAsync(RF_FONTS)). Each family was a bare "Figtree-800" with no fallback.
  - So on a cold open straight into Rapid Fire, or a slow dev asset server (Metro `?unstable_path` assets), the browser drew
    its default serif until Figtree arrived. A warm session shows Figtree, which matches my screenshots.
  - Fix, with no new font files:
    - On the web, every Rapid Fire family now falls back to the app's Geist (loaded at boot) and then to sans-serif, for
      example `Figtree-800, Geist-700, sans-serif`. The mono faces fall back to ui-monospace.
    - Each Rapid Fire screen also calls loadAsync(RF_FONTS) when it opens (a no-op once loaded).
    - Phones keep the bare names (they already fall back to the system sans-serif).
  - Verified live with the Figtree files blocked: the question screen renders in Geist (sans), not serif.
- Checks: tsc 0 errors; worklet check passed (492 files); Android export (`--no-bytecode`) built.
