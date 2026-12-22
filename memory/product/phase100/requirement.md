# Phase 100 (Match W11): JEE polish

Version: phase-100 (W11). Builds on phases 90–99: JEE Match is live in production with timed rounds, duels, group play, rewards, learning and conflict-aware decks. Product: [overview](../overview.md).

## Goal
Match feels like a finished, delightful game on a low-end Android phone:
- smooth tiles;
- satisfying sound and touch feedback;
- a clear first-time guide;
- readable for everyone.

Nothing about scoring or content changes.

## Decisions (CTO, 22 Dec 2026)
- **Smooth on low-end phones.**
  - Tile slides, merges, splashes and ice run on the UI thread (Reanimated worklets).
  - No JS-thread work per frame.
  - Cap simultaneous particle effects.
  - A "reduce effects" fallback switches on automatically if 3 or more frames over 50 ms are seen in a round. It is also in Settings.
  - Measure on the production web export at 4× and 6× CPU.
- **Sound and haptics.**
  - Short, soft sounds for slide, merge, Splash of 6, trap, ice crack, timeout, round clear and star reveal. They are small bundled audio files (≤ 40 KB each, generated or royalty-free) and are preloaded once.
  - Haptics: light for a slide, medium for a merge, success for a clear, warning for a trap or timeout.
  - The defaults are Sound on and Haptics on, with toggles in Match settings, remembered per device.
  - Silent mode is respected. Audio is never played when the app is in the background.
- **Badges off the art.** The "New", "L n" and "Soon" badges move to the top-right of each ring, so they never cover the bubble's label pill. This applies to the portal and story rings.
- **First-time guide.**
  - The first Match open for a student shows a 3-step guide over a real L1 board: swipe to slide; match a fact to its formula; watch the timer and lives. Hands-on, under 30 s, skippable, never shown again.
  - It is replayable from "How to play".
  - It is not a scored round and is not logged.
- **Accessibility.**
  - Every tile and control has an accessible label: the tile text and its role.
  - Colour is never the only signal.
  - Touch targets are at least 44 px.
  - Text contrast is at least 4.5:1 on teal and pink themes.
  - Reduce-motion is respected: fades instead of bounces.
  - Large font: tile text auto-fits and the HUD wraps.
- **Rules, engine, scoring, content and golden vectors are unchanged.** It is $0, frontend only, except that a small Match settings field is stored per device.

## Functional requirements
- REQ-10001 [always] Tile slide, merge, splash and ice animations shall run on the UI thread.
- REQ-10002 [unwanted] If 3 or more frames over 50 ms occur in a round, then the system shall switch to reduced effects for the rest of the session.
- REQ-10003 [event] When a slide, merge, Splash, trap, ice crack, timeout, clear or star reveal happens, the system shall play its sound, unless sound is off or the phone is silent.
- REQ-10004 [event] When a slide, merge, clear, trap or timeout happens, the system shall fire the matching haptic, unless haptics are off.
- REQ-10005 [always] Ring badges shall never cover a bubble's label pill.
- REQ-10006 [event] When a student opens Match for the first time, the system shall show the 3-step hands-on guide, which can be skipped.
- REQ-10007 [event] When the student taps "How to play", the system shall replay the guide.
- REQ-10008 [always] Every Match tile and control shall have an accessible label, and targets shall be at least 44 px.
- REQ-10009 [state] While reduce-motion is on, the system shall use fades instead of bounces and particles.
- REQ-10010 [always] Rules, scoring, content and the golden vectors shall stay unchanged.

## Quality
```
Q-10001 Tag: Frames.Match     Scale: dropped frames per 30 swipes incl. merges   Meter: web prod export, 4× CPU (6× reported)   Must: ≤ 4   Plan: ≤ 2
Q-10002 Tag: Audio.Latency    Scale: ms from event to sound start               Meter: browser timing                          Must: ≤ 120  Plan: ≤ 60
Q-10003 Tag: Guide.Time       Scale: s to finish the guide                      Meter: tester                                  Must: ≤ 45   Plan: ≤ 30
Q-10004 Tag: A11y.Labels      Scale: Match controls without an accessible label Meter: tester DOM/a11y scan                    Must: 0      Plan: 0
Q-10005 Tag: A11y.Contrast    Scale: text below 4.5:1 on teal/pink              Meter: tester                                  Must: 0      Plan: 0
Q-10006 Tag: Bundle.Audio     Scale: KB of all sounds                           Meter: build                                   Must: ≤ 400  Plan: ≤ 250
```
