# Phase 38a — Journeys

- id: JRN-502
  steps: Open Me in the light theme and look at the theme switch.
  expected: A liquid glass pill with a clear body and a bright hairline rim. The knob is a convex lens with a top-left specular arc, a warm bottom-right glint and a sun icon, like `lg_light.webp`, in our pearl-aqua colours.

- id: JRN-503
  steps: Tap the toggle to switch to dark.
  expected: The knob stretches toward the moon side and swells into a larger lens with a glowing ring mid-way, then settles as a moon knob. The app turns Royal Navy, like the frames `lg_dark_mid` → `lg_dark_moon`.

- id: JRN-504
  steps: Tap again to switch back to light; repeat 10 times quickly.
  expected: The theme follows every tap. There are no stuck states and no frame > 50 ms. The final state matches the last tap.

- id: JRN-505
  steps: Use the existing "follow the phone" choice in Me.
  expected: It still works as before. The toggle shows the theme the phone picked.

- id: JRN-506
  steps: Turn on Reduce Motion (or Smooth Mode) and switch the toggle.
  expected: The theme switches with no stretch or swell (a simple cross-fade or instant change).

- id: JRN-507
  steps: Open the hidden Design Lab page in light and navy, JEE and NEET.
  expected: Card, buttons, chips, sheet, bottom-bar mock, ring face, toggle, and SatinFlow on/off all show the liquid optics in our own colours. Pressing a button or card shows the liquid swell.

- id: JRN-508
  steps: Check Me and the Design Lab at 340x720 and 390x844, light and navy.
  expected: 0 cut text, 0 contrast failures, 0 page errors. No bitmap image requests from the kit.

- id: JRN-509
  steps: Open Home, a subject, Rapid Fire and Rank.
  expected: They look exactly as before 38a.
