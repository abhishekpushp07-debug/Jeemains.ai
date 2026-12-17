# Phase 62-UI: Important cards in glossy blood red (UI pocket)

Version: phase-62ui. Owner request (17 Dec 2026, Hinglish): "Wit cards feature me important card ke tab ko Blood gloss red kro aur length to breadth ka ek diagonal ray bna kr 1st diagonal to 2nd diagonal le jao. Also important cards ko design ko sundar kro. Presentable side border, segmenting tabs etc. Also Blood Red use kro for heading and a beautiful tab line."

Scope is the Important surfaces only: the **Important tab** on the subject screen (`src/witcards/SubjectScreen.tsx`, testID `subject-important-open`) and the **Important deck** (`app/cards/important.tsx`, `Deck`, `CardFace`, `PowerSheet`, `Balloon`). **Chapter Stories (`ChapterViewer`, `WitCardView`) must not change** (owner: keep stories as originally built). The physics content rollout (backend) runs in parallel and is not touched.

## Decisions (binding)
- **Blood red, glossy:** base `#8A0B12`, light edge `#C3141F`, deep `#5C0509`; gloss = a vertical gradient (light top → deep bottom) plus a soft white top highlight (≈ 18 % opacity). White text and icon on the tab; contrast ≥ 4.5 : 1.
- **Diagonal ray (the tab):** a thin, soft white light ray laid along the tab's first diagonal (top-left → bottom-right, spanning length × breadth) that **swings to the second diagonal** (top-right → bottom-left) and back, pivoting on the tab's centre, clipped to the tab's rounded shape. About 2.4 s each way with a short rest, eased, on the native driver; static when the phone's reduce-motion is on.
- **Important deck design:**
  - **Segmented tabs** at the top: Physics · Chemistry · Maths · Biology, each with its saved count; switching changes the deck in place (same screen).
  - **Tab line:** a blood-red glossy underline indicator that slides smoothly under the active tab (width matches the label).
  - **Side border:** each Important card gets a glossy blood-red accent border on its left edge (a vertical ribbon, ≈ 5 px, gradient, rounded) and a fine blood-red hairline frame.
  - **Headings in blood red:** the card title, and the section headings in the Power sheet (More, Exam shortcut, Insight, Example, Trap, Source) are blood red; their body colours stay as they are. On the navy theme use the light edge `#E0303B` so headings stay readable.
  - Empty state for a subject with no saved cards: a short line plus a blood-red "Open chapters" button.
- No change to swipe behaviour (right = next, left = previous), the ⭐ / Power balloons' function, stars data, or any other screen.

## Functional requirements
- REQ-1289 [always] The Important tab on each subject screen shall be glossy blood red with white text.
- REQ-1290 [state] While the subject screen is shown, the Important tab shall show a light ray swinging between its two diagonals.
- REQ-1291 [state] While the phone's reduce-motion setting is on, the ray shall stay still.
- REQ-1292 [always] The Important deck shall show segmented subject tabs with saved counts and a sliding blood-red tab line.
- REQ-1293 [event] When the student taps a subject tab, the deck shall switch to that subject's Important cards on the same screen.
- REQ-1294 [always] Each Important card shall show a glossy blood-red left border and a blood-red title.
- REQ-1295 [always] The Power sheet's section headings shall be blood red.
- REQ-1296 [always] Chapter Stories, swipe gestures and stars data shall stay unchanged.

## Quality requirements
```
Q-591  Tag: Looks.Contrast
       Scale: text / background contrast on the red tab and red headings (light and navy)
       Meter: computed from colours
       Must: >= 4.5 : 1
       Plan: >= 7 : 1 for body-size text
Q-592  Tag: Speed.Ray
       Scale: dropped frames per second while the ray animates (production web export, 4× CPU)
       Meter: browser trace, 10 s
       Must: <= 2
       Plan: 0
Q-593  Tag: Trust.NoChange
       Scale: differences in Chapter Stories screens and swipe / star behaviour
       Meter: screenshots + existing checks
       Must: 0
       Plan: 0
Q-594  Tag: Looks.Owner
       Scale: owner's score for the new Important look
       Meter: human
       Must: >= 85 / 100
       Plan: >= 95 / 100
```
