# Phase 94b — Match game UI v1 (setup → play → results), still gated

Status: **built and verified** in the dev preview and in a production web export. The gate is unchanged: `__DEV__ && EXPO_PUBLIC_DEV_ROUTES==='1'` or the stored `match.enabled` flag. A production build cannot reach `/match`.

## What was built (only owned paths)
| File | Role |
|---|---|
| `src/match/state/gunzip.ts` | Small inflate for the gzip pack body (no new library). 116,763 B decoded and equal in 6 ms |
| `src/match/state/api.ts` | catalog · ETag pack cache (`If-None-Match` → 304 uses the cache) · `sessions/start` · `sessions/{id}/finish` · Authorization/X-Guest-Id headers · `chapter_ids` capability probe |
| `src/match/ui/game/useMatchGame.ts` | Game loop on the engine's **public** API only (`start`/`move`/`replay`/`encodeMoves`): deal from session config, swipe, trap/rescue/learned events, pause, quit (abandoned), finish → server replay, offline practice |
| `src/match/ui/game/GameBoard.tsx` | Production 5×5 board. Reuses lab `Board` pan ownership (board swipes never scroll the page) and `Tile`/`IceDrop` |
| `src/match/ui/game/Overlays.tsx` | HUD (score, 5 life droplets, level, moves, anchor fill), learned strip, peek, long-press full text, trap toast, rescue flash, pause/quit sheet, coach marks |
| `src/match/ui/game/Results.tsx` | Server-verified score, sets learned, lives, moves, level change, learned + not-finished lists, Play again / Back |
| `src/match/ui/game/PlayScreen.tsx`, `app/match/play.tsx` | Play route behind `MatchGate` |
| `src/match/ui/setup/MatchSetup.tsx`, `ChapterList.tsx` | Zero-set chapters show **Coming soon** and cannot be picked; content ceiling note; multi-chapter one-line notice |

Untouched: `src/match/engine/*`, `/app/backend/*` (`git diff` on `frontend/src/match/engine` and `backend/features/match` is empty), content lanes/factory, Home/Stories/Chapter Stories/Important/Rapid Fire/Rank/Colleges. The dev lab `/match-lab` still works (18 tiles, no page errors).

## Evidence (all in `phase94b/`)
| Check | Result | File |
|---|---|---|
| Board dark/light at 340/390/430 + tablet 820 | all render, board ready ≈1.7–1.9 s from cold page load | `shots/board_*.png`, `check_board.json` |
| Board width at 340 | uses the tile-fit gate geometry (screen − 2×4 px), so gated facts fit at ≥12 px | `board_light_340.png` |
| Full game → server replay | LOM L20, 711 moves, score 888, **server replay equal**; level 20 → 20 (out of lives with ≥50% sets → +0) | `check_finish_lom20.json`, `results_lom20_dark.png` |
| Level rule `+5/+3/0/−3`, clamp `1..ceiling` | all unit cases pass, including a clamp to ceiling 70 | node check of `levels.ts` `nextLevel` |
| Learned strip + peek (anchor, facts, why, source card) | pass | `learned_strip_*.png`, `learned_peek_*.png` |
| Trap toast (CB L60) | fact frosted; toast still showing at 2.45 s while 2 more swipes played (non-blocking) | `trap_toast_cb60.png`, `check_play_cb60.json` |
| Ice + thaw ring | pass | `ice_lom20.png`, `ice_cb60.png` |
| Stuck board → life lost + pairing flash | pass | `stuck_rescue_dark.png`, `check_rescue.json` |
| Pause/resume keeps board; quit → confirm → abandoned, level unchanged | pass | `check_misc.json` |
| Offline (sessions route blocked, pack cached) | "Practice" game, never submitted (only the aborted start was attempted) | `offline_practice_dark.png` |
| Coming soon / ceiling note | pass | `setup_coming_soon_dark.png`, `setup_ceiling_note_dark.png` |
| Coach marks (first game only, skippable, ≤20 s) | pass | `coach_marks_dark.png`, `check_coach.json` |
| **Prod perf**: 30 swipes on a real 20+ tile board, 3 runs | **0 dropped frames** each, longest frame 17 ms | `prod_checks.json`, `prod_perf_board_20plus.png` |
| Prod: tap Play → board ready (warm cache) | 815–822 ms | `prod_checks.json` |
| **Prod gate** | `/match` and `/match/play?...` both end on `/home`, no board | `prod_checks.json` |
| tsc / eslint | 0 / 0 | — |

