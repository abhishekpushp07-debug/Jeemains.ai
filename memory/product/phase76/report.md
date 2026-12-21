# Phase 76 report: premium glass key-fact faces (UI-only)

## v2: no duplication (follow-up; supersedes the v1 panel layout below)

### The rule: never the same text twice on one screen
- **Chapter Stories (and Stories → Open card).** The title is above the panel, so the panel never shows the term.
  - **Chip face:** the subject orb + a label from `spec.chip_kind`, then the chip as the hero in large glowing type.
    - Labels: `formula`/`symbol` → KEY FORMULA, `number` → KEY NUMBER, `contrast` (or a `noun` chip with "vs") → KEY CONTRAST, otherwise KEY IDEA.
  - **Gist face:** the orb + KEY IDEA, then the whole gist as a highlighted takeaway: a glowing subject bar, and Geist semibold 16–23 px, larger than the 15 px body.
- **Important deck** (title + gist below):
  - **Chip face:** the panel shows only the orb + label + chip hero.
  - **Gist face:** no panel. A slim glass subject strip (44 px: orb + subject name; the NCERT section is already in the meta row), and the title + gist take the hero room.
    - Hero sizes: title up to 30 px in 3 lines, gist up to 20 px, centred in the space left.
- **A chip that repeats the card's own typeset formula** (shown on the same screen on both surfaces): the slim strip, never a panel.
  - **How it is detected:** the formula SVG names its glyphs by code point, so its text is read back.
    - A number chip repeats it when every number in the chip appears in the formula.
    - Any other chip repeats it when at least half its letters and digits do. The test leans towards "repeats", since the formula is on screen either way.
  - **Live counts:** 681 of 918 chips repeat their formula. Of these, 629 are formula chips, 19 number chips and 33 symbol chips.
- **Exponents:**
  - Caret notation in a chip (`S = CA^Z`, `e^(-Eₐ/RT)`, `x^{2n}`) shows as a real superscript when the exponent is short: letters, digits and signs, at most 12 characters, no spaces. Braces or one pair of brackets are optional and are then dropped. Any other caret stays as written (e.g. `2^(n(A) × n(B))`).
  - Rendering: a raised smaller span on the web, an inline raised view on phones. The screen reader says "to the power".
  - A long formula with no spaces may break after = + − × / (never inside a name or number).
- **Ring slides:** unchanged (no figure in the payload, by design).

### Fit (`tools/gallery_check_v2.mjs` → `gallery_check_v2.json`)
- **Method:** all **3,374 live face specs** (918 chip, 2,456 gist; pulled 20 Dec), through the app's own fit code. Every fitted panel was then laid out in Chromium with the real Geist fonts and the superscripts.
- **Overflow** means any of: the block is taller than its room, a word sticks out, a word is broken mid-word, a superscript is torn from its base, or more lines than estimated.

| Surface | 340 wide: panel / strip / fallback / overflow | 430 wide: panel / strip / fallback / overflow |
|---|---|---|
| Chapter Stories, chip faces | 237 / 681 / **0** / **0** (hero 31–33 px) | 237 / 681 / **0** / **0** (42–44 px) |
| Chapter Stories, gist faces | 2,454 / 0 / **2** / **0** (takeaway 16–18 px) | 2,456 / 0 / **0** / **0** (16–23 px) |
| Important deck 390×844, chip faces | 237 / 681 / **0** / **0** | 237 / 681 / **0** / **0** |
| Important deck 390×844, gist faces | 0 / 2,456 / **0** / **0** | 0 / 2,456 / **0** / **0** |
| **Important deck, 640 tall**, chip faces | 237 / 681 / **0** / **0** (hero 16–31 px in a 172×114 box) | 237 / 681 / **0** / **0** |
| **Important deck, 640 tall**, gist faces | 0 / 2,456 / **0** / **0** | 0 / 2,456 / **0** / **0** |

