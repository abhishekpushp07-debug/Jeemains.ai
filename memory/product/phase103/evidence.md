# Phase 103: Home art v3 and wide screens, evidence (23 Dec)

Frontend only. Files changed:
- `src/witcards/subjectArt.ts`: the single art map. It holds the new URLs, the per-file crop bounds and the background variants.
- `src/witcards/SubjectArt.tsx`: the slab clip.
- `src/explore/ExploreGrid.tsx`: tile size, column count and the Soon chip corner.
- `app/(tabs)/home.tsx`: the centred column on wide screens; the greeting wash is removed.
- `src/home/HomeBackdrop.tsx`: the tall and wide variants, swapped with no flash.
- `src/home/StoriesRow.tsx`: ring spacing is capped on wide screens; the English/LR Soon tag moves to the corner.

Not touched: routes, tile order, Match, Rapid Fire, Colleges logic, the backend, data. The art is used only by its public URLs; no file was copied into the app.

## Art and crops
Each crop is measured per file in 1600-px source coordinates. I used edge profiles and a background mask, then checked the result on overlays.
- **Tiles** (all 9 Home tiles are owner art v3). The crop is the glass slab only: no studio margin, no glow, no base reflection. It is taken 3 px inside the rim, and all tiles share one crop shape (903 × 1040), centred on each slab.
  - The corner radius is 0.105 × the tile width, matching the slab's own 90–100 px corner on a 910 px slab.
  - Slab bounds (left, top, right, bottom):
    - Physics WA0220: 343, 293, 1247, 1335
    - Chemistry WA0219: 342, 292, 1245, 1335
    - Maths WA0218: 342, 294, 1241, 1332
    - English WA0238: 342, 294, 1243, 1334
    - LR WA0239: 343, 294, 1250, 1338
    - College WA0241 (red label): 342, 294, 1256, 1338
    - Botany WA0259, Zoology WA0258, Profile WA0264: 344, 294, 1250, 1336
  - The pink College WA0221 and the generated Profile tile are not used.
- **Bubbles.** Each crop is a circle: the smallest that holds the whole sphere and its whole name pill, plus a small margin. The ring face clips it round, so no square corner shows, and the leafy pastel corners of LR and College fall outside the circle.
  - Circles (centre x, y, radius):
    - Atom WA0215: 792, 830, 640
    - Flask WA0214: 815, 850, 595
    - π WA0246: 838, 860, 574
    - English WA0247: 784, 812, 615
    - LR puzzle WA0248: 800, 865, 605
    - College cap WA0252 (Dream ring, JEE and NEET): 792, 870, 625
    - Botany leaf WA0253: 788, 880, 548. The small sprig at the top right is cut by the clean circle (the allowed option).
    - Zoology paw WA0250: 794, 886, 642. This one has no pill: the whole "Zoology" word under the sphere is inside the circle.