**Bundle delta** (production web export, total JS): 4,429,303 − 4,406,848 = **22,455 B (≈22 KB)**, well under 80 KB. The baseline was the same tree with `play.tsx` pointed back to the 94a placeholder. `api.ts` + `gunzip.ts` (about 13 KB source) are in both builds because setup loads the catalog, so the real delta is about 22 KB plus a few KB.

## Notes and honest caveats
- In the perf runs the board was crowded (20–22 tiles), so some of the 30 swipes were no-ops ("bump"). The trace still covers 30 swipe gestures with their animations.
- Some content facts are long. At 340 px wide they fit only because the board now uses the full gate geometry. Long-press always shows the full text.
- `window.__matchAuto(n)` is a test seam that plays n logged engine moves, so a full game can reach the server replay quickly. It is exposed **only** when `DEV_ROUTES` is on (web). It is absent in production.
- An early race (session start sent before the guest id was ready → 401) is fixed. The game now waits for identity (3 s fallback), and stale starts are ignored.

## Engine / API changes requested (not implemented, per ownership)
1. **`chapter_ids` on `POST /api/match/v1/sessions/start`**: it is rejected today (`extra_forbidden`). The UI plays the first selected chapter and shows a one-line notice. `api.ts` reads `StartIn` from `/api/openapi.json` (cached), so multi-chapter switches on automatically when the backend accepts it.
2. Optional: a capability field in the catalog (e.g. `features: ["chapter_ids"]`) would avoid reading the OpenAPI schema.
3. Optional: content gate at 340 px. `tilefit.py` checks one geometry, so a few long facts are close to the edge on the smallest phones.

## Fixes v2 (review follow-up)
Same ownership: only `src/match/ui/*` changed (`Tile.tsx`, new `tileText.ts`, `game/Overlays.tsx`, `game/Results.tsx`, `game/useMatchGame.ts`). No engine, backend, `tilefit.ts` or library changes. The lab still works.

| # | Fix | Proof |
|---|---|---|
| 1 | **No mid-word hyphenation.** Cause: our own wrap (`tilefit.wrap`, hyphens on) cut words whenever whole words didn't fit at 12 px. New `ui/tileText.ts` breaks only at spaces, after an explicit `-`/`–`/`—` ("non-\|contact", "Action-\|reaction", "self-\|adjusting"), or at an authored soft hyphen (U+00AD). It steps 15→12 px per tile, measures against the tile's real inner width, and allows slightly tighter tracking at 12 px. Android `android_hyphenationFrequency="none"` + `textBreakStrategy="simple"`; web `hyphens:none; overflow-wrap:normal; word-break:normal; white-space:pre`. iOS never hyphenates on its own (no `hyphenationFactor` is set). | DOM audit of every tile line (`check_board_v2.json`): 0 auto-hyphens, 0 clipped/ellipsis, min 12 px at 340/390/430 dark+light. Shots `board_{dark,light}_{340,390,430}_v2.png` |
| 1b | A single word wider than the tile even at 12 px (e.g. "Paramagnetism", "Electrovalence") is kept whole at 12 px and condensed horizontally (≥0.72). It never splits or clips. Only on the 340 px board does it go under 12 px for that one tile: 7 of 332 strings, down to 10 px. 390/430: all ≥12 px. | `check_board_cb60_v2.json`, `board_dark_*_cb60_v2.png` |
| 2 | **mΩ² → mω².** Cause: a font bug, not a textTransform or uppercase style. The bundled `Geist-700.ttf` cmap maps U+03C9 (ω) to glyph `uni03A9` (Ω) (fontTools check; canvas check: Geist-700 ω draws identically to Ω, Geist-600 doesn't). Only bold anchors use Geist-700. Fix: on tiles, ω is drawn in the semibold face (no Greek there, so the system's correct ω is used); the string itself is untouched. | `omega_tile_v2.png` ("Fcf = mω² R"); `omega` check: ω span font = Geist-600 |
| 3 | **Quiet ice.** A translucent frosted droplet inset 10 % in the cell, low-alpha fill and edge (dark 7 %/24 %, light 20 %/55 %), with a thin 1.2 px thaw ring. It is lower in contrast than any content tile in both looks. | `ice_board_L60_{dark,light}_v2.png` |
| 4 | **Trap toast once.** Title line + the correction. "It belongs to …" is added only if the correction doesn't already name the right anchor (NFKC/case/punctuation-insensitive) or say "belongs". | `trap_toast_cb60_v2.png`: one correction line |
| 5 | **Results.** Play again = primary GlossyCTA; Back to chapters = secondary clear-glass button (new `GlassButton`). | `results_lom20_v2_{dark,light}.png` (server replay still equal) |
| 6 | **Coach marks.** Primary "Next" ("Got it" on the last card) + secondary text "Skip" (hidden on the last card). Tap anywhere also advances; still auto-advances 4×4.5 s. | `coach_marks_{dark,light}_v2.png`, `coach_marks_last_*_v2.png`; closes by itself ≈20 s after page open (18 s of cards) |
| 7 | **Anchors read as magnets.** Inner glow (3 px rim in the subject colour) + a thin white inner ring + a soft subject-colour halo, in dark and light. | every board shot |
| 8 | Content shown literally (e.g. `F_B`, `ψ_MO`); no UI rewriting. | — |
| + | The frost badge on round beads is centred ("frost 3" was clipped at the corner). | `trap_toast_cb60_v2.png` |

