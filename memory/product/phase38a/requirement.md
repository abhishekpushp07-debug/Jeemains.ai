# Phase 38a — Liquid Glass kit + Design Lab sample (owner approval gate)

Version: phase-38a. Plan and owner words: [phase38/plan.md](../phase38/plan.md). Reference frames: `/app/memory/product/design_refs/liquid_glass/*.webp` (private, local only).

## Goal
Build the Liquid Glass look once, as a small reusable kit, and show it on our real colours. This lets the owner judge "the lucidity, the effect, the liquidity" before it spreads. Ship one real piece now: the theme switch in Me becomes the liquid sun/moon toggle from the reference.

## Functional requirements
- REQ-905 [always] The kit shall provide LiquidSurface (card/panel), LiquidPill (button/chip), LiquidLens (knob/orb/ring face), LiquidToggle and SatinFlow (background) in one module.
- REQ-906 [always] Every kit piece shall show the reference's optics: a clear, thick glass body; a fine bright hairline rim; a bright specular arc on the top-left edge; a warmer secondary glint on the bottom-right edge; soft inner depth shadow; and a small highlight blob.
- REQ-907 [always] Each kit piece shall take its tint from the screen's existing palette (pearl-aqua, Royal Navy, JEE/NEET water, subject hues). The glints are champagne/white in light and gold-bronze/white in navy.
- REQ-908 [event] When a LiquidPill or LiquidSurface is pressed, the system shall show a liquid press: the glass swells slightly (≈ 3–4 %) and its glint brightens. It settles back on release.
- REQ-909 [event] When the LiquidToggle switches, the system shall move the knob with a liquid stretch-and-settle (it stretches toward the target and swells into a larger lens mid-way, then settles) and cross-fade the icon (sun → glowing ring → moon, and back).
- REQ-910 [always] The theme choice in Me shall use the LiquidToggle (sun = light, moon = Royal Navy). The existing "follow the phone" choice stays available as it is today.
- REQ-911 [event] When the Me toggle switches, the system shall change the app theme exactly as the current theme control does.
- REQ-912 [always] SatinFlow shall draw soft flowing satin/silk waves with light streaks in the screen's own colours (pearl-aqua light, Royal Navy dark), with no bitmap images.
- REQ-913 [always] A hidden Design Lab page (unlinked, like /design-lab) shall show, in light and navy and in JEE and NEET tints: a card, primary and secondary buttons, chips, a bottom sheet, a bottom-bar mock, a story ring face, the toggle, and SatinFlow on vs off.
- REQ-914 [state] While Reduce Motion or Smooth Mode is on, the system shall switch the toggle and presses without stretch, swell or flowing motion.
- REQ-915 [always] The kit shall use SVG, gradients and CSS/Animated only: no Skia, no CanvasKit, no shader libraries and no bitmap images. On iOS 26+, native glass may be used where free. (interpreted)
- REQ-916 [always] Text on or under any kit piece shall keep ≥ 4.5:1 contrast (body) and ≥ 3:1 (large/icons).
- REQ-917 [always] No screen other than the Me theme row and the hidden Design Lab shall change in 38a.

## Quality requirements
```
Q-377  Tag: Look.Lucidity (owner taste)
       Scale: owner verdict on the Design Lab page vs the reference frames
       Meter: human (side-by-side sheet: reference frames next to our toggle and kit, light + navy)
       Must: owner says it has "the effect" (lucid, liquid)
       Plan: owner says it looks as magical as the reference
Q-378  Tag: Speed.Bundle
       Scale: KB added to the JS bundle by the kit
       Meter: export size diff vs the 37c build
       Must: <= 25 KB (estimate)
       Plan: <= 12 KB
Q-379  Tag: Speed.Frames
       Scale: frames > 50 ms during the toggle switch and Design Lab scroll (CPU 4x)
       Meter: builder perf script, 3 runs
       Must: 0
       Plan: 0
Q-380  Tag: Look.Contrast
       Scale: contrast failures on Design Lab + Me
       Meter: contrast script, light + navy, 340/390
       Must: 0
       Plan: 0
Q-381  Tag: Device.Android
       Scale: toggle visibly wrong or janky on a real low/mid Android
       Meter: human (owner's phone)
       Must: 0
       Plan: 0
```
