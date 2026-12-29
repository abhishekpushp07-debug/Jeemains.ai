# Phase 133a evidence: web speed without the APK (root chose option B)

**What ships: no app change.** Every piece was measured against HEAD in the same hour, and each one made at least one Must
worse, so all were dropped as root ruled ("ship only the pieces that are neutral or better"). The frontend is byte-identical to
HEAD (`git diff HEAD -- frontend` is empty), `app.json` included. This phase ships the meters, the evidence and the plan entry.
The dropped code is kept in `phase133a/dropped/` for P133b / P133c.

## Pieces measured
| Piece | Result | Shipped? |
|---|---|---|
| Granular chunking (`experiments.chunking.mode = "granular"`) + web root shims (`_layout.web.tsx`, `roots.web.tsx`, `account/ui.web.tsx`) + idle route prefetch | JS before Home 699 → 509 KB br, but Speed Score 75 → 72 and 4 screens slower (table below) | No. Recorded as deferred option C, P133c in `plan_v2_rank_first.md` |
| Shims + prefetch without granular (build "B") | No byte gain (gesture-handler and keyboard-controller stay in the legacy `__common` chunk); Speed Score 75 vs 76, S6 195 → 240 | No |
| Lighter glass, web only (build "B2") | Tap → paint faster or within 1 % on every screen, pixels unchanged, **but** worst scroll FPS (S5) 56.0–57.7 → 54.1–55.4 in both same-hour pairs, so Speed Score 76 → 75 | No. P133b re-tries it on the APK with a per-primitive split (GlassCard / LiquidMaterial / GlossOverlay) to find which merge costs scroll FPS |

## Lighter glass (web) - measured, not shipped
- **What it does:** several stacked full-size gradient views become one view with CSS multiple backgrounds, measured once.
  - `GlassCard`: base + blush + gloss, folded into the inner-light view when there is no tint.
  - `LiquidMaterial`: base fill + sheen + caustic; the caustic's 0.7 opacity is folded into its colours.
  - `GlossOverlay`: three gradients become one.
- **Same pixels:** `src/glass/flat.web.ts` builds each layer with expo-linear-gradient's own `getLinearGradientBackgroundImage`, with the same angle from the same measured size.
- **Phones unchanged:** `src/glass/flat.ts` has `FLAT = false`, so phones keep the stacked views until the P133b APK pixel review.
- **Fallbacks unchanged:** the solid / reduce-transparency (low-end) paths are untouched.
- **Where it applies:** the shared primitives, so the same change reaches all 9 screens (and Home). No per-screen copies.

### Q-13304 pixel review
- `pixels133.mjs` / `pixels133.py`: 10 screens × light/dark × 390/673 px = 40 shots per build. Reduced motion, fixed clock/random, a fresh guest per shot.
- **Noise floor (HEAD vs HEAD):** only the Quiz countdown differs.
- **HEAD vs glass:** no visible change.
  - The largest difference is gradient dither: subject_dark_673 has 1,610 px, mostly delta 3, max 8 (`diff_subject_dark_673.png`, ×30 amplified).
  - Quiz differs as in the noise floor, and Stories has one 3 px progress tick.

### Q-13303 tap → painted (4× CPU, production export)
- Method: `screens133.mjs`, the p106 S4 method. HEAD and glass were interleaved (HEAD, glass, HEAD, glass); 10 runs each pooled, median in ms.
- Match setup and Meri chances are timed as warm deep-link opens. In preview the JEE portal is off, so Home has no Match bubble, and Meri chances needs a picked state.

| Screen | HEAD | glass | Δ |
|---|---|---|---|
| Home | 1266 | 1178 | −7.0 % |
| Subject | 606 | 558 | −7.8 % |
| Colleges | 532 | 526 | −1.1 % |
| Match setup | 1078 | 1086 | +0.7 % |
| Quiz arena | 1462 | 1453 | −0.6 % |
| Rank | 748 | 754 | +0.7 % |
| Meri chances | 687 | 690 | +0.4 % |
| Me | 342 | 338 | −1.0 % |
| Stories | 519 | 493 | −5.0 % |
| Formula | 297 | 288 | −2.9 % |

- The three + values are under 1 %, inside the session-to-session spread.
- In the same harness, HEAD alone moved 1244 → 1345 ms on Home between sessions.

### Q-13302 Speed Score (p106, same hour, 3 runs each)
- Pair 1: HEAD 76 vs glass 75 (S5 56.0 vs 55.4).
- Pair 2: HEAD 76 vs glass 75 (S5 56.3 vs 54.1).
- HEAD across the day: 74, 75, 76, 76, 76.

## Deferred split (for P133c)
Production exports, 4× CPU, HEAD → split:
- JS before Home: 699 → 509 KB br.
- Home paint: 5.74 → 5.31 s.
- Speed Score: 75 → 72.
- Screens:
  - Rank −25 %, Subject −6 %, Quiz −6 %;
  - Me +7 %, Stories +10 %, Match setup (deep link) +12 %, Meri chances (deep link) +20 %.

Why it was slower: 48 scripts load before Home instead of 6.

Android proof for the split (kept for P133c):
- The config differed only by the key.
- The Android bundle had the same 2,524 modules apart from the embedded config string.
- Prebuild produced no native diff (60 files).
- Expo-router picked `_layout.tsx` on Android.

## Unchanged
- No feature, copy, data or API changes.
- No native config, native deps or plugins touched.
- No Metro config change.

## Tools
`memory/product/phase133a/`: `initial_js.py`, `chunk_sources.mjs`, `firstpaint_js.mjs`, `screens133.mjs`, `pixels133.mjs`, `pixels133.py`; `screens_*.json`.