**Re-checks:** prod web 30-swipe trace on a real 20–23-tile board, 3 runs: **0 dropped frames**, longest frame 17 ms (`prod_checks_v2.json`, `prod_perf_board_20plus_v2.png`). Tap Play → board 815–825 ms. Prod gate: `/match` and `/match/play?…` → `/home`, no board. Bundle: 4,432,938 − 4,406,848 = **26.1 KB** total delta vs 94a. tsc 0, eslint 0.

**Content / engine requests from v2 (not implemented):**
1. Content gate (`backend/features/match/tilefit.py`) still allows hyphen cuts. It should require that every word fits the 340 px tile at 12 px **without** hyphenation, or that long words carry an authored soft hyphen (U+00AD) at a good break ("Para\u00ADmagnetism"), which the UI already honours. Today 7 strings fall under 12 px at 340 (Electrovalence, O₂ MO Configuration, Paramagnetism of O₂, Which one is paramagnetic?, n > 0 ⇒ Paramagnetic, …) and about 28 are condensed at 390.
2. Font asset: `assets/fonts/Geist-700.ttf` maps ω to Ω. It is outside my ownership (shared app asset); replacing it with an official Geist Bold build would fix it app-wide (other bold text with ω).

## v3: red & white droplet glass (+ app-wide Geist Bold fix)
Owned files changed: `src/match/ui/palette.ts` (new), `Tile.tsx`, `Board.tsx`, `tileText.ts`, `game/GameBoard.tsx`, `game/Overlays.tsx`, `game/PlayScreen.tsx`. The only exception, item B: `assets/fonts/Geist-700.ttf` + `Geist-OFL.txt`. No engine, backend or library changes. `/match-lab` still works (it shares the tile, so it is red & white too).

### A. Look
- **Anchors:** ruby water-droplet glass (`#C21D3D`, the theme `ruby` token / wordmark ruby). Glass fill is 70–72 % opaque in dark. In light it is 76–80 %, the only place transparency was lowered, to pass contrast. It has a soft specular top gradient, a 1 px inner rim, a ruby halo (shadow 9 px) and white text. The fill level rising k/n is a deeper ruby.
- **Facts:** white water-droplet glass, 68–76 % opaque, with the same highlight and rim plus a gentle droplet shadow. Ink is `#1A1B24` in both looks; in dark the glass stays white-frosted.
- **No subject tint** anywhere on the board or HUD.
- **Other states:**
  - Ice: a clear, colourless frost droplet (dark 6 % fill, light 22 %) with a thin thaw ring, quieter than any tile.
  - Frosted (trapped) fact: white glass + a cool frost veil + the "frost n" label.
  - Absorb: a ruby ripple. Completion: a bigger ruby + white n+1 droplet burst.
  - HUD: lives are ruby, a lost life is a hollow ruby ring. The fill pills are ruby.
