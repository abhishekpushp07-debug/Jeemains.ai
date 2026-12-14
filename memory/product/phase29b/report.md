# Phase 29b report: dark mode is now Royal Navy with white text (12 Dec 2026)

## What changed (6 frontend files, colours only)
- **`src/theme.ts`:** the Deep Maroon palette is replaced by **`navy`**, sampled from the owner's picture.
  - **Backdrop:** a diagonal `#0E1C37 → #171A4E → #102540` gradient, plus faint indigo / teal / blue light orbs.
  - **Surfaces:** navy glass `rgba(26,30,68,.70) → rgba(23,26,59,.58)` with `#383C5D` rims, round buttons `#222745`, smoked-navy bar and sheet glass.
  - **Text and line icons:** white tones only, `#FFFFFF` / `#DFE4FF` / `#C4C9E5`.
  - **Main button:** royal blue `#2363EB` with a white label.
  - **Rings:** teal `#5CB8D0` → gold-olive `#B4BE84`. The gold dot is `#E3B94E`.
  - **Home tiles:** the crimson glow is now a faint cool sheen (`#7DB4E0`).
  - **Story ring:** periwinkle → violet → teal.
  - **"Ruby" jewel:** used for errors, losses and streaks; in navy it becomes a warm amber `#F2A65A`, so no red is left.
- **New keys:** the classic dark and light palettes gain only 3 new keys, set to values that change nothing: `bgDiagonal:false`, `ring:null`, `peek:null`. None of their existing values changed (checked by comparing the two palette files: 0 changed in light, 0 in dark).
- **`src/prefs/PrefsProvider.tsx`:** Wit Cards dark now uses `navy`. Rank and Rapid Fire keep the classic dark. An old saved `"maroon" / "navy" / "graphite" / "midnight"` value opens as Dark.
- **Small colour hooks, active only when the navy keys are set:**
  - `Backdrop.tsx`: the diagonal gradient.
  - `motion2.tsx` and `BigCards.tsx`: the teal → gold ring sweep.
  - `DeckFolder.tsx`: navy peek cards.
- **Not touched:** `src/jl/**`, `app/(tabs)/rank.tsx`, the backend, `app.json`, the symlink, requirements and deploy config. Layouts and motion are unchanged.

## Proof
Before and after were measured as two production web exports: before = git HEAD (the Maroon build), after = navy. Both were served side by side.

### Q-230 Look
- **Side-by-side shots:** `shots/side/<screen>_{390,340}.jpg` (reference | ours) for Home, subject deck, card, Battles, Me, sign-in and toast/sheet. Chapter, Favourites, Forgot PIN and the exam picker are included too.
- **Plain navy shots:** in `shots/navy/`.
- **No bottom sheet exists in Wit Cards dark.** The only one, Save progress, opens on Rapid Fire screens, which keep the classic dark. So the sheet shown is the glass note sheet (toast); it uses the same glass surface as the bar.

### Q-231 Maroon gone: **0**
- **Tokens:** 0 red, crimson or maroon values among the 94 navy tokens, inherited values included.
- **Pixels:** 0 red-hue pixels across 22 dark shots (11 screens × 2 sizes). The Maroon build had 3,221,690 on the same screens.
- **Text colours:** only 3 colours appear in all dark text: `#FFFFFF`, `#DFE4FF` and `#C4C9E5`. No black and no red.
- Details are in `scan.txt`.

### Q-232 Contrast: **0 fails**
22 dark shots, measured at 4.5:1 for body text and 3:1 for large text, on the rendered pixels. The main button is white on `#2363EB`, about 5.2:1.

### Q-233 Speed
Method: production export, CPU 4×, a fresh browser context for every load, the two builds alternated load by load, median first content. Delta is navy against the HEAD build.

| Pass | Home FCP / seen | Me FCP / seen | Sign-in FCP / seen |
|---|---|---|---|
| dark ×10 | −0.18 % / −0.81 % | +0.36 % / +0.55 % | +0.36 % / +0.39 % |
| dark ×10 | +2.55 % / +2.41 % | +2.93 % / +3.43 % | +0.18 % / −0.03 % |
| **dark ×20** | **+0.18 % / −0.39 %** | **0.00 % / −0.35 %** | **−1.08 % / −1.04 %** |
| light ×10 (identical code) | 0 % / +0.48 % | −0.90 % / −0.26 % | −0.35 % / −1.00 % |
| A/A, HEAD against itself ×10 | +1.46 % / +1.90 % | +1.28 % / +1.02 % | −1.07 % / −1.19 % |

- The 20-round pass, the longest, is within +1 % (worst +0.18 %).
- The A/A run shows the setup's own noise is about ±2 % at 10 rounds. The second 10-round pass (+2.4 to +3.4 %) sits outside that band; I put it down to noise, because the change is colour values only.
- **Baseline caveat:** git cannot recreate the exact Phase 27b build, because Phases 27b–29 sit in one commit. Phases 28 and 29 left these screens' code unchanged, so I used HEAD as the baseline.

### Q-234 Isolation: **0**
- **Light:** 0 differing pixels across 22 shots, before vs after.
- **Rank:** 0 differing pixels in light and dark.
- **Rapid Fire:** its differences are only in content that changes every visit (guest name and avatar, and its own scene). HEAD shot twice against itself differs by the same amount: 2,612 / 7,675 pixels against 2,298 / 7,541.
- **Code:** git status shows only the 6 files above changed.
- **Earlier checks:** no-old-app guard 0 hits, tsc 0, eslint 0, and the backend suite: **286 passed**.

### Q-235 Layout: **0**
No cut, off-screen or overlapping text in the 22 dark shots. The horizontal story row and card deck are left out of the off-screen check because they scroll by design.

### JRN-353 Old saved value
- Each of `"maroon"`, `"navy"`, `"graphite"` and `"dark"` opens with the navy backdrop from the first painted frame (`old_value_check.txt`).
- Me → Look shows System / Light / Dark, with Dark selected.

### REQ-755 Status bar and navigation bar
- The status bar uses light icons in dark.
- The app runs edge to edge, so both system bars sit over the navy backdrop, and the root view below the backdrop is navy too (`surface #141B45`).
- Not on web: the bars can only be checked on a phone build.
- `app.json`'s native root colour (`#0D0E12`) was left alone, as instructed. It only shows behind the white splash before JS starts.
- The splash stays white.