- **Short phones: 0 fallbacks on 640-tall phones, down from 1,068 (31 %).**
- **Hero room on the deck** for strip cards (title + gist, fitted in the room the strip leaves):
  - **640 tall, 340 wide:** the gist now shows whole on 2,455 of 2,456 cards (was 2,421), and on 679 of 681 formula-chip cards (was 676). The rest goes to "More", never cut.
  - **844 tall:** a larger title on 2,418–2,455 of the gist cards.
- **The 2 remaining fallbacks** (Chapter Stories, 340 wide only): `wc-chem12-e-v3-011` and `wc-chem12-a-v3-074`.
  - Each gist has a long word that can't break (`Anode|Electrolyte||Electrolyte|Cathode`; long amine names), so it doesn't fit at 16 px, which is still larger than the body text.
  - They show the existing image, as before.

### Contrast (`tools/contrast.mjs` + `contrast.py`; worst rendered pixel behind each text, glow included)

| Text | Dark | Light |
|---|---|---|
| Chip hero | 7.97 | 7.05 |
| Superscript | 11.02 | 7.17 |
| Gist takeaway | 6.60 | 6.98 |
| Label | 5.39 | 8.00 |
| Strip label | 7.64 | 7.60 |

- Files: `contrast_v2_panel.json`, `contrast_v2_strip.json`.
- The hero glow was toned down (0.75 → 0.6 dark, 0.4 → 0.3 light) and Biology's light ink darkened (#2C5A05 → #224603), so the hero is at least 7:1 in both looks.