- **Backdrop:** unchanged Home Liquid Glass. Red and white read clearly in both looks (shots).
- **Fixed while shooting the splash:** ghosts/splashes were built in an effect, so merging and completing tiles blinked out for one frame. They are now built in the same render (screencast frames: no blank frame).
- **Text v3:** content now carries soft hyphens (U+00AD). The fit keeps words whole at 15→12 px first. If that fails, it breaks at explicit hyphens, then keeps the word whole at 12 px lightly condensed (≥0.85). Only after that does it break at a soft hyphen. DOM audit at 340/390/430 dark+light (`check_board_v3.json`): 0 automatic hyphens, 0 clipped, min 12 px.

### Contrast (WCAG, measured on the rendered pixels; `tools/contrast.py`, `contrast_v3.json`)
Worst-case background pixel behind each tile's lines, conservative. 2 chapters, dark + light:

| | dark min / median | light min / median |
|---|---|---|
| Anchor, white text on ruby | **7.53** / 9.1 | **4.71** / 5.1–5.5 |
| Fact, ink on white | **8.46** / 8.6–8.9 | **15.12** / 15.6–15.8 |
| Frosted fact (computed: veil over white glass) | ≈10.7 | ≈14.3 |

All ≥ 4.5:1. Light anchors needed the denser glass (at 70 % they measured ≈3.9).

### Evidence
- **Shots `*_v3.png`:**
  - boards dark/light at 340/390/430; Chemical Bonding L60 boards at 340/390;
  - `ice_board_L60_{dark,light}`; `trap_toast_cb60` (frosted tile "frost 3" + toast, one correction line, the toast stays ≈3 s);
  - `completion_splash_{dark,light}` (mid-burst screencast frames); `results_lom20_v3_{dark,light}` (server replay equal).
- **Prod perf:** 30 swipes on a real 20–22-tile board, 3 runs: **0 dropped frames**, longest 17 ms (`prod_checks_v3.json`). Tap Play → board 818–822 ms. Prod gate: `/match` and `/match/play?…` → `/home`.
- **Bundle:** 4,434,258 − 4,406,848 = **27.4 KB** total vs 94a (+1.3 KB vs v2).
- tsc 0 · eslint 0.

### B. Geist Bold (app-wide)
- **Cause:** the bundled `Geist-700.ttf` was the official Geist Bold **v1.800**, whose cmap maps U+03C9 ω → glyph `uni03A9` (Ω). The bug is upstream, not ours.
- **Fix:** replaced it with the official Geist Bold from Vercel's latest release **v1.10.0** (`github.com/vercel/geist-font/releases/download/v1.10.0/geist-font-v1.10.0.zip` → `Geist/ttf/Geist-Bold.ttf`, sha256 `f911b908…`; font version 1.900). `Geist-OFL.txt` now holds that release's OFL text.
- **Nothing else changes:** same family "Geist", style Bold, weight 700, UPM 1000, identical advance widths and ascender/descender, same 728 glyphs. File name and font key `Geist-700` are unchanged.
- **Glyph check in the bold face (canvas, `font_after_v3.json`):** ω no longer draws as Ω, and no two of the listed characters draw the same:
  - Greek α β γ δ ε θ λ μ ν π ρ σ τ φ χ ψ ω Ω Δ Σ
  - the ⃗ arrow, → , super/subscript digits
  - ° ± × ÷ √ ∝ ≈ ≤ ≥ ∞
- **Fallback, as before:** Geist itself has no Greek lowercase except μ, λ and π, and no Δ, Σ, combining ⃗ or ∝, so those fall back to the system font, as they already did.
- **Before/after:**
  - Wit Card "Angular Speed Ω" → "Angular Speed ω" (`font_{before,after}_card_{light,dark}_v3.png`). The pixel diff is confined to that one glyph's box (≈30×33 px).
  - Home: no change beyond the animated backdrop (≤136 px differ).
- **Tile ω workaround** (drawing ω in the semibold face) removed: no longer needed.

### Requests (not implemented)
- Content: a few long chemistry words still need two soft-hyphen breaks on the 340 board ("μ com-|pari-|son:"). Shorter wording would read better.

