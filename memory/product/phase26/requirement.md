# Phase 26: Look polish — dark mode in three depths, crisp light-theme text

Version: phase-26. Owner (Dec 2026): "the dark version is rubbish"; asked for "3 reference different depth: deep navy bluish, deep maroonish, deep greyish"; and "light look is very good, but the words like Physics, Chemistry have a shadow, so there is no clarity… should become clearer without any shadows." Product rules: `../overview.md` UI/UX Rules ("Dark mode = three depths", "Light theme text clarity").

**Scope (isolated pocket):** the Wit Cards theme only (`src/theme.ts`, `src/prefs/PrefsProvider.tsx`, `src/glass/*`, `src/background/*`, `src/type/Text.tsx`, `src/kit/*`, `src/nav/GlassTabBar.tsx`, and screens that read `useTheme`): Home, Stories rings, Explore grid and Rank cards on Home, subject / chapter / card / favourites screens, Colleges and Mission placeholders, Battles, Me, sign-in / PIN / reset / delete / privacy / exam picker, Save-your-progress prompt, toasts and sheets.
**Not touched:** Rapid Fire (`src/jl/**`, `app/rapid/**`, fixed JEELIVE look), the Rank tab (re-ported to JEELIVE's look in Phase 27), backend, game rules, light Home's layout / colours / glass.

## Functional requirements

### Dark depths
- REQ-640 [always] The system shall offer three dark depths: **Midnight Navy** (default), **Deep Maroon**, **Graphite**.
- REQ-641 [event] When the student opens Me → Look, the system shall show Look "System / Light / Dark" and, under it, "Dark depth" with three swatch cards (name + small live preview), the selected one marked.
- REQ-642 [event] When the student picks a depth, the system shall apply it at once on every in-scope screen with no flash or reload, save it on the phone, and use it whenever the app is dark (Look = Dark, or System while the phone is dark).
- REQ-643 [always] The system shall give each depth its own complete palette: background gradient and ambient light orbs, glass fill / rim / gloss / inner shade, card and sheet surfaces, text tones (large, body, secondary, active label), accent, divider, input, toast, tab bar, Story-ring gradient, and the faint Home-grid tint (interpreted starting palettes below; final values tuned for a premium result):
  - Midnight Navy: deep ink-navy stage (≈ #050914 → #0A1228 → #0F1B3D), sapphire / violet orbs, cool pearl-blue glass rims, accent sapphire-periwinkle.
  - Deep Maroon: deep oxblood stage (≈ #10040A → #1E0811 → #2B0C17), garnet / rose-gold orbs, warm rose-gold rims, accent soft gold.
  - Graphite: deep charcoal stage (≈ #0A0B0E → #14161B → #1D2026), steel / silver orbs, neutral silver rims, accent periwinkle.
- REQ-644 [always] The system shall keep the owner's text rule in dark: no pure white or black text; large titles in the royal-red family, tuned per depth for clarity (e.g. brighter rose-red on Deep Maroon), body and small text in a pearl tone of that depth.
- REQ-645 [always] The system shall keep dark Home's approved structure (greeting, Stories, 2×2 grid, three Rank cards, bottom bar with the pearl Phoenix disc) and its motion rules; only colours, glass and depth change.
- REQ-646 [state] While Smooth Mode or Android is active, the system shall render each depth without live blur, using the depth's solid glass fallback (same rule as Phase 1).

### Light text clarity
- REQ-650 [always] The system shall draw every light-theme label and title (Home grid names Physics / Chemistry / Mathematics / Biology / Colleges and their sub-lines, greeting, Story labels, Rank card titles, subject / chapter / card titles, Me and account screens) with no text shadow, halo, glow, drop-shadow filter or blurred duplicate.
- REQ-651 [always] The system shall never apply a box shadow / Android elevation to a translucent container that holds text; shadows go on a separate under-layer so text stays crisp on Android (interpreted: likely cause of the owner's "shadow on Physics, Chemistry" on his phone).
- REQ-652 [always] The system shall keep light Home's layout, colours and glass exactly as approved, apart from removing these shadows.

### Owner's optional references (Dec 2026: "if you think any element is needed from this on home both for light and dark… your decision") — CTO decision
Source: owner's uploads — "Liquid Glass UI Kit" video (frosted panels, glossy pill buttons with press-spring, soft lift), the "Apple-level glass" folders screenshot (frosted folders with photo cards peeking out; light "Field Studies" / "Proofs", dark "Night Reels"), and an awesmos WebGL gallery (rejected: too heavy for the lightness rule).
- REQ-655 [always] The system shall draw each dark-Home grid tile (Physics, Chemistry, Mathematics / Biology, Colleges), in every depth, as a frosted glass **deck folder**: 2–3 slim Wit Cards peeking out from behind the top edge (subject-tinted, showing a hint of formula / diagram / college crest), the front glass panel holding the icon, name and sub-line (interpreted from "Night Reels").
- REQ-656 [event] When the student presses a Home grid tile (light or dark), the system shall lift and fan the peeking cards a little (≈ 250 ms spring, transform + opacity only) and settle them back on release, before opening the subject.
- REQ-657 [always] The system shall keep light Home's tiles exactly as approved at rest; the cards appear only during the press (interpreted: protects the approved light look).
- REQ-658 [state] While Reduce Motion or Smooth Mode is on, the system shall show the folders still, with no fan motion.

## Quality requirements
```
Q-180 Tag: Look (owner trust — the reason for this phase)
      Scale: owner-facing judgement of each depth on Home, subject deck, card, Battles, Me, sign-in: premium, calm, clear, not "rubbish"
      Meter: screenshots of every in-scope screen × 3 depths at 390, plus light before/after
      Must: pass   Plan: pass
Q-181 Tag: Contrast
      Scale: text pairs below 4.5:1 (small) or 3:1 (large ≥ 24 px regular / ≥ 18.66 px bold) on any in-scope screen, each depth, and light
      Meter: automated contrast scan of rendered screens
      Must: 0   Plan: 0
Q-182 Tag: Clarity
      Scale: text nodes in light theme with any textShadow / filter / glow, and translucent text containers carrying elevation or box shadow
      Meter: code scan + rendered style scan (web) + Android-style check
      Must: 0   Plan: 0
Q-183 Tag: Switch
      Scale: ms from picking a depth to all visible surfaces updated; visible flashes
      Meter: browser timing, 10 switches
      Must: 300 ms, 0 flashes   Plan: 100 ms, 0
Q-184 Tag: Performance
      Scale: frames > 50 ms scrolling Home and a subject deck in each depth (production web export, CPU 4×)
      Meter: trace, 3 runs per depth
      Must: ≤ 3   Plan: 0
Q-185 Tag: Isolation
      Scale: visual changes in Rapid Fire / Rank, light Home layout changes, failing earlier tests
      Meter: before/after screenshots of Rapid Fire + Rank + light Home; backend suite alone; Phase 23–25 checks
      Must: 0   Plan: 0
Q-186 Tag: Layout
      Scale: cut or overlapping text on in-scope screens at 390×844 and 340×720, light + 3 depths
      Meter: automated + visual
      Must: 0   Plan: 0
```
