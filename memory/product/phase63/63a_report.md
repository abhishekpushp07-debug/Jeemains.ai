# Phase 63a: Liquid Glass foundation: report

## Files
- New: `frontend/src/glass/liquid/{flags.ts, Material.tsx, Droplet.tsx, Press.tsx, index.ts}`
- Changed: `frontend/src/theme.ts` (liquid tokens), `frontend/src/glass/Glass.tsx`, `frontend/src/nav/GlassTabBar.tsx`, `frontend/src/kit/controls.tsx`, `frontend/src/tint/water.tsx` (WaterSwitch only), `frontend/app/(tabs)/_layout.tsx` (blur target wrapper), `frontend/package.json` + `yarn.lock` (`expo-glass-effect ~58.0.6` via `npx expo install`).

## Fallbacks / QA flags
- Web: `?glass=noblur` (no backdrop blur, translucent tint + gloss), `?glass=solid` (Reduce Transparency look), `?glass=auto` (clears). Real media: `prefers-reduced-transparency: reduce`, `prefers-reduced-motion: reduce`.
- Phones: `setLiquidDevFlag("noblur" | "solid" | "auto")` from `@/src/glass/liquid`.

## Measurements (web preview, headless Chromium)
- Tab bar lens: stretches to about 100 px from 70 px in travel, then settles; within 2 px of the target about 150–170 ms after it starts moving.
- Segmented (Me look): stretches from 115 to about 150 px, settles in under 350 ms with a slight overshoot.
- Reduce Motion: the lens jumps and fades 0.35 → 1 in 180 ms, with no stretch.
- Bundle (all web JS): 4,184,281 → 4,199,768 B (+15.5 KB, +0.37 %; gzip 1,079,645 → 1,084,270, +0.43 %).
- Contrast: light tab label rgb(59,76,134) on the light bar is about 7.7:1. Navy labels #FFFFFF / #DFE4FF are on deep navy glass.

## Saved checks re-run (31 checks that were last passing on or after 17 Dec)
- 28 pass.
- 3 fail on content text the backend pipeline changed, not on UI:
  - `p61-stars-alias-important` expects the title "Inertia of Motion".
  - `p62d-deeplink-card-cold-bio-grid` expects "Medullary Pyramids".
  - `p62f-hr-stories-149-deeplink-tapthrough` expects 17 cards in the topic; it now has 19. Its tap-through itself passed (125 taps, p95 80 ms, no stalls).
- The fit checks need the non-`.expo` host because they call `/api` relatively.
- Older checks that were already failing or superseded before 63a are not counted: the p59 `/cards/<chapter>` deck checks (route changed in Phase 61), `chapter-story-viewer-nav`, `p27b-subject-segment-deck`, `favourites-star-unstar` and `p40-tabs-tap-nav`.

## Not verified
- The native iOS 26 GlassView, and Android dimezis blur through `LiquidTarget`. Only the code paths are in place. Both need a dev build on real devices.
- The cold-start time (Q-6303) was not measured.
- `GlossyToggle`, `GlassStepper` and `GlassSearch` are not used on any live screen right now. They type-check, but no screen shows them.

## 63a-WOW + 63b addendum
- Checks: p62-important-red-deck-stars, p61-important-route-deck, p61-chapter-stories-tap-viewer, story-isolation-layout-reduce-motion, regression-home-stories-rings and p43b all PASS. p62j tap-through was run three times. Run 1 failed with one 1.5 s stall (load average about 4 from the backend jobs), p95 224 ms. Runs 2 and 3 passed, p95 139 and 128 ms (63a: 80 ms).
- fps (headless Chromium, navy): Home, Subject and Me held 60 fps idle and while scrolling, with no frames over 25 ms. A tab switch ran at 59 fps, with 2 frames over 25 ms.
- RM: Home transforms are frozen (aurora and sweeps off). Solid flag: 0 backdrop-filters.

## 63d addendum
- fps (headless, navy, 5 orbs animating): 60 fps scrolling Home, 0 frames >25 ms; idle 60.
- Paused when the app is backgrounded (visibilitychange), when Home loses focus (/subject open) and under Reduce Motion; all orbs move again once back in the foreground. Off-screen pause not implemented.
- Checks: p62j PASS (p95 111 ms), p61-chapter-stories-tap-viewer, p43b, regression-home-stories-rings, p62-important-red-deck-stars PASS. p40-tabs-tap-nav still fails on a retired `college-ring-campus` testID (it was already failing before 63a). A manual tab loop (rank/battles/mission/home/quiz) navigated correctly.
- Bundle +8,955 B (+0.21 %; gzip +0.28 %).
