# Phase 73a journeys

- JRN-7301
  - steps: open the web preview's manifest and favicon; view the generated icon set at 48, 96, 192 and 512 px on light and dark backgrounds
  - expected: the red-liquid glass orb icon is crisp and legible at every size; the Android adaptive foreground stays inside the safe zone under circle, squircle and rounded-square masks
- JRN-7302
  - steps: cold-open the app (web) in light and in dark system mode
  - expected: the splash shows the orb on the aurora; it hands off to Home with a short settle into the Quiz portal; no white flash
- JRN-7303
  - steps: cold-open with Reduce Motion emulated
  - expected: a plain fade from splash to Home
- JRN-7304
  - steps: after opening, use Home, Wit Cards, Rapid Fire and Rank
  - expected: everything behaves exactly as before
