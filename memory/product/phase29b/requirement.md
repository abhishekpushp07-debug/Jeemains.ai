# Phase 29b: Dark = Royal Navy, white text (owner's reference)

Version: phase-29b. Owner (12 Dec 2026): "Use this shade of navy blue instead of maroon. You cannot use maroon because it's very similar to RapidFire. For writing, do not use black. Use white only… even though it's darker, it's very premium, elegant, and dark, the navy blue, so it feels very light." Reference picture: `/app/memory/product/design_refs/navy_dark_ref.png` (design reference only; never shipped in the app). Product rules: `../overview.md` ("Dark mode = Royal Navy only", "Dark text = white").

**Scope (isolated pocket):** the Wit Cards dark palette only: `src/theme.ts` dark tokens, `src/background/*`, `src/glass/*`, `src/kit/*` dark colours, `src/nav/GlassTabBar.tsx` dark, Phoenix key dark, Home dark (deck folders), subject / chapter / card / favourites, Battles, Me, sign-in / PIN / reset / exam picker, sheets, toasts, in dark. **Not touched:** light theme (every light value stays byte-identical), Rapid Fire (`src/jl/**`), Rank (`src/jl/rank`, `app/(tabs)/rank.tsx`), backend, layouts, motion.

## Palette (sampled from the owner's picture)
- Background: soft diagonal gradient `#0E1C37` (top-left, teal-navy) → `#171A4E` / `#18194B` (centre / right, indigo-navy) → `#102540` (bottom-right). Never flat, never black.
- Surfaces: card / tile fill ≈ `#171A3B` (slightly translucent over the gradient), hairline rim `#2A2E52`–`#383C5D`; round icon buttons `#222745` with a faint rim; sheets and tab bar a smoked navy glass of the same family.
- Text and line icons: white. Titles / labels / numbers `#FFFFFF`–`#EEF0FD`; secondary / small lines `#DFE4FF`; tertiary hints `#C4C9E5`. No black, grey-black or red text.
- Accents: progress rings teal `#5CB8D0` → gold-olive `#B4BE84`; count badges royal blue `#2363EB` with white numerals; small status dot warm gold `#E3B94E`. Existing single quiet accent (ice periwinkle) may stay where it reads well on navy.
- Home tiles in dark: the faint deep-crimson glow is replaced by a faint cool periwinkle / teal sheen; deck-folder peeking cards re-tinted to navy surfaces.

## Functional requirements
- REQ-750 [always] The system shall use the Royal Navy palette above as the only dark theme, replacing Deep Maroon everywhere the Wit Cards dark theme applies.
- REQ-751 [always] The system shall show all dark-theme text and line icons in white tones (listed above); no black or red text in dark.
- REQ-752 [always] The system shall keep Me → Look as "System / Light / Dark"; an old saved "maroon" / "navy" / "graphite" value opens in Royal Navy with no flash.
- REQ-753 [always] The system shall keep the light theme, the approved light Home, Rapid Fire and Rank pixel-identical to before.
- REQ-754 [always] The system shall keep layouts, sizes, motion and Reduce Motion / Smooth Mode behaviour unchanged; only colours change.
- REQ-755 [always] The status bar / system navigation bar colour in dark shall match the navy (no maroon edges).

## Quality requirements
```
Q-230 Tag: Look (owner trust)
      Scale: owner-facing match to the reference: premium, elegant, dark yet light-feeling navy
      Meter: side-by-side shots (reference | ours) for Home, subject deck, card, Battles, Me, sign-in, a sheet, at 390 and 340
      Must: pass   Plan: pass
Q-231 Tag: Maroon gone
      Scale: maroon / crimson / royal-red colour values still rendered in the Wit Cards dark theme (scan of tokens + pixel scan of shots)
      Must: 0   Plan: 0
Q-232 Tag: Contrast
      Scale: text contrast fails (< 4.5:1 body, < 3:1 large) in dark
      Must: 0   Plan: 0
Q-233 Tag: Speed
      Scale: Home / Me / sign-in first content vs Phase 27b (production export, CPU 4×, median of 10)
      Must: ≤ +1 %   Plan: ≤ 0 %
Q-234 Tag: Isolation
      Scale: changed values in light theme, Rapid Fire, Rank, backend; failing earlier checks
      Must: 0   Plan: 0
Q-235 Tag: Layout
      Scale: cut or overlapping text on in-scope screens at 390×844 and 340×720, dark
      Must: 0   Plan: 0
```
