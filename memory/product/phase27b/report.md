# Phase 27b: Dark = Deep Maroon only, Home speed back to baseline, motion kit 2 — report

Scope held: only Wit Cards-theme screens changed. Rapid Fire (`src/jl`, `app/rapid`), the Rank tab and the backend were not touched, and neither was the light Home at rest, which stays pixel-identical. I made no git writes and used no Universal Key.

## Part A: Deep Maroon only and speed
| Req | Change | Files |
|---|---|---|
| REQ-700 | Dark is **Deep Maroon only**. The Navy and Graphite palettes and the `Depth` machinery are deleted. The Maroon values are unchanged from Phase 26. | `src/theme.ts` |
| REQ-701 | The depth picker is gone (`src/prefs/DepthPicker.tsx` deleted), so Me → Look is **System / Light / Dark**. The old `witcards.depth` value is no longer read and is cleared quietly. Any saved "navy" or "graphite" opens straight in Maroon, from the first frame. | `src/prefs/PrefsProvider.tsx`, `app/me.tsx` |
| REQ-703 | Home's first paint got cheaper in three ways. The folders and the crisp-text fix are both kept. | `src/explore/ExploreGrid.tsx`, `src/glass/Glass.tsx`, `src/home/Reveal.tsx` |

The three Home savings:
1. **Folder cards mount after first paint.** Dark mounts them on idle (`requestIdleCallback`), one tile every ~80 ms. Light, which shows no cards at rest, mounts them on the first press. Only a small slot re-renders, never the tile.
2. **Glass rim needs no layout pass.** It is drawn at 100 % of a half-pixel-inset box, with the stroke spilling out by that half pixel. That is the same picture as before, but each glass card skips its layout measurement and second render, on native too.
3. **The three big Rank cards mount one frame after first paint.** This applies only while they are still invisible (motion on: they fade in on scroll anyway). Under Reduce Motion / Smooth Mode they render at once as before.

## Part B: motion kit 2
Everything is in the existing kit or new kit pieces in `src/kit/motion2.tsx`, with nothing duplicated:
- `useMoves()` returns false under Reduce Motion or Smooth Mode, and every piece then shows its still end state.
- All motion is transform and opacity only, on the UI thread.
- Glows sit on their own empty layers, and no text glows in light.

| Effect (REQ-710) | Where | How |
|---|---|---|
| Gliding segmented pill | Subject Class 11/12, Me Look / Exam, sign-in/up switch | The existing lens slide, plus a small squash-pop (scaleX/scaleY) folded into the same animated style. |
| Continue arrow chip | Sign-in button, chapter "Start Wit Cards" | `PrimaryButton arrow`: a round chip at the end that slides out 6 px on press and springs back. |
| One glow CTA per screen | Sign-in/up submit, chapter "Start Wit Cards" | `PrimaryButton glow`: a soft glow layer under the button, mounted on the first press, breathing up while pressed. |
| PIN glow + checking sweep | Sign-in PIN, change-PIN current PIN | The active box's glow breathes on its own layer, mounted only on the active box. `checking` sweeps a light underline under the boxes while the PIN is checked; it is absolutely placed, so layout doesn't change. |
| Filter chips | Deck subtopic chips | The selected chip's outline snaps around it (scale + opacity) on its own layer, mounted only on the chosen chip. |
| Chapter progress rings | Subject chapter rows that have cards | `ProgressRing`: seen / total from the seen marks and the chapter's cached cards. It eases in with rotation + opacity, and reads 0 until the deck has been opened on this phone. |
| Deck-open fan | Chapter → Start → deck | `DeckRise`: the deck rises from the bottom with an elastic settle. `DeckFan`: two ghost cards fan up behind it and settle, mounted one frame after the deck's first paint. |
| Account-ready morph + confetti | Create account | "Create account" → "Creating…" → a button-coloured face settles in with "Account ready ✓", plus 14 slim vector pieces (≤ 0.9 s, nothing under still motion). Then the screen moves on after 0.95 s. |
| Toggles | — | The kit's `GlossyToggle` now animates only transform and opacity (the tint fades in on its own layer). **No Wit Cards screen has a switch today** (Me has none), so nothing new is on screen. |
| Search field | — | No Wit Cards screen has a search field. `GlassSearch` is unchanged. |
| Sliding sheets with ticking rows | — | No Wit Cards screen has a bottom sheet: the exam picker is the full Choose screen, and Look / Exam are segmented controls. The kit has `TickIcon` ready for when one exists. |

