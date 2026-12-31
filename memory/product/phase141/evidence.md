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