## v4: colourful droplets (supersedes v3's red/white tiles)
Owned files only: `src/match/ui/colours.ts` (new: 9 hues + the colour book), `Symbol.tsx` (new: SVG symbols, never emoji), `Tile.tsx`, `tileText.ts`, `game/GameBoard.tsx`, `game/Overlays.tsx`, `game/PlayScreen.tsx`, `palette.ts`. No engine, backend or library changes (react-native-svg was already in the app). `/match-lab` still renders (30 tiles, no errors).

### Look (owner reference: board only)
- **Tiles:** glossy candy droplets with a body gradient (hi → mid → deep lo), a top sheen, a white glint and an inner rim. Anchors get a glow in their hue; facts a drop shadow. No blur.
- **Text:** white bold with a dark text-shadow outline. Gold, lime and silver use dark ink instead (rule 7).
- **Symbols:** top-left, drawn in SVG.
- **Board:** deep teal/navy glass in dark (light: a pale teal tint) inside our Liquid Glass frame. HUD kept.
- **Shapes (rule 1):**
  - Facts are squircles (r = 0.26 w).
  - Anchors are circle-ish capsules (r = h/2). A true circle can't hold 4 lines at 12 px in our 1 : 1.5 cells.
  - On narrow boards (tile < 66 px, i.e. 340–360 px phones) a capsule pushed 4 anchors under 12 px. There, anchors become a round squircle (r = 0.42 w) with a brighter "magnet" rim. Result: 0 anchors under 12 px at 340.
  - Ice is unchanged: clear, colourless, quiet.
- **Colour rules (2–4), `colours.ts`:**
  - Anchors get the lowest free hue, in deal order (`Session.started`), stable for the game.
  - L1–20: a fact wears its set's hue + symbol.
  - L21+: a fact wears a hue that no anchor on the board holds, with no symbol. If an anchor arrives in a fact's hue, that fact is re-tinted with a soft 250 ms fade.
  - A one-line coach tip shows once at L21+: "From level 21, colours are just for fun — match by meaning" (`match.coach.decor.v1`, tap or 6 s).
- **Colour audit (`check_hues_v4.json`, dev hook on real games):**

  | | L15 (70 boards) | L45 + L60 (200 + 200 boards) |
  |---|---|---|
  | anchor hue clashes | 0 | 0 |
  | hint mismatches (fact ≠ its anchor) | 0 | — |
  | decor fact sharing a hue with an on-board anchor | — | 0 |
  | decor fact symbols | — | 0 |

  Re-tinting checked in a unit case: fact hue 2 → 4 when an anchor took 2.
- **Rule 5:**
  - Frosted facts get a frost band over the symbol row (it ends at 17 % height, never under text), a frosty 2 px rim and "frost n".
  - Merge/absorb gives a ripple in the anchor's hue. Completion gives a burst of the anchor's hue + white.
- **Rule 6:** lives are glossy ruby droplets with a glint; a lost one is hollow. Anchor fill pills are tinted with each anchor's hue and symbol.

### Contrast (WCAG, measured on rendered pixels, worst background pixel behind each tile's lines; `tools/contrast.py`, `contrast_v4.json`; 16 boards: 2 chapters × L15/L45/L60 × dark/light)
| hue (ink) | dark min | light min | body mid / lo (computed) |
|---|---|---|---|
| teal ★ (white) | 4.92 | 5.26 | 4.79 / 8.2 |
| gold ● (dark) | 6.72 | 6.80 | 9.58 / 6.06 |
| red ♥ (white) | 5.36 | 5.36 | 5.35 / 9.0 |
| blue ▲ (white) | 6.88 | 6.90 | 6.57 / 11.3 |
| green ■ (white) | 5.02 | 5.09 | 4.77 / 8.37 |
| magenta ◆ (white) | 5.72 | 5.66 | 5.66 / 9.63 |
| purple ✿ (white) | 7.28 | 6.76 | 6.67 / 11.31 |
| lime ☀ (dark) | 6.34 | 6.67 | 9.35 / 5.36 |
| silver ✚ (dark) | 7.19 | 7.11 | 9.86 / 6.21 |

All ≥ 4.5 : 1. The bodies are opaque candy, so the result is the same in both looks. Frosted tiles keep their body contrast because the frost band ends above the text.