Not built: n2's 3D card stack and WebGL backgrounds (REQ-715).

## Measurements
**How first content was timed.** Production web export at 4× CPU, against the Phase 25 export, the original "249 ms" baseline, served next to it.
- **"Paint"** is the frame after the screen's first content node is inserted, read in the page with `performance.now()`. **"Seen"** is the older Playwright detection time.
- Each round alternates the two builds load by load and rotates their order every load (30 loads each, median). There were 2 full rounds per screen × look.
- **Noise:** run to run it is about ±2–3 %, so single runs at the 1 % level are not meaningful.

### Q-200 Speed (Must ≤ +1 %, Plan ≤ 0 %): paint Δ vs Phase 25, 2 rounds, mean
| Screen | Light | Maroon |
|---|---|---|
| **Home** | −2.9 / −5.8 → **−4.3 %** | −3.7 / −2.6 → **−3.2 %** |
| Subject deck | −2.7 / +0.9 → **−0.9 %** | +5.0 / −3.4 → **+0.8 %** |
| Me | +1.7 / −1.6 → **0.0 %** | +1.1 / +1.2 → **+1.2 %** |
| Sign-in | +1.3 / +1.7 → **+1.5 %** | +1.1 / +0.9 → **+1.0 %** |

- **Home** is now clearly below the Phase 25 baseline (it was +8 % in Phase 26). At 1× CPU, paint is 94.5 vs 98 ms (light) and 95.5 vs 97 ms (dark); seen is 174 vs 185 and 172.5 vs 175.5 ms. All are below the "249 / 270 ms" era numbers.
- **Me and sign-in sit at about +1 %.**
  - Against the Phase 27 build they come out at Me **−5 %** (the depth picker is gone) and sign-in **+1.3 %**.
  - I tried to attribute the sign-in residual and could not pin it on any one effect. Removing the sign-in arrow chip, rendering the plain button, and dropping the PIN face layer all moved it by less than the noise.
  - The rest is the app-wide cost of the bigger bundle from the Phase 26/27 work, which every screen pays.
  - **Me (Maroon, +1.2 %) and sign-in (light, +1.5 %) are not proven inside Must.** They are within the measurement noise.

### Q-201 Smoothness: frames > 50 ms during each effect (4× CPU, 3 runs, light | Maroon)
| Effect | Now | Phase 27 build (same harness) |
|---|---|---|
| Home scroll | 0,0,0 \| 0,0,0 | — |
| Folder press (4 tiles) | 0,0,0 \| 0,0,0 | — |
| Deck-open fan | 0,0,0 \| 0,0,0 | — |
| PIN checking sweep | 0,0,0 \| 0,0,0 | 0,0,0 |
| Account-ready morph + confetti | 0,0,0 \| 0,0,0 | — |
| Segmented glide (subject class switch, 4 taps) | 3,4,4 \| 2,2,2 | 3,3,4 |
| Filter chips (3 taps) | 2,2,2 \| 2,2,2 | 1,2,2 |

- The segmented and chip frames come from the list re-rendering on each tap, not from the effects; the Phase 27 build shows the same.
- The owner's 1 % rule (REQ-714) found two costs, which I fixed or tested:
  1. **Rim moved into the mount frame.** The new layout-free rim put its SVG into each card's mount frame and added a long frame on the class switch. **Fix:** the rim now joins one frame after mount, as the old measured rim did. The segmented glide went from 4,4,4 to 2,2,2 (light), level with Phase 27.
  2. **Ring and chip outline.** Each now joins one frame after the list commits. Neither the segmented pop nor the rings changed the count when switched off (tested), so both stay.

