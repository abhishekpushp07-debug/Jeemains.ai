# Phase 36a2 — Owner correction: light pearl Home Stories + glossy orange Target

Version: phase-36a2 (14 Dec 2026). Product: [overview.md](../overview.md). Corrects what 36a/36b shipped (iteration_41).

Owner, verbatim: "Home pr stories dark krke bekar kr diya usko light me hi circle ko colourful boundary movement do like instagram. Home ke Stories ko water droplet jaisa glossy pearl look do. Target marks yellow nahi glossy orange try kro."

## Goal
Home Story rings go back to a light, glossy, water-droplet pearl face, with an Instagram-like colourful band moving round the circle. The Home Target marks card becomes glossy orange instead of yellow/gold.

## Functional requirements
- REQ-850 [always] The Home Story ring face (subject rings and the "+ Dream College" ring) shall be a light, glossy pearl like a water droplet: translucent pearl-white body, a soft inner highlight at the top-left, a gentle lower reflection and a faint subject tint. The deep dark face is removed.
- REQ-851 [always] The ring band around each unseen Home Story shall be an Instagram-like colourful gradient (gold-yellow → orange → pink-magenta → purple) that keeps moving round the circle.
- REQ-852 [always] The Home Story ring icons and class numbers shall stay readable on the pearl face (contrast ≥ 3:1 for icons, ≥ 4.5:1 for numbers).
- REQ-853 [state] While a Home Story has been seen, the system shall show a calm grey band that stays still, on the same pearl face.
- REQ-854 [state] While the app is in Royal Navy dark, the system shall show the Home Story face as the same lucent droplet (glass-clear with a pearl sheen, never a deep dark disc). (interpreted)
- REQ-855 [state] While Reduce Motion or Smooth Mode is on, the system shall keep the band still.
- REQ-856 [always] The Home Target marks card shall be glossy orange glass (a warm tangerine orange, not yellow or gold) with its text at ≥ 4.5:1 contrast.
- REQ-857 [always] Ring sizes, spacing, labels, the diamond disc, the Cut off and Rank World cards, and the rest of Home shall stay unchanged.
- REQ-858 [always] The other ring places (chapter rails, streak pill, Colleges Dream card) shall keep using the same moving band. Their insides stay as they are. (interpreted)

- REQ-859 [always] The Home Quiz diamond shall rotate clockwise slowly: one full flat turn about every 12 s, at a steady speed, with no back-and-forth tilt or wobble. The diamond art, rim, flame and "QUIZ" label stay exactly as they are (owner: "Diamond is perfect… but it should rotate in clockwise slowly"). (interpreted: 12 s, no tilt)
- REQ-860 [unwanted] If the native (Expo Go / Android) build does not show the turn, then the system shall use a UI-thread rotation that runs on native too.

## Quality requirements
```
Q-361  Tag: Look.OwnerTaste
       Scale: owner verdict on light + navy shots of the Home Stories row and the Target card
       Meter: human
       Must: owner does not call it dark or yellow
       Plan: owner says it looks like a glossy pearl / Instagram
Q-362  Tag: Look.Contrast
       Scale: Home text/icon contrast failures
       Meter: builder contrast script, light + navy
       Must: 0
       Plan: 0
Q-363  Tag: Speed.Frames
       Scale: frames > 50 ms added on Home (CPU 4x)
       Meter: builder perf script, 3 runs
       Must: 0
       Plan: 0
```