- **Art fidelity:** 0 recolours, 0 redraws, 0 stretches. Only crop and uniform scale are applied (contentFit fill on a crop box with the crop's own aspect).

## Background
- **Light:** a newly generated image in the same droplet style. It is much lighter: the centre averages rgb(236, 246, 253), against rgb(179, 227, 253) on 22 Dec. Droplets sit only along the side edges and corners, and the centre is plain (pixel spread 7.8 in the centre against 27 at the sides).
- **Dark:** navy with the same composition rule.
- **Variants:** each look has a tall version (848×1264) and a wide one (1264×848). The wide one is used when width ÷ height > 1.1. With contentFit cover the background fills the screen edge to edge at every size.
- **Rotate / fold:** the image for the new shape is placed on top of the old one, and the old one is removed only once the new one has loaded. The other variant is warmed into the cache after the first load.

## Layout
- **Tiles:** each tile is the slab at its own shape, size-capped. The grid is centred with even gaps.
  - Phones: 2 columns, cap 190 px.
  - 560 px of content and wider: 3 columns × 2 rows, cap 208 px (228 px from 760 px of content).
  - A landscape screen ≥ 1100 px wide: one shelf of 6, cap 160 px.
- **Content column:** from 600 px wide, Home is a centred column (720 px; 840 px from 1000 px wide; 1000 px on a wide landscape), with the background filling the rest of the screen.
- **Shadow:** a very soft one under each tile card (the theme's `shadow`, 0 10px 22px −12px).
- **Soon chips:**
  - English/LR tiles: the top-right corner of the slab, clear of the printed name.
  - English/LR Stories rings: the top-right corner of the ring, clear of the pill.
- **DOM checks** (`p103_shots.mjs`, report in `shots/p103_shots.json`): 28 Home shots (7 sizes × 2 exams × 2 looks). **0 fails**: every tile inside the viewport, no overlaps, equal tile sizes, the grid centred (left gap = right gap), the background covering the viewport.

| size | tile | layout | side gap |
|---|---|---|---|
| 360×800 | 156×180 | 2 × 3 | 18 |
| 412×915 | 180×207 | 2 × 3 | 20 |
| 673×841 (fold open) | 179×206 | 3 × 2 | 48 |
| 884×1104 | 208×240 | 3 × 2 | 110 |
| 800×1280 | 208×240 | 3 × 2 | 68 |
| 1280×800 | 143×165 | 6 × 1 | 166 |
| 1024×1366 | 228×263 | 3 × 2 | 150 |

- **Re-lay** (fold 360→673→360, rotate 800×1280→1280×800→800×1280, dark NEET 1024×1366→1366×1024→1024×1366): on the 2nd animation frame after each resize, a loaded background covers the screen and 0 tiles are clipped. The resize lands in frame 1 and React commits before frame 2. There is no flash, because the old background stays on screen until the new one is in.

## Performance
Method: `phase99/l1_firstpaint.mjs` and `l2_scrollfps.mjs`, web export, 4× CPU, same machine and same run. "Before" is today's committed 22 Dec build.
- **Home first paint** (median ms until the grid is visible, 10 runs each):
  - JEE: before 2,956 ms, after 2,999 ms.
  - NEET: before 3,065 ms, after 3,064 ms.
  - Both are equal within the noise; the runs are bimodal at 2.4 s and 3.0 s for both builds.
  - The machine is slower today: the unchanged 22 Dec build itself now measures ~3.0 s, against its 2,598 / 2,702 ms on 22 Dec. Against the same-run baseline the change costs nothing.
- **Scroll FPS:**
  - JEE light, 10 runs: before 60, after 60.
  - NEET light, 6 runs: 60 / 60.
  - NEET dark, 6 runs: 60 / 60.
  - An earlier 6-run JEE sample read 57 against 59.3, but a repeat with the same build read 60. It is noise, and the 10-run result above is the one to use.
  - A double rounded clip was removed from the tiles (cheaper scrolling).
- **First-open art weight** (tiles + bubbles + background, measured from the hosts):
  - JEE: 7.26 MB → 2.94 MB (−60%).
  - NEET: 6.91 MB → 2.78 MB (−60%).
  - The new owner files are 1600 px webp of about 0.2 MB each.
  - The other background variant (~0.45 MB) is warmed after first paint.
- **Smaller cropped variants:** not made. They would need a host (object storage or the backend), and this pocket allows neither; copying files into the app is not allowed. This is phase102 / S1 work.

## Contrast
Method: `p103_contrast.mjs` (a copy of phase99/l2_contrast.mjs with more sizes: 360, 412, 673 and 1024 px wide at 1400 px tall, plus 1280×800), scored with `phase99/l2_contrast.py`. Every Home text: greeting, name, Explore, Stories labels, Rank card texts, JEE and NEET.
- **Light:** the background's centre is now clean, so the L2 white wash behind the greeting is removed (it showed as a pale box on wide screens). Worst: 6.84 : 1 (a Stories label). Greeting: 7.09 : 1 or higher. 0 below 4.5. The full-text run with the wash in place had 224 measurements.
- **Dark:** worst 5.54 : 1 (a Rank card subtitle). 0 below 4.5.

## Known and out of scope
- With Match's JEE portal on, as in production, the Match portal rings' "New" badge still covers the bubble pill. That fix is W11, which is queued.
- The 21 pre-existing ESLint errors in untouched files are unchanged; the changed files are clean, and tsc is clean.

## Shots (`shots/`)
- `p103_{jee,neet}_{light,dark}_{412x915,360x800,673x841,884x1104,800x1280,1280x800,1024x1366}.jpg`
- Stories close-ups (3×): `p103_stories_{jee,jee_portal,neet}_{light,dark}_{start,end}.jpg`
- Re-lay frames: `p103_fold_*`, `p103_rotate_*`, `p103_rotate_dark_*`

## Phase 103b: v4 small-word tiles and sparse droplets (23 Dec, later)
- **Tiles:** all 9 Home tiles are v4 and v3 is retired. They are used on JEE and NEET wherever the subject appears.
  - Each crop is measured per file on the outer rim (edge profile in 1600-px coordinates, checked on zoomed overlays of the bottom and right edges). The v3 bottom bound included ~18 px of base reflection; the v4 bounds stop at the rim.
  - Rim bounds (left, top, right, bottom):
    - Physics WA0312: 341, 291, 1246, 1316
    - Chemistry WA0313: 340, 290, 1246, 1316
    - Maths WA0314: 339, 291, 1243, 1315
    - LR WA0315: 340, 292, 1252, 1316
    - English WA0317: 339, 291, 1246, 1315
    - College WA0318: 339, 291, 1259, 1314
    - Profile WA0319: 340, 291, 1248, 1316
    - Zoology WA0320: 340, 291, 1249, 1321
    - Botany WA0321: 339, 292, 1248, 1316
  - The crop shape is shared by all tiles: 900 × 1018, ~3 px inside every rim, centred on each slab. So the grid uses one cell aspect, 0.884, and every tile has the same outer size. The corner is 0.105 × width.
  - A future swap is one line in subjectArt.ts: the URL plus `slab(x, y)`.
  - Nothing is recoloured, redrawn or stretched.
- **Background:** regenerated in the same style and colour with roughly 0.1× the droplets, at the sides and corners only.
  - Measured droplet counts: light tall 196 → 13, light wide 153 → 12, dark tall 141 → 18, dark wide 165 → 17.
  - The centre stays clean: light rgb(236, 246, 253), dark rgb(5, 23, 48).
  - Files: 0.47 / 0.35 / 0.55 / 0.46 MB, about the same as before. The generator always returns its own fixed jpeg encoding, so they could not be made lighter; smaller files need a host, which is phase102 work.
  - The tall/wide swap with no flash is unchanged.
- **Layout and Soon badges:** unchanged (2×3 / 3×2 / 1×6). The Soon badges sit in the slab corner, clear of the small labels.
- **Checks** (`p103b_shots.mjs`): 20 Home shots plus the fold and rotate runs, 0 fails. That covers equal tile sizes, no overlap, a centred grid, the background covering the screen, and a clean re-lay.
- **Label readability at 360×800:**
  - **Size:** the printed labels are ~12 CSS px cap height, so they read.
  - **Contrast** (owner art, estimated over the label band):
    - Botany (green on pale green) and Zoology (blue on pale blue) are low, ~2.1–2.4 : 1.
    - LR's red LR is bold and large, so it reads.
    - The red labels are ~3.5–4.5 : 1.
  - No text overlay was added. Each tile's accessibility label carries the name.
- **First-open art weight** (tiles + bubbles + the first background, from the hosts): JEE 2.94 → 2.86 MB, NEET 2.78 → 2.62 MB. No regression.
- **Shots:** `shots/p103b_{jee,neet}_{light,dark}_{360x800,412x915,673x841,800x1280,1280x800}.jpg`, plus `p103b_fold_*` and `p103b_rotate*`.