### Also fixed (iteration_117)
- **(a) Soft hyphens:** U+00AD is now ignored. The fit tries, in order:
  1. whole words 15 → 12 px;
  2. explicit-hyphen breaks;
  3. whole words at 12 px condensed ≥ 0.72;
  4. only then soft-hyphen breaks.

  "Inextensible string" now sits whole at 340 (12 px × 0.83); it used to break "Inex-/tensi-/ble". Board audits (`check_board_v4_L15/L45.json`): 0 automatic hyphens, 0 clipped, min 12 px at 340/390/430. One authored break remains ("Electro-|valence" at 340, which needs 0.65 condense).
- **(b) Peek source line:** while the card title loads, a quiet bar of the caption's height shows instead of "From your Wit Cards" (`peek_source_pending_v4.png`). Checked with the request held 2.5 s: placeholder at open, then "From the card: …". "From your Wit Cards" shows only if the request fails.
- **(c) `__matchAuto` respects pause and coach marks:** paused, 10 calls → 0 moves; resumed → 10 moves. It is also stripped from production builds (`if (!__DEV__) return`).
- **Fixed while building v4:** a stray whitespace text node in the board card ("Unexpected text node" error toast).

### Evidence
- **Shots `*_v4*`:**
  - `board_{dark,light}_{340,390,430}_v4_{L15,L45}`; `ice_board_L60_{dark,light}_v4`;
  - `trap_toast_cb60_v4` (frosted tile + toast, toast ≈ 3–4 s); `completion_burst_{dark,light}_v4` (screencast frames mid-burst);
  - `results_lom15_v4_dark` / `results_lom45_v4_light` (server replay equal).
- **Prod perf** (`prod_checks_v4.json`): 30 swipes on a 20-tile board, 3 runs: **0 dropped frames**, longest 17 ms. Tap Play → board 821–830 ms. Gate: `/match` and `/match/play?…` → `/home`.
- **Bundle:** 4,439,178 B total JS = **+4,920 B vs v3** (≤ 5 KB). +32.3 KB vs 94a. To get under budget: one path per symbol, a compact hue table, dropping the old-body cross-fade (now an opacity dip) and the bottom-depth gradient, and stripping the dev seams.
- tsc 0 · eslint 0.

### Notes
- The independent testing agent is not available in this builder's toolset. The checks above are scripted Playwright/DOM runs, not the independent test. The orchestrator should run the testing agent on (a), (b) and (c) before marking them fixed.

## v4.1 polish
Owned files only: `Board.tsx` (`cellRatio`), `Tile.tsx`, `tileText.ts`, new `Vec.tsx`, `palette.ts` (ice), `game/useMatchGame.ts` (dev `forceTrap`), `game/PlayScreen.tsx`, `game/Overlays.tsx` (HUD pills), `MatchLab.tsx` (dev button). No engine, backend or library changes. The engine's `findTrap` and `decodeMoves` are used as given.

1. **Proportions.**
   - Cells are now **1 : 1.15** (was 1 : 1.5).
   - On narrow boards (tile < 66 px, ~340–360 px phones) they are **1 : 1.25**, the least that holds 4 lines at 12 px.
   - The board is near-square: ≈ 390 × 432 px at 390, was ≈ 390 × 540.
   - Tile chrome is tighter (symbol row 10 px, 17 px total) and leading is 1.18.
   - Facts: squircles (r = 0.26 w). Anchors: near-circles (r = 0.46 of the short side), with text kept 3 px off the curve unless that would cost the 12 px floor.
   - Full-content check (`fit5`, 316 strings, both chapters): **0 tiles under 12 px at 340 / 360 / 390 / 430**.
   - Board DOM audits (`check_board_v41_L15/L45.json`): min 12 px, 0 automatic hyphens, 0 clipped, dark+light × 340/390/430.