### Q-202 Old saved depth: **0 flashes**
- With `witcards.depth` saved as navy, graphite or maroon and Look = Dark, every one of 90 frames from the first paint is Maroon `rgb(44,12,24)`. The old key is cleared.
- Me shows no depth row; Look offers System / Dark / Light (the order is unchanged).

### Q-203 Still motion: **0 effects moving**
Under Reduce Motion:
- The deck sits at its final place from the first frame (top 122 px, both reads).
- The account-ready face is at opacity 1 immediately, with no confetti.
- The rings draw without easing.
- The PIN sweep is a static bar.
- The folders stay still (Phase 26 behaviour).

Smooth Mode uses the same `useMoves()` gate.

### Q-204 Light clarity: **0**
- 68 renders (in-scope screens × light + Maroon × 390 + 340), 868 text nodes.
- 0 contrast fails, 0 light text halos, 0 light text boxes with a shadow on the text layer (`contrast_scan.txt`).

### Q-205 Isolation: **0**
- **Light Home at rest:** identical to Phase 26. The only differences are the time-of-day greeting and a few pixels in the bottom stories, which is data.
- **Rank** shell and world card, light + dark: **0.00 %** against Phase 27, apart from the slider glint.
- **Rapid Fire lobby:** 0.6 % in its animated rays and countdown only, the same as in Phase 27. The vault is unchanged.
- **Browser checks:** the 4 Rank checks, `rf-start-sprint-lom`, `p26-light-clarity` and `p27-rank-fixed-look-tiles` pass. `p26-deck-folders` passes after one update: it now waits for the folder cards, which join just after first paint.
  - `p26-depth-picker-switch` and `p26-depth-screens-layout-340` fail by design, because the picker was removed (REQ-701), and should be retired.
  - `themes-system-and-look` and `p19-looks-layout-340` fail the same way on the Phase 27 build in my harness, so those failures are not new.
- **Backend suite** run alone: **270 passed** (11 m 28 s). No backend file was changed.

### Q-206 Layout: **0**
- No cut or off-edge text in the 72 after-shots (in-scope screens × light / Maroon × 390 / 340), automated.
- One intended shift: the deck's subtopic chip row now holds its full 56 pt. The deck was squeezing it by 2.4 pt, so the first card sits 4–5 px lower.

## Shots: `shots/`
- `before/`: Phase 26 final, light + Maroon, 390.
- `after/<screen>_{390,340}_{light,dark}.jpg`: 72 shots.
- `iso/`: Rank, Rapid Fire and vault after.
- `rec/<effect>_{light,dark}.webm`: short recordings of segmented, continue (arrow chip + glow), deckfan, chips, ring, pin (glow + checking sweep), ready (morph + confetti) and folder (press fan).

## Phase 27b follow-up (root: close Q-201, Look order)
- **Subject class switch:**
  - Chapter rows are `React.memo` with plain props (fav and done passed as values; the row opens its own chapter), and the block list is a `useMemo`.
  - A switch mounts the first 6 rows in the tap frame and the rest on the next frame.
  - The page body stays the plain scroll Page owns. A FlatList nested inside it would not window, and the 14–15 rows are short.
- **Deck filter chips:**
  - Chips are memoised. The chip lights up in the tap frame and the deck swaps its cards on the next frame.
  - The deck FlatList stays windowed (`windowSize` 3) and now starts with 1 card (`initialNumToRender` 1).
- **Q-201 now** (production export, 4×, frames > 50 ms, two passes of 3 runs, light | Maroon):
  - Segmented: 0,1,0 · 0,0,0 | 1,0,0 · 0,0,0.
  - Chips: 1,1,1 · 0,0,1 | 0,1,1 · 0,1,0.
  - Every run is in 0–1. Before: segmented 3–4, chips 2.
- **Function check** (export):
  - Class 11 shows 14 rows; Class 12 shows 15 rows by the next frame, with 0 Class 11 rows left.
  - A row opens its chapter. The chip filter gives `1 / 1`, and All goes back to `2 / 10`.
- **Me → Look:** now **System / Light / Dark**.
