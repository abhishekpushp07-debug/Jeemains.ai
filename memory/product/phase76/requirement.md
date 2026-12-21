# Phase 76: Premium glass key-fact faces

Version: phase-76. Delivers F-54. Product context: [overview](../overview.md) (UI/UX rules, Liquid Glass phase 63).

## Why
3,395 of 9,996 live cards (34%) use a key-fact "card face" instead of a diagram. Concept cards often have no honest diagram, so the share stays high in Biology (57–69% in several chapters). These faces are server-drawn images of a plain white box with dark text (see `phase62/iter97_cardface_samples.jpg`). That's far below the Liquid Glass look of the rest of the app. The owner wants every screen to feel premium, glossy and "wow".

## Facts
- Every face card stores its content in `figure.spec`, e.g. `{family:"cardface", term, chip, gist, subject}`, with `chip` sometimes empty. `figure.family == "cardface"`. The rendered image is `figure.key` (kit/*.webp, 960×640).
- The face rules from iterations 97/101 still hold: the key term large; a chip only when a typed, valid chip exists; otherwise the WHOLE gist as wrapped text, never cut.

## Functional requirements
- REQ-7601 [event] When a card with `figure.family == "cardface"` and a valid `figure.spec` is shown, the system shall render the face live in the app as a glass key-fact panel instead of the image.
- REQ-7602 [always] The system shall render live faces on every surface that shows card figures: Chapter Stories slides, the Important deck, Stories rings, the Power/Sources sheet preview and grid thumbnails, wherever a figure shows today (interpreted).
- REQ-7603 [always] The system shall show on the panel: a small subject glyph orb and label, the key term in large type, then either the chip or the whole gist.
- REQ-7604 [always] The system shall show the chip as a glossy glass pill with a soft subject-coloured glow, only when `spec.chip` is non-empty.
- REQ-7605 [state] While `spec.chip` is empty, the system shall show the whole `spec.gist` as wrapped text below the term.
- REQ-7606 [always] The system shall auto-fit text by lowering font size step by step, down to a 13 px floor for the gist and 18 px for the term (estimate).
- REQ-7607 [unwanted] If the text still doesn't fit at the floor, then the system shall show the existing face image instead, without ever cutting, ellipsizing or overflowing text.
- REQ-7608 [always] The system shall tint each panel with the subject's existing colour family from the app theme (Physics, Chemistry, Maths, Biology), matching the Home Liquid Glass cards.
- REQ-7609 [state] While the dark theme is on, the system shall render the panel as smoked glass.
- REQ-7610 [state] While the light theme is on, the system shall render the panel as pearl glass.
- REQ-7611 [always] The system shall keep text contrast at WCAG AA (≥4.5:1) in both themes.
- REQ-7612 [always] The system shall keep the panel the same size and aspect as the image it replaces (3:2), so the card layout doesn't shift.
- REQ-7613 [unwanted] If `figure.spec` is missing or malformed (no term, unknown subject), then the system shall show the existing image.
- REQ-7614 [always] The system shall skip downloading or prefetching the face image while it renders the live face (interpreted: saves data, works offline).
- REQ-7615 [always] The system shall keep the credit "Drawn by Wit Cards from the card" and Sources behaviour unchanged.
- REQ-7616 [always] The system shall avoid per-face blur views and continuous animations, using gradients and highlights only, and at most one sheen of ≤600 ms when a face first appears.
- REQ-7617 [state] While Reduce Motion is on, the system shall show no sheen.
- REQ-7618 [always] The system shall expose the face as real text to screen readers (term, then chip or gist), with testID `keyfact-face`.
- REQ-7619 [always] The system shall leave tap-through and swipe behaviour, counters, stars, saved state, diagrams, photos and every non-face figure unchanged.
- REQ-7620 [always] The system shall use no new runtime libraries and require no backend change, unless the card API doesn't already return `figure.spec` (then add it, read-only, additive).

## Quality requirements
```
Q-7601 Tag: Look.Premium (cosmetic, the owner's top ask)
       Scale: orchestrator/owner judgement of 24 sample faces (6 per subject, chip and gist variants, both themes) against the Home Liquid Glass cards
       Meter: screenshot gallery review
       Must: no face looks like a plain white box; every face reads as the same family as Home's glass cards
       Plan: owner says "wow"
Q-7602 Tag: Text.Integrity (it's broken)
       Scale: faces with cut, ellipsized or overflowing text across ALL 3,395 live face specs at 340 and 430 widths
       Meter: automated layout measurement script over every spec (fit computation), plus 40 rendered spot checks
       Must: 0
       Plan: 0
Q-7603 Tag: Performance.Swipe (it's slow)
       Scale: dropped frames while tapping through 30 Stories slides, ≥50% of them faces, web production build at 390×844
       Meter: performance trace, 3 runs
       Must: no worse than before the change
       Plan: fewer drops (no image decode)
Q-7604 Tag: Performance.Data
       Scale: face-image requests made while browsing 30 face cards
       Meter: network log
       Must: 0
       Plan: 0
Q-7605 Tag: Access.Contrast
       Scale: lowest text contrast ratio on any panel, both themes
       Meter: computed from the rendered colours
       Must: ≥ 4.5:1
       Plan: ≥ 7:1 for the term
Q-7606 Tag: Reliability.NoRegression
       Scale: failing journeys from phases 63, 66, 73a and 75
       Meter: e2e_tester
       Must: 0
       Plan: 0
```