### Kept from v1 (re-checked on the v2 code)
- **No face images:**
  - Production web build, Chapter Stories SRFP, 30 taps: 0 face kit/*.webp requests in each of 3 runs, against 25 for the pre-76 image path.
  - Important deck: 0 kit requests in both looks (`deck_v2.json`).
  - Gallery: 0.
- **Frames:** production build, 390×844, 30 taps 250 ms apart, 3 runs: **0 dropped frames**, longest frame 17 ms. The place counter advanced on all 30 taps (30 distinct places) in every run (`perf_trace_v2.json`).
- **Taps** (`tap_v2.json`, production build):
  - A tap on the panel, and on the strip, advances the slide (pointerEvents none).
  - The star saves and does not advance.
  - Sheen: about 20 frames in the first second normally, 0 under Reduce Motion.
  - Screen reader label: "Biology, key idea: …" for a panel, "Biology" for a strip.
- **Important deck** (`deck_v2.json`): swipe right → 2/3 → 3/3, swipe left → 2/3, in both looks. The Power sheet still shows "Drawn by Wit Cards from the card · Figure credits".
- **Type-check and lint:** `tsc --noEmit` reports 0 errors. ESLint is clean on every v2-changed file: `src/keyfact/*`, `src/witcards/{CardFace,WitCardView,fit,data}`, `app/cards/important.tsx`, `app/face-lab.tsx` and `src/stories/SlideCard.tsx`. `ChapterViewer.tsx` and `stories/api.ts` were not touched in v2; their pre-existing findings are listed below.

### v2 screenshots (`shots/v2/`)
- **Before/after composites:** `before_after_{stories,important,important640}_{dark,light}.jpg`.
  - Three pairs each: a chip card that keeps its panel (Living World, "1.7-1.8 million"), a chip card repeating its typeset formula (SRFP, "25 μm ≤ d ≤ 50 μm"), and a gist card (SRFP, "Multifaceted value of flowers…").
  - "Before" is the v1 layout, captured with the v1 behaviour restored for the capture only (then restored to v2; `git diff` checked).
- **Gallery:** `gallery_24_no_title_{dark,light}.jpg`, 24 hero panels, 6 per subject, including caret chips shown with superscripts.
  - Some of these chips repeat their card's formula, so on real screens they would be strips. The gallery shows the panel layout for every kind.
  - Data issues visible in the gallery, which the backend is cleaning: "oplus =Q K₍₅₎", "x̄|".

### v2 files changed (frontend only; no backend, no new libraries)
- `src/keyfact/fit.ts`: hero layouts, `faceLabel`, `chipParts`/`chipSpoken`/`heroBreaks`, `repeatsFormula`, `chip_kind` read into the spec.
- `src/keyfact/KeyFactFace.tsx`: the hero panel (chip hero / gist takeaway), `ChipText` superscripts, `KeyFactStrip`, the `withTerm` option.
- `src/witcards/CardFace.tsx`: strip for gist faces and formula-repeating chips, `deckFigH`/`deckTextH`/`stripFace`, title lines from the fit.
- `src/witcards/fit.ts`: the `hero` sizes (title 28–30 in up to 3 lines, gist 19–20), only for strip cards.
- `app/cards/important.tsx`: the fit uses the room the strip leaves, with hero sizes for strip cards.
- `src/witcards/WitCardView.tsx`: Chapter Stories strip for formula-repeating chips.
- `app/face-lab.tsx` (dev only): `&strip=1`.

---

# v1 (first pass; kept for the record)

## Data check (no backend change needed)
- **Card API:** `GET /api/witcards/chapter/{id}` already returns `figure.family == "cardface"` and `figure.spec = {family, term, chip, gist, subject}`. Some specs also carry `chip_kind`. The app reads it as is; there was no backend change.
- **Stories rings:** `GET /api/stories/ring/{id}` sends **no `figure`** on any slide.
  - Checked across all 14 rings: 0 slides carry one. `features/stories/router.py` line 25 whitelists the slide fields.
  - So ring slides show no figure today. There is nothing to replace there.
  - `SlideCard` now draws a live face **only if** a slide carries `figure` (additive, optional). The proof shot uses a **MOCKED** ring payload.
  - If the owner wants faces on ring slides, the backend owner needs to add the card's `figure` (at least `family` + `spec` for cardface cards) to each slide in `/api/stories/ring/{id}`. That join is by `card_id`, in `features/stories/router.py` (and `check.py`'s allowed keys).
  - Note: on a ring slide the face repeats the slide's own title and text (term ≈ title, gist ≈ text). See `shots/ring_slide_face_MOCKED_payload.jpg`.
- **Where figures show today:**
  - Chapter Stories (`WitCardView bare`, i.e. Stories → Open card too) and the Important deck (`CardFace`).
  - The Power/Sources sheet shows only the credit line, not a preview.
  - Favourites, `/cards/[id]`, chapter lists and Rail show no stored figures, so there are no figure thumbnails.

## Built
- **`src/keyfact/KeyFactFace.tsx`:** the glass panel.
  - **Look:**
    - Dark smoked glass and light pearl glass. It follows the app's own look, even inside Chapter Stories, which pins a dark palette.
    - Tinted in the Home Liquid Glass families: Physics cyan, Chemistry emerald, Maths violet (the LiquidOrb tones). Biology has no Home orb, so it takes a leaf lime kept apart from Chemistry's emerald.
    - A soft upper gloss, a corner subject glow, a specular top line, a hairline rim, an inner glow and a soft drop shadow.
  - **Contents:** a static subject glyph orb + label, then the term (Geist 700), then either a glossy glass chip pill with a subject glow (only when `chip` is non-empty) or the whole gist.
  - **No blur view, no loop.** One sheen of 560 ms when the face first shows. In the deck it waits until the card is the top card. There is no sheen under Reduce Motion.
  - **Taps:** `pointerEvents="none"`, so the Phase 66/103 tap ownership is untouched.
  - **Accessibility:** `testID="keyfact-face"`. It is accessible with the label "term. chip-or-gist", and the term and gist/chip are real text. The subject label is hidden from screen readers.
- **`src/keyfact/fit.ts`:** a pure, synchronous fit, so there is no measuring pass and no flash.
  - **Measurement:** uses Geist's real advance widths (`widths.ts`, generated by `tools/widths.mjs`, 226 characters, rounded up). A glyph Geist lacks counts 15 % wider.
  - **Wrapping:** at spaces only. A word wider than its line never fits.
  - **Size steps:** term and gist/chip step down together to the floors (term 18 px, gist/chip 13 px). If the roomy layout fails at the floors, a compact layout is tried (smaller padding, a 16 px orb and a 9.5 px label).
  - **Fallback:** if nothing fits, `null`, and the caller shows the existing image.
  - **Runtime guard:** if the phone's layout is taller than the estimate, one more step is taken, then the image.
  - **`faceSpec()`:** a missing or malformed spec (no term, unknown subject, no chip and no gist) gives `null`, which means the existing image.
- **Wired in:**
  - **`WitCardView.tsx`:** new `FigurePlate`, the Chapter Stories plate. The face takes the plate's exact outer box: width `inner` × `(inner−20)·h/w + 22`.
  - **`CardFace.tsx`:** new `DeckFace` for the Important deck. The face takes the exact 3:2 box the contained image took inside the plate.
  - **`SlideCard.tsx`:** the optional ring face; `api.ts` gets an optional `Slide.figure`. `data.tsx` gets `CardFigure.family/spec`.
- **Prefetch:** `ChapterViewer.tsx` (next 3) and `important.tsx` (next 2) no longer prefetch images of faces.
- **Unchanged:** the credit ("Drawn by Wit Cards from the card · Figure credits" in the Power sheet), Sources, taps, swipes, counters, stars and saved state. Every non-face figure keeps the same code path.
- **`app/face-lab.tsx`:** a dev-only gallery route, behind the same `DEV_ROUTES` gate as `/design-lab`. It is used for the proof shots.

## Gallery check (`tools/gallery_check.mjs` → `gallery_check.json`)
- **Method:** the app's own `fit.ts` over **all 3,404 live face specs**, read through the app's API (a snapshot at 20 Dec 14:41; the figure lane keeps changing faces). Then every fitted face's text is laid out in Chromium with the real Geist fonts at the chosen sizes.
- **Counted as an overflow:**
  - the block is taller than its room;
  - a word sticks out of its line;
  - a word breaks between two letters/digits (a break after a hyphen, slash, dash or bracket is a normal line break);
  - more lines than estimated.
- **Malformed specs:** 0.

| Surface (face box) | 340 wide: fallbacks / overflows | 430 wide: fallbacks / overflows |
|---|---|---|
| Chapter Stories (276×193 / 366×253) | **0 / 0** | **0 / 0** |
| Important deck, 844 tall (276×184 / 366×244) | **0 / 0** | **0 / 0** |
| Important deck on a short 640-tall phone (262×174, height-limited) | 1,068 / 0 | 1,068 / 0 |
| Ring slide, not live: no figure in payload (244×163 / 334×223) | 465 / 0 | 0 / 0 |

- **Floors:** at 340, 371 Stories faces and 1,258 deck faces sit at a floor (term 18 or gist 13). At 430, 0 and 2.
- **Short phones:** on a 640-tall phone the deck's face box is height-limited at any width. 31 % of faces there show the old image (never cut).

## Contrast (`tools/contrast.mjs` + `contrast.py` → `contrast.json`)
- **Method:** each text's colour against the worst rendered panel pixel behind it (the text hidden, the 24-face gallery captured), both looks.

| Text | Dark | Light |
|---|---|---|
| Term | 7.22 | 7.16 |
| Gist | 9.11 | 6.38 |
| Chip | 5.10 | 6.93 |
| Label | 5.39 | 8.00 |

- All text is ≥ 4.5:1, and the term is ≥ 7:1 in both looks.

## Network (no face images fetched)
- **Chapter Stories, SRFP, 30 taps:** 0 face kit/*.webp requests after, against 23 before (dark). Light, 12 taps: 0 against 9.
  - Before = the same payload with `spec` stripped, which is exactly the pre-76 code path.
  - Other kit figures (tables and so on) are still fetched as before: 7 / 6.
- **Important deck:** 0 against 3.
- **Gallery page:** 0.
- **Production-build tap trace:** 0 against 25 in each run.

## Tap-through and performance (`tools/perf_trace.mjs` → `perf_trace.json`)
- **Setup:** web production build (`expo export`, served locally), 390×844, Chapter Stories SRFP, 30 taps 250 ms apart. All 30 slides were faces. Desktop Chromium with no CPU throttling.

| Run | Before: dropped frames / longest frame | After: dropped frames / longest frame |
|---|---|---|
| 1 | 3 / 67 ms | 0 / 17 ms |
| 2 | 0 / 17 ms | 0 / 17 ms |
| 3 | 0 / 17 ms | 0 / 17 ms |

- **The place counter advanced on all 30 taps in every run** (30 distinct places), before and after. On the dev preview (`tools/stories_trace.mjs`): 30/30 dark and 12/12 light, and no frame over 50 ms.
- **Tap on the face itself** advances the slide (`pointerEvents: none`). The star still saves and does not advance.
- **Important deck** (`tools/important_trace.mjs`): swipe right → 2/4 → 3/4, swipe left → 2/4, identical before and after, in both looks.

## Other checks (`tools/misc_checks.mjs` → `/tmp`)
- **Power sheet** on a face card: "Drawn by Wit Cards from the card · Figure credits".
- **Reduce Motion:** 0 sheen frames, against 36 frames (one sheen) normally.
- **Screen reader label:** "Multifaceted value of flowers in human society. Flowers are vital objects of …". The term and gist are text nodes (`keyfact-term`, `keyfact-gist`).
- **Stories ring (MOCKED figure) → Open card:** the face shows on the slide and on the opened Chapter Stories card. Without the mock, the ring slide shows no face, because the server sends none.

## Screenshots (`shots/`)
- `gallery_24_faces_dark.jpg`, `gallery_24_faces_light.jpg`: 6 per subject (3 chips, 1 median gist, 2 of the longest gists), at the 340-phone face width.
- `chapter_stories_srfp_dark.jpg`, `chapter_stories_srfp_light.jpg`
- `important_deck_face_dark.jpg`, `important_deck_face_light.jpg`
- `ring_slide_face_MOCKED_payload.jpg`, `ring_open_card_face.jpg`
- `before_after_same_card_stories.jpg` (before / after dark / after light, the same card and the same box), `before_after_same_card_important.jpg`
- `power_sheet_face_credit.jpg`

## Files changed (frontend only)
- **New:** `src/keyfact/KeyFactFace.tsx`, `src/keyfact/fit.ts`, `src/keyfact/widths.ts` (generated, 3.7 KB), `app/face-lab.tsx` (dev-only).
- **Modified:** `src/witcards/WitCardView.tsx`, `src/witcards/CardFace.tsx`, `src/witcards/data.tsx` (type only), `src/chapterstories/ChapterViewer.tsx` (prefetch filter + import), `app/cards/important.tsx` (prefetch filter + import), `src/stories/SlideCard.tsx`, `src/stories/api.ts` (type only).
- **Untouched:** backend, supervisor, content lanes and icons. No new libraries.

## Lint and type-check
- **`tsc --noEmit`:** 0 errors.
- **ESLint (project config):** 0 findings in every new or changed file except two pre-existing ones.
  - `ChapterViewer.tsx` has 10 `react-hooks/immutability` findings (9 errors, 1 warning). It has the same 10 at HEAD, none on changed lines.
  - `stories/api.ts` has 1 finding at HEAD line 186, not a changed line.

## Not verified
- Not run on a real phone, so the native gradient/boxShadow rendering and the native text shaping are unverified. The runtime guard covers a taller native layout by falling back to the image.
- The phases 63/66/73a/75 e2e suites were not run: no e2e tester in this session. Only the targeted checks above were run.