2. **Ice:** a small frosted crystal (a rounded square turned 45°, its diagonal ≈ 70 % of the cell, centred), with an icy-white diagonal sheen and a tiny thaw number. The cell around it shows the board, and empty cells are plain board glass (`ice_board_L60_{dark,light}_v41`).
3. **Vector arrows (U+20D7):** Geist has no U+20D7, so the fallback font drew the mark alone as a tilde-like smudge on bold.
   - New `VecText` keeps the content string and draws each "letter + U+20D7" as the letter with a small "→" absolutely centred above it. It is used on tiles and HUD pills. The width table counts U+20D7 as 0.
   - Checked on real tiles (`check_vec_v41.json`, `vec_tiles_v41.png`): F⃗ = dp⃗/dt, a⃗frame, MV⃗ + mv⃗ = 0, P⃗total, Σ mᵢv⃗ᵢ, m a⃗stone = −M a⃗Earth. Every arrow is present and centred over its letter (±2.5 px).
   - **"System p: Vector sum":** the content string itself has no U+20D7 ("System p: Vector sum"), so the tile shows it literally. This is a content fix for the backend builder.
4. **Dev "Force trap"** (`match-dev-force-trap`):
   - **Where:** in the play screen (`__DEV__ && DEV_ROUTES`) and in the lab (`__DEV__`). The lab button opens `/match/play?…&level=60&forceTrap=1`.
   - **How:** `forceTrap()` runs the engine's `findTrap` (L60) on this pack. It starts `t.log.config` as an unscored practice game, applies `decodeMoves(t.log.moves)` up to the move before the trap, then plays the trap move through the normal swipe path.
   - **Result:**
     - Chemical Bonding: toast in 8 ms, frosted tile shown. A real swipe right after moved the board (26 → 27) while the toast was still up.
     - Laws of Motion has no trap → the button reads "No trap in this pack".
     - From the lab: toast shown.
     - `check_force_trap_v41.json`, `trap_toast_forced_cb_v41.png`.
   - **Production:** neither the button nor the engine dev helper ships. `if (__DEV__) {…}` is a block, so Metro folds it away. The prod JS has no `match-dev-force-trap`, "Force trap" or `findTrap` (`maxSeeds`).
5. **Shots `_v41`:**
   - `board_{dark,light}_{340,390,430}_v41_{L15,L45}`, `ice_board_L60_{dark,light}_v41`;
   - `trap_toast_forced_cb_v41`, `completion_burst_{dark,light}_v41`, `vec_tiles_v41`.

**Perf (prod web, L45, decor colours):** 30 swipes on a 20–21-tile board, 3 runs: **0 dropped frames**, longest 17 ms (`prod_checks_v41.json`). Tap Play → board 822 ms. Gate: `/match` and `/match/play?…` → `/home`.
**Bundle:** 4,440,744 B = **+1,566 B vs v4** (+6.5 KB vs v3, +33.9 KB vs 94a).
**Contrast:** hue bodies and inks are unchanged from v4 (table above, all ≥ 4.5 : 1).
**Checks:** tsc 0 · eslint 0.
**Not done here:** the independent testing agent is not in this builder's toolset; the orchestrator must run it for items 1–4.

## v4.2 squares & circles
Owner: "square and circle > capsule" (ref `phase94b/ref/owner_ref_colourful.webp`). Owned files only: `Board.tsx` (square `cellXY`), `game/GameBoard.tsx` (`boardSize = w`), `Tile.tsx`, `tileText.ts`, `Vec.tsx`, `MatchLab.tsx` (square lab board). No engine, backend or library changes.

1. **Cells exactly 1 : 1** at every width. The 5×5 board is square: 332×332 at 340, 382×382 at 390, 422×422 at 430, 520×520 on a tablet (820). The DOM audit found 0 tiles with w ≠ h (`check_board_v42_L15/L45.json`, `shapes.aspect = []`).
2. **Facts are rounded squares**, r = 0.20 of the side (the DOM radius is 0.20 in every audit).
   - The symbol sits top-left (L1–20) and the frost countdown dot top-right.
   - The text fit is now shape-aware (`tileText.fitTileText(text, shape)`). Every line gets its own width: the rounded corner and any corner mark beside that line, measured at the line's ink band. Up to 4 lines, centred, with the block either centred or tucked under the marks.
   - If the corner symbol would cost the 12 px floor, the symbol moves inline before the line with the most room. At 340 that happens to 40 of 2,548 facts, at 360 to 8, at 390 to 1. The last step (no symbol, the colour still hints) was never needed.
