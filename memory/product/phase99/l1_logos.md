# Pocket L1: Wit Cards subject and Colleges logos (frontend only)

## Changed files
- NEW `src/witcards/subjectArt.ts`: one map with 6 entries (physics, chemistry, mathematics, botany, zoology, colleges). Each holds the owner's public URL, used exactly as supplied (nothing bundled, nothing redrawn), plus one shared crop: x .185, y .155, w .625, h .69. I measured all 6 images from their edges, and the glass tile sits at about the same place in each.
- NEW `src/witcards/SubjectArt.tsx`: draws the cropped logo.
  - Layout is done with percentages and aspectRatio, so there is no measuring pass and no extra render.
  - Uses expo-image with a memory-disk cache, a recyclingKey, a 120 ms fade and allowDownscaling.
  - The placeholder stays underneath until the image loads. If the load fails or the phone is offline, the placeholder simply stays.
  - `prefetchArt()` warms all 6 images.
- `src/explore/ExploreGrid.tsx`:
  - Each tile shows its logo, with no name text drawn over it.
  - NEET: the Biology tile is split into Botany and Zoology. They open `/subject/biology?group=botany|zoology`.
  - Colleges uses its logo for both JEE and NEET. On NEET it is full width: a logo square on the left, with its one line and a chevron beside it, never over it.
  - The placeholder is now a static glass tile (icon, name, line) instead of the moving liquid orb.
  - Logos start loading only once Home has painted and gone idle. That same moment prefetches all 6.
- `src/witcards/SubjectScreen.tsx`:
  - Shows a 48 px logo beside the title.
  - `?group=botany|zoology` shows only that group, and the eyebrow reads "NEET · BOTANY".
  - With no group or an unknown group, the screen is the same as before, with no Biology logo.
- Not touched: Stories, Match, portal rings, Rapid Fire, the Colleges screens, and `home.tsx`. I left out the optional Colleges screen header logo to keep the Colleges screens untouched.

## Home first paint (web export, 4× CPU, 390×844, 7 runs alternating, median ms until the Explore grid is visible)
| exam | before | after |
|---|---|---|
| JEE | 2800 | 2689 |
| NEET | 2860 | 2794 |

Raw runs are in `l1_firstpaint_jee.json` and `l1_firstpaint_neet.json`. The harness is `l1_firstpaint.mjs`.

Two earlier versions of this change were slower:
- Starting the logos as soon as the grid mounted cost about +120 to +300 ms, because the 6 files are 0.44–1.04 MB each (about 4.7 MB total) and the image host does no resizing.
- Keeping the living orbs as placeholders made NEET about 150 ms slower.

The final version fixes both: logos load after idle, and the placeholders are static.

## Checks
- tsc and eslint: clean.
- Screenshots in `shots/` (made with `l1_shots.mjs`): `logos_{jee,neet}_grid_{360,412}`, `logos_{physics,botany}_header_{360,412}`.
- Smoke checks:
  - Zoology focus works.
  - Biology with no group shows both groups and no logo.
  - An unknown group shows the full Biology screen.
  - Offline, the logos are blocked, the static tiles show with their names, and nothing breaks (`logos_smoke_offline_390`).

## Note for the owner
Smaller copies of the art would save mobile data. Each file is up to 1 MB; a ~512 px webp is about 40 KB.

## Fix round 1 (root review, 22 Dec)
1. **Logo text clipped at the bottom.**
   - I re-measured the glass tile including its base reflection: y 17.5 %→85 %. The crop window is now y 13.75 %→88.75 % and x 12.5 %→87.5 %. That is the whole glass tile plus an even 5 % margin, centred.
   - The window is fitted by height. The spare width is filled with more of the same image.
   - Proof: `l1_fit.mjs` checks 320/360/412/430 px × JEE/NEET, every tile, from the real DOM boxes. Top and bottom margins are 5.0 % / 5.0 % on every tile. The glass is centred, with left and right gaps within 1 px of each other. The art covers the full tile. **0 fails** (`l1_fit_result.txt`).
   - Font scale: the art contains no live text and the tile heights are fixed. The app's `T` text also uses `allowFontScaling={false}`, so the system font size cannot change the fit.
2. **NEET full-width Colleges tile.**
   - The full College glass tile is now centred with the same 5 % margins, and the side text is gone. "Colleges. AIIMS · MBBS · BDS" stays in the accessibility label.
   - The square source image cannot fill a 2.7:1 tile on its own. Past the image edges I continue it with its own outer 17 % glow band, repeated and flipped so each join is seamless. It uses the same cached image (no extra download), with no recolour and no blur. The bands appear only after the logo has loaded.
   - Close-up: `shots/logos_neet_colleges_tile_412.webp`.
