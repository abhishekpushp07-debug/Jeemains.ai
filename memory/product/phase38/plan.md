# Phase 38: Liquid Glass everywhere (owner, 14 Dec 2026)

Owner, verbatim: "Even though it is showing just the toggle, I am not asking you to just see the toggle. I am asking you to see the lucidity, the effect, this I want in my whole website and application. Obviously, every tab will be different, every colour will be different for others, but this: beautification. This effect is needed. This lucidity is needed across the website and app. This liquidity is needed across the app. My whole website and app should be so aesthetic, so beautiful. Add it to the phase you want to add."

Reference (private owner uploads, saved locally only, never in app code): `design_refs/liquid_glass/lg_light.webp`, `lg_dark_on.webp`, `lg_dark_mid.webp`, `lg_dark_moon.webp`. They are 4 frames of one light/dark toggle.

## What the effect is (read from the reference)
1. **Thick, clear glass.** The pill track is almost invisible: a clear body with a fine, bright champagne/silver hairline rim. You see the background through it.
2. **A liquid lens knob.** It is convex like a water drop or a contact lens. A bright specular arc runs along one edge (top-left) with a second, warmer glint on the opposite edge (bottom-right, bronze/gold). It has a dark, deep centre, a soft inner shadow and a small white highlight blob. Its edge slightly bends (refracts) what's behind it.
3. **Light, not paint.** Almost no colour. All the beauty comes from light: glints, rims, depth and soft reflections. Light: champagne/pearl. Dark: black-bronze with gold edge light.
4. **Liquid motion.** Between states the knob stretches and swells like liquid (the mid frame is a bigger lens with a glowing ring), then settles. The icon inside cross-fades (sun → glowing ring → moon).
5. **Silky depth behind.** The background is flowing satin / brushed-silk waves with soft light streaks, so the glass has something to refract.

## How we apply it (CTO decisions)
- **The effect goes everywhere; the colours stay each tab's own.** Light pearl-aqua and Royal Navy stay, as do the JEE/NEET water tints, subject hues, the Instagram ring band, the orange/red/teal Rank cards and the sapphire diamond. They all get the liquid finish: clear thick glass, specular edge glints, lens depth and liquid press/switch motion.
- **Lightweight build:** SVG + gradients + CSS on web, and the same layered views on native. No Skia/CanvasKit (≈ 8 MB on web, ≈ 6 MB in the APK) and no per-frame shaders. On iOS 26+ the native `expo-glass-effect` may be used where it is free. The target phone is low/mid Android, so blur is used sparingly.
- **Website = the app's web build,** so every change shows on both.
- **Rapid Fire and Rank keep JEELIVE's look** (standing owner rule). The owner is asked at the 38a review whether to give their buttons and sheets the liquid finish.
- Motion is still under Reduce Motion / Smooth Mode and paused in the background.

## Phases
- **38a: Liquid Glass kit + Design Lab sample (owner approval gate).**
  - One kit with LiquidSurface (card/panel), LiquidPill (button/chip), LiquidLens (knob/orb/ring face), LiquidToggle and a SatinFlow background.
  - The **real theme switch in Me** becomes this toggle: sun ↔ moon liquid knob with the stretch-and-settle motion.
  - A hidden Design Lab page shows the kit on our real palettes (light pearl-aqua, Royal Navy, JEE and NEET tints): a card, buttons, chips, a sheet, the bottom bar, a story ring face, and SatinFlow on/off.
  - The owner approves before 38b.
- **38b: Roll-out to the Wit Cards screens.** Me, sign-in/PIN, exam chooser, subject/chapter/deck, Wit Card, Stories chrome, Chapter Stories rails, Battles, Colleges (glass parts, not photos), Mission, sheets, toasts, empty/error/loading states, the streak pill and the invitation sheet.
- **38c: Home finish + bottom bar + speed.** The approved Home keeps its layout, words and colours and gets the liquid finish only. The bottom bar becomes a liquid pill with a liquid knob under the active tab; the diamond disc gets a lens rim. Then a speed and battery pass on a low-end Android profile.
