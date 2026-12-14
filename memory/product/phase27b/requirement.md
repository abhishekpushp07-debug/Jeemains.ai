# Phase 27b: Dark = Deep Maroon only, Home speed back to baseline, Wit Cards motion kit 2

Version: phase-27b. Owner (Dec 2026): "I just meant to show me the three types… I can keep it only if it doesn't affect speed and quality… 1% or less… otherwise maroon is okay." CTO decision: Deep Maroon only. Owner also sent a second set of reference videos ("Some more for your help. Use them."), mapped in `design_refs/videos/MOTION_GUIDE_2.md`. Product rules: `../overview.md` UI/UX Rules ("Dark mode = Deep Maroon only"; motion rules).

**Scope (isolated pocket):** Wit Cards theme only: `src/theme.ts`, `src/prefs/*`, `src/glass/*`, `src/background/*`, `src/kit/*`, `src/nav/GlassTabBar.tsx`, Home, subject / chapter / card / favourites, Battles, Me, sign-in / PIN / reset / exam picker, sheets, toasts. **Not touched:** Rapid Fire (`src/jl/**` except nothing), Rank (`src/jl/rank`, `app/(tabs)/rank.tsx`), backend, light Home's approved look.

## Functional requirements

### Part A — Maroon only and speed
- REQ-700 [always] The system shall use Deep Maroon (Phase 26 palette, unchanged values) as the only dark theme.
- REQ-701 [always] The system shall remove the Dark depth picker, the Midnight Navy and Graphite palettes and their stored choice; a saved "navy" / "graphite" value falls back to Maroon without a flash.
- REQ-702 [always] The system shall show Me → Look as "System / Light / Dark" only.
- REQ-703 [always] The system shall bring Home's first content back to within 1 % of the Phase 25 baseline (≈ 249 ms on the production web export, CPU 4×), keeping the deck folders and crisp-text fix (e.g. lazy-mount the peeking cards after first paint, cheaper under-layers).

### Part B — motion kit 2 (Wit Cards screens only)
- REQ-710 [always] The system shall add to `src/kit/` and use, per MOTION_GUIDE_2: spring toggle knob (Me switches); gliding segmented pill (Class 11 / 12, Look, Exam); Continue pill with sliding arrow chip (sign-in Continue, Save, Start deck); one soft-glow main CTA per screen at most (first-launch start); search field with focus depth and fading clear icon (subject / chapter search where present); PIN boxes with active-box glow and a "checking" underline sweep; filter chips whose outline draws on select (chapter subtopic filters, Favourites filter); circular progress ring (chapter rows "seen" progress, deck ring); deck-open fan (chapter → first card); bottom sheets that slide up with ticking rows (exam picker, Look, report-a-card); "Creating… → Account ready ✓" morph with a small vector confetti burst on account creation.
- REQ-711 [always] The system shall animate only transform and opacity on the UI thread, 150–300 ms, gentle springs, no layout animation.
- REQ-712 [state] While Reduce Motion or Smooth Mode is on, the system shall show each effect's still end state.
- REQ-713 [always] The system shall keep light-theme text free of shadow / glow; glows sit on non-text layers.
- REQ-714 [unwanted] If an effect costs more than 1 % of a screen's first-content time or adds any frame > 50 ms, then the system shall simplify or drop it (report which).

## Quality requirements
```
Q-200 Tag: Speed (owner's 1 % rule)
      Scale: Home, subject deck, Me and sign-in first content vs Phase 25 / 26 baselines (production web export, CPU 4×, median of 10)
      Must: ≤ +1 %   Plan: ≤ 0 %
Q-201 Tag: Smoothness
      Scale: frames > 50 ms during Home scroll, deck open fan, toggles, segmented glide, sheets, confetti (production export, CPU 4×, 3 runs)
      Must: ≤ 1   Plan: 0
Q-202 Tag: Maroon only
      Scale: places still offering or showing Navy / Graphite; flash on first load for old saved values
      Must: 0   Plan: 0
Q-203 Tag: Look (owner trust)
      Scale: owner-facing judgement of each effect: premium, calm, matches the reference feel
      Meter: before/after shots + short screen recordings (webm) per effect, light and Maroon
      Must: pass   Plan: pass
Q-204 Tag: Contrast & clarity
      Scale: contrast fails; light text with shadow / glow
      Must: 0   Plan: 0
Q-205 Tag: Isolation
      Scale: changes in Rapid Fire / Rank / backend / light Home at rest; failing earlier tests
      Must: 0   Plan: 0
Q-206 Tag: Layout
      Scale: cut or overlapping text on in-scope screens at 390×844 and 340×720, light + Maroon
      Must: 0   Plan: 0
```