3. **Performance still better than before** (4× CPU, median grid-visible ms): JEE 2830→2671, NEET 2805→2721.

# Pocket L2: owner art and the final Home layout (22 Dec, frontend only)

## What changed
- `src/witcards/subjectArt.ts` is the single art map.
  - **Square tiles:** physics, chemistry, mathematics, botany, zoology, colleges, english, lr, profile, plus biology (kept in the map but unused). All use one measured crop: the whole glass tile with a 5 % margin.
  - **Bubbles:** physics, chemistry, maths, college, botany, zoology, english, lr, plus biology (unused). Each bubble crop was measured on its own image. It is a square around the bubble, sized so the whole bubble and its label pill (Zoology: the word under the bubble) fit inside the round face.
  - `HOME_BG`: light sky-blue for both exams, navy for dark mode.
  - `homeArt(exam)`: the list prefetched at idle.
- **Home grid** (`src/explore/ExploreGrid.tsx`): 6 tiles in a 2×3 grid.
  - JEE: Physics, Chemistry, Maths, English, LR, College.
  - NEET: Botany, Zoology, Physics, Chemistry, College, Profile (Profile opens `/me`).
  - English and LR show a "Soon" chip in the top-right corner, over the glow. Tapping them shows the note "English/LR Wit Cards are coming soon".
  - The placeholder is text only.
  - The third row mounts just after first paint, in a slot already reserved at its height, with a 200 ms fade. Measured: the two extra tiles otherwise cost 60–100 ms of first paint.
- **Fit** (`src/witcards/SubjectArt.tsx`): on a box wider than the image itself (430 px phones), the art grows just enough to cover the box.
  - Images load one after another in mount order (`useArtTurn`, 70 ms apart), so they don't all land in the same moment.
  - The mirrored glow bands from L1 are removed.
- **Biology** (`src/witcards/SubjectScreen.tsx`):
  - `/subject/biology` with no group shows the chooser, with the title "Choose a subject", no logo and no class tabs.
  - `?group=botany|zoology` shows the title "Botany"/"Zoology", that group's logo and a "Switch to …" control (router.replace, so Back still returns to the chooser).
  - Back from a deep-linked filtered screen goes to the chooser.
  - Important, Favourites and chapter/card links are unchanged.
- **Stories** (`src/home/StoriesRow.tsx`):
  - Every subject ring has a bubble face (JEE and NEET).
  - The Dream ring with no college chosen shows the College bubble.
  - JEE ends the row with English and LR rings ("Soon" tag and note, label "English\nSoon"). They are counted in the shine sequence and mount after first paint, since they sit off screen.
- **Match portal rings** (`PortalRings.tsx`): only the face changed, now `BubbleFace`. There is no NEET branch, so there was nothing to point at the NEET subjects.
- **Background** (`src/home/HomeBackdrop.tsx`, `app/(tabs)/home.tsx`):
  - One fixed image with contentFit cover, a 200 ms fade, loaded after first paint.
  - The root backdrop's orbs hold still while it is shown.
  - A light wash (white at 22 %) sits behind the greeting only, in light mode.

## Measurements (web export, 4× CPU)
- **Home first paint** (median ms until the grid is visible, 10 runs each):
  - JEE: 2627 before, 2598 after.
  - NEET: 2707 before, 2702 after.
- **Scroll FPS** (median of 6 runs):
  - JEE: 58.1 before, 58.5 after.
  - NEET: 60 before, 60 after.
  - Once the art is settled (9 s), JEE is 60/60.
  - While the ~7 MB of full-size art is still arriving (the first seconds), JEE shows a few more long frames: median 4 frames over 50 ms after, 0 before.
- **Fit** (`l2_fit_result.txt`):
  - 320/360/412 px, JEE and NEET, every tile: 5 % top and bottom margin, centred, fully covered, 0 fails.
  - 430 px: the glass tile is whole and covered, with 3.1 % margins.
- **Contrast** (`l2_contrast_light.txt` / `_dark.txt`):
  - Every greeting, Explore, Stories label and Rank card title/subtitle is ≥ 4.5:1. Worst is 4.73 in light, 5.53 in dark.
  - Without the wash, the greeting was 4.17 at NEET 412.
  - The Rank card eyebrow was not caught by the script. It sits on the Rank card's own glass, unchanged.
- **First-open image download** (Content-Length):
  - JEE: 7.26 MB light / 7.17 MB dark. Tiles 4.87, bubbles 1.82, background 0.57 / 0.47.
  - NEET: 6.91 MB light / 6.81 MB dark. Tiles 4.85, bubbles 1.49, background 0.57 / 0.47.
- **Offline** (`l2_offline.mjs`, image hosts blocked): Home on both exams shows the 6 placeholder tiles, the chooser shows its placeholders, and there are 0 page errors.