3. **Anchors are perfect circles** (r = side / 2; DOM radius 0.50) with the same gloss: a top sheen, a highlight crescent on the top-left rim, the bright rim, depth from the body gradient, the hue glow and the liquid level.
   - A small cap row at the top holds the symbol and the k/n count.
   - Up to 3 lines at ≥ 12 px sit inside the circle: each line's width is the chord at its ink band minus the rim.
   - A vector arrow on line 1 is kept clear of the cap row.
   - **Misfits:** an anchor that can't fit a circle at ≥ 12 px renders as a rounded square with its symbol in a circular ring badge, plus the brighter rim and glow, so it still reads as a magnet. Its k/n count shows in a free right-hand corner, and if there is no free corner only in the HUD pill and the screen-reader label.
   - Misfits are decided per device width. Content-wide (31 chapters, 1,085 anchors):

     | Width | Circles | Squares |
     |---|---|---|
     | 340 | 891 | **194** |
     | 360 | 985 | 100 |
     | 390 | 1,044 | 41 |
     | 430 | 1,072 | 13 |
     | 820 (tablet) | 1,085 | 0 |

   - **`phase94b/anchor_circle_misfits.json`** lists the 194 misfits at 340. Each entry has `set_id`, `chapter_id`, `text`, the best circle fit, the square fit and the widths where the circle does fit. It also records the geometry for the backend circle-fit gate.
   - Generator: `tools/circle_misfits.ts`. It uses the same `tileText.ts` as the app.
   - Laws of Motion has 8 misfits: e.g. `md-wc-phy11-lom-v3-044` "m a⃗stone = −M a⃗Earth", `mq-fab643dc-43e3-` "Static friction is a __ force.".
4. **Kept unchanged:** symbols, the 9-hue palette, the L ≤ 20 hint / L ≥ 21 decor rule, the ice crystal, vector arrows, the trap frost (its band now ends where the text starts), bursts and the HUD.
   - Fixed: the HUD pills lost the spaces next to a vector part ("0/2I⃗= Δp⃗"); `VecText` now keeps them.
5. **Space:** the board is shorter, and the HUD and learned strip are unchanged. Nothing clips at 340/390/430/820 in dark or light (`clipped: []`, 0 lines outside their tile's circle or rounded square).
6. **Text recheck, content-wide** (2,548 facts with and without a symbol, plus frozen facts, plus 1,085 anchors):
   - **0 tiles under 12 px at 360, 390, 430 and 820.**
   - **At 340, 1 anchor is under 12 px:** "B = (μ₀/(4π))(2m/r³)" (Magnetism and Matter, 10 px). Its second "word" has no break point, so it is a content-gate gap; it is in the misfit list with `ok_12px: false`. Five square misfits needed semibold to hold 12 px.
   - **Board audits:** min 12 px, 0 automatic hyphens. One authored soft-hyphen break ("Electro-" at 340 light) is allowed by the rule.
   - **New:** "−" (U+2212) now breaks a too-long word like the other dashes, before any soft hyphen. "Elec­tron−Proton force" → "Electron− / Proton / force" at 340, 390 and 430.

### Evidence
- **Shots `*_v42*`:**
  - `board_{dark,light}_{340,390,430,820}_v42_{L15,L45}`;
  - `ice_board_L60_{dark,light}_v42`;
  - `completion_burst_{dark,light}_v42` (screencast frames mid-burst);
  - `trap_toast_forced_cb_v42`: frosted square plus its frost dot; the toast stays up through a real swipe (26 → 27);
  - `vec_tiles_v42`: arrows clear the cap row; Σ F⃗ext now seen on a board.
- **Prod perf** (`prod_checks_v42.json`): L45, 30 swipes on a 20–23 tile board, 3 runs: **0 dropped frames**, longest 17 ms. Tap Play → board 820–823 ms. Gate: `/match` and `/match/play?…` → `/home`. The prod JS has no Force trap, `findTrap` or `__matchAuto`.
- **Bundle:** 4,445,568 B = **+4,824 B vs v4.1** (the shape-aware fit and the anchor fallbacks).
- **Checks:** tsc 0 · eslint 0. Match lab renders (square board, no errors).
- **Not done here:** the independent testing agent is not in this builder's toolset. The orchestrator must run it on items 1–6.
