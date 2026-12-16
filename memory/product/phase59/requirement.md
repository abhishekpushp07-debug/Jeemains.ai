# Phase 59: Wit Cards v2: Inshorts-style cards, Tinder swipe, Important, Power sheet

Version: phase-59. Owner (16 Dec 2026): "Wit Card must look beautiful; it is very important for us." The look and interaction come first. Content and figures at scale are Phase 60+ (the figure and content engine, piloted on 1 chapter). This phase uses the existing 40 witcard.v1 cards (4 chapters) and the existing data, star marks and offline cache. Everything else in the app is untouched.

## Owner decisions (16 Dec 2026)
- **Layout like Inshorts:** the top half of the card is the figure, and the bottom half is the title + the core text.
- **Swipe like Tinder:** a horizontal throw with a slight rotation and spring. **Right = next card, Left = previous card.**
- **⭐ Important button** on every card: a cute, glossy "balloon" style button that glows softly (never harsh). Tapping it saves the card to an **Important** section (the existing `fav_cards` mark, guest-first, synced). The Important section opens the saved cards in the same viewer.
- **Power button** on every card, in the same balloon style. Tapping it opens a glass sheet with the card's **Exam shortcut**, **Insight** and **Example**, plus **Trap** when the card has one. Each has its section colour (shortcuts in green, Phase 34c).
- **Figures:** as many as possible. Free sources first, AI (Nano Banana) only if free fails, $100 total limit. That is Phase 60. In this phase the figure slot shows the card's code-drawn diagram (witcard.v1 `diagram`) or, if none, a beautiful subject-hue placeholder. Never empty.
- **"Witcircle"** is JEELIVE's new name. Its GitHub repo (`Jeemains.ai`, branch `App`) stays the source for Rank, Rapid Fire and quiz data (Phase 33 sync). Nothing changes there.

## CTO decisions (binding)
- **The figure area is half the card height** (49–52 %). The text area holds the title (≤ 2 lines) and the core (≤ 4 lines) and never scrolls. A formula is pre-rendered SVG, as today.
- **Swipe feel:** follows the finger. Release past 30 % of the width or a fast flick → the card flies out with a rotation of up to ±12° and the next card rises from behind (a scale-up from 0.94). Otherwise it springs back. At the first or last card, a soft rubber-band.
- **60 fps on small Android phones:** Reanimated + Gesture Handler on the UI thread. Only 3 cards are mounted (previous, current, next). Figures prefetch 2 ahead. Haptic tick on change (native).
- **Balloon buttons:** a glossy round pill with a soft inner highlight and a gentle glow when active, in the Water / Liquid Glass look. The ⭐ fills with a tiny pop when saved. No harsh neon, no shaking.
- **Progress:** "n / N" plus a thin progress line. The subtopic filter chips stay (existing). The deck still opens at the first unseen card.
- **Accessibility:** buttons ≥ 44 px, labels for screen readers. Left / right arrow buttons appear on web (and for a11y) besides swipe.
- **Card format v2 (backward compatible):** v1 plus optional `figure` (`{key, kind: "free" | "ai" | "diagram", credit, licence, source_url}`) and `example`. v1 cards keep working.

## Functional requirements
- REQ-1241 [always] A Wit Card shall show its figure in the top half and its title and core text in the bottom half, without scrolling.
- REQ-1242 [event] When the student swipes a card right, the viewer shall show the next card.
- REQ-1243 [event] When the student swipes a card left, the viewer shall show the previous card.
- REQ-1244 [unwanted] If a swipe is released short of the threshold, then the card shall spring back.
- REQ-1245 [event] When the student taps ⭐ Important, the system shall save the card to the Important section (guest-first, synced) and show the button as saved.
- REQ-1246 [always] Home's subject / deck area shall offer an Important section that opens all saved cards in the viewer.
- REQ-1247 [event] When the student taps the Power button, the viewer shall open a sheet with the card's Exam shortcut, Insight, Example and Trap (whichever the card has).
- REQ-1248 [state] While a card has no figure, the figure area shall show its code-drawn diagram, or else a subject-hue placeholder.
- REQ-1249 [always] The viewer shall keep only the previous, current and next cards mounted and prefetch figures 2 ahead.
- REQ-1250 [always] Cards shall support format v2 (`figure`, `example`) while v1 cards keep working.
- REQ-1251 [always] Rank, Rapid Fire, Colleges, Stories, Home's layout and the JEELIVE sync shall stay unchanged.

## Quality requirements
```
Q-559  Tag: Looks.Beautiful (owner: "very important")
       Scale: owner's score for the card look and feel on his phone
       Meter: owner (human)
       Must: >= 85 / 100
       Plan: >= 95 / 100
Q-560  Tag: Speed.Swipe
       Scale: frames over 16.7 ms during a swipe (p95) and ms from release to the next card settled
       Meter: harness on the production export, 4× CPU, 30 swipes
       Must: <= 2 dropped frames per swipe, settle <= 350 ms
       Plan: 0 dropped, <= 250 ms
Q-561  Tag: Trust.Fit
       Scale: cards whose text area overflows or clips
       Meter: all 40 cards at 340×720 and 390×844, light and navy
       Must: 0
       Plan: 0
Q-562  Tag: Data.Marks
       Scale: Important saves lost or duplicated across guest → sign-in merge and offline → online
       Meter: browser check (save 5 offline, sign in, check)
       Must: 0
       Plan: 0
Q-563  Tag: Device.Memory
       Scale: JS heap growth after 100 swipes
       Meter: Chrome performance memory
       Must: <= 10 MB
       Plan: <= 5 MB
Q-564  Tag: A11y.Targets
       Scale: buttons under 44 px or without a label
       Meter: script
       Must: 0
       Plan: 0
```
