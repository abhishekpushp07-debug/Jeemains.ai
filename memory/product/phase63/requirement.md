# Phase 63: Liquid Glass UI ("water droplet" design)

Phase version: phase-63 (pockets 63a, 63b, 63c)

## Goal
Make the whole app look and feel like Apple's Liquid Glass. Every navigation layer and control (tab bar, segmented tabs, selections, buttons, chips, sheets, headers) should be glossy, smooth and transparent, like a water droplet. Students should say "wow". Nothing that already works may change behaviour.

Owner's words (20 Dec 2026): "Be vigilant, be perfect… very appealing and aesthetic… impress the student… Apple Liquid Glass UI… water droplet… so glossy, so smooth… transparency of tabs and everything in selections."

Product context: see `/app/memory/product/overview.md`. The app already has glass primitives in `src/glass/Glass.tsx` (GlassSurface, Lens, Segmented, GlassPill, RoundButton) and `src/nav/GlassTabBar.tsx`. This phase upgrades them into one Liquid Glass design system and applies it app-wide.

## Pockets
- **63a, foundation:** the design system, the bottom tab bar, segmented and selection controls, buttons, chips, toggles.
- **63b, Wit Cards:**
  - subject screen tabs and Important entry (keep the blood-red identity, now as red liquid glass);
  - Important deck tabs and frame;
  - Power sheet as a glass sheet;
  - Chapter Stories: controls only (close, progress, power button). The card look and tap semantics are unchanged.
- **63c, everywhere else:** headers, controls and sheets on Colleges, Me, settings and auth screens, plus any remaining non-JEELIVE screens. **Rapid Fire and Rank keep JEELIVE's exact look (owner rules in overview.md); 63c does not restyle them.** Only the shared tab bar above them uses the new glass.

## Functional requirements
- REQ-6301 [always] The system shall render navigation-layer surfaces (tab bar, segmented controls, sheets, floating buttons, headers) with one shared Liquid Glass material: translucency, backdrop blur, a specular edge highlight and a soft inner glow.
- REQ-6302 [state] While running on iOS 26 or later, the system shall use the native Liquid Glass effect (expo-glass-effect GlassView) for those surfaces.
- REQ-6303 [state] While running on Android 12+ or the web, the system shall render the same look with real backdrop blur (expo-blur dimezisBlurViewSdk31Plus on Android, backdrop-filter on web) plus code-drawn gloss highlights.
- REQ-6304 [unwanted] If real blur is unavailable (Android below 12, low-end device or a failed blur), then the system shall render a translucent tinted glass fallback with the same highlights, never a blank or opaque grey block.
- REQ-6305 [state] While the OS setting "Reduce Transparency" is on, the system shall render glass surfaces as solid, legible tinted surfaces.
- REQ-6306 [event] When a student changes a selection in any segmented control or tab bar, the system shall slide a water-droplet selection lens to the new item with a springy, liquid stretch-and-settle motion.
- REQ-6307 [event] When a student presses any glass button, chip or tab, the system shall show a press response: a gentle squish plus a glow under the finger, then release.
- REQ-6308 [state] While the OS "Reduce Motion" setting is on, the system shall replace droplet stretch and press glow with simple fades.
- REQ-6309 [always] The system shall keep content layers (cards, story pages, question text, college content) on solid, readable materials, with glass reserved for controls and navigation that float above content (interpreted, following Apple's Liquid Glass guidance).
- REQ-6310 [always] The system shall keep the Important identity as blood-red liquid glass: white text and star, the diagonal ray, and the red selected-tab line.
- REQ-6311 [always] The system shall keep every existing behaviour, route, gesture, tap zone, testID and data flow unchanged. This phase changes visuals only.
- REQ-6312 [always] The system shall look correct in the light, dark ("navy") and classic-dark palettes, with text contrast of at least WCAG AA on every glass surface.
- REQ-6313 [unwanted] If glass text sits over bright or busy content, then the system shall increase the tint or shadow of that surface so the text stays legible.

## Pocket 63d: living liquid (owner feedback, 20 Dec 2026)
Owner: "it's pretty unidimensional… the quiz water droplet should have red water inside it… like a portal: red magical water… splashing water… half-filled, going up and down with some animation. For Physics, Chemistry, Mathematics and Colleges there must be some kind of different colour animation."
- REQ-6314 [always] The system shall render the centre Quiz button as a glass orb "portal" holding glowing red magical liquid, about half full. The liquid surface shall be a gently sloshing animated wave with depth (two layered waves), slow rising sparkle bubbles, and an occasional small splash droplet.
- REQ-6315 [event] When the student presses the Quiz orb, the system shall make the liquid surge (splash up) and settle back, then open Quiz as before.
- REQ-6316 [always] The system shall give each Home Explore tile its own living liquid colour inside its icon orb: Physics electric cyan/blue, Chemistry emerald potion green, Mathematics violet/indigo, Colleges molten gold. Each has its own wave speed and phase, so the four never move in sync.
- REQ-6317 [state] While Reduce Motion is on, or the screen is not focused, or the app is in the background, the system shall freeze the liquids as static (still half-filled and glossy) and run no animation frames.
- REQ-6318 [always] The system shall run liquid animations on the UI thread at no more than 2 animated paths per orb, with no JS-thread work per frame.

## Quality requirements
```
Q-6301 Tag: Perf.Scroll
       Scale: frames per second while scrolling a chapter grid and Rapid Fire lists, with glass on
       Meter: React Native perf monitor plus a web Performance trace, 3 runs each, mid-range Android profile (estimate)
       Must: 50 fps
       Plan: 60 fps
Q-6302 Tag: Perf.Interaction
       Scale: ms from tap to the selection lens reaching its new tab
       Meter: tester script, 20 taps
       Must: 350 ms
       Plan: 250 ms
Q-6303 Tag: Perf.Weight
       Scale: change in JS bundle size and cold start time vs before phase 63
       Meter: bundle size from the export; cold start over 3 runs
       Must: +8% bundle, +150 ms cold start
       Plan: +4% bundle, +50 ms cold start
Q-6304 Tag: Visual.Legibility
       Scale: text contrast ratio on glass surfaces in all 3 palettes
       Meter: tester contrast check on screenshots of every primary screen
       Must: 4.5:1 body text, 3:1 large text
       Plan: 7:1 body text
Q-6305 Tag: Visual.Wow
       Scale: owner's rating of the new look
       Meter: human (owner, on their own phone)
       Must: "good", no screen looks broken or inconsistent
       Plan: "wow"
Q-6306 Tag: Regression.Behaviour
       Scale: existing p62 / p59 / Rapid Fire / Colleges browser checks still passing
       Meter: re-run of the saved checks in /app/.emergent/scripts/checks/
       Must: 100% of previously passing checks
       Plan: 100%
Q-6307 Tag: Visual.Consistency
       Scale: screens using a non-system glass style, a one-off blur or a mismatched radius
       Meter: tester screenshot audit of all routes
       Must: 0 on primary screens
       Plan: 0 anywhere
Q-6308 Tag: Device.Fallback
       Scale: screens that render broken (blank, opaque grey, invisible text) when blur is unavailable or Reduce Transparency is on
       Meter: tester with the blur disabled flag and the reduce-transparency emulation
       Must: 0
       Plan: 0
```
