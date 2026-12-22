# Phase 100 journeys: JEE polish

- id: JRN-10001
  steps: Play 30 swipes with merges, a Splash and ice on the production web export at 4× CPU.
  expected:
    - At most 2 dropped frames.
    - Animations stay smooth.
    - At 6× CPU the numbers are reported.

- id: JRN-10002
  steps: Force slow frames (dev throttle) during a round.
  expected:
    - After 3 or more slow frames, effects reduce for the rest of the session.
    - Play continues normally.

- id: JRN-10003
  steps: Play a round with sound on, then turn sound off in Match settings, then turn haptics off.
  expected:
    - Each event plays its soft sound within 60 ms.
    - Sound off silences everything.
    - The settings are remembered after a reload.
    - Haptics fire on device and are off when disabled.

- id: JRN-10004
  steps: Open JEE Home and look at the Match portal rings and the English/LR rings.
  expected: The "New", "L n" and "Soon" badges sit at the top-right and never cover the bubble's label pill.

- id: JRN-10005
  steps: Open Match for the first time as a new student.
  expected:
    - A 3-step hands-on guide runs on an L1 board in under 30 s, and can be skipped.
    - It never shows again.
    - "How to play" replays it.
    - No round, reward or log entry is created.

- id: JRN-10006
  steps: Scan Match screens for accessibility with a large font and reduce-motion on.
  expected:
    - Every control is labelled and every target is at least 44 px.
    - Contrast is at least 4.5:1.
    - Tile text fits and the HUD wraps.
    - Motion uses fades.

- id: JRN-10007
  steps: Run the Phase 95–99 Match checks.
  expected: Everything behaves as before: same scoring, golden vectors unchanged.
