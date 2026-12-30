# Phase 138 journeys: Wit Cards chapter chooser, tabs and chapter strip

superseded: any journey where opening Wit Cards from Home goes straight to a card without choosing a chapter.

- id: JRN-13801
  steps: As a JEE student with no reading history, open Wit Cards from Home.
  expected: The chapter chooser shows first, with Physics / Chemistry / Maths tabs and chapters grouped Class 11 / Class 12, each with its card count. No card shows until a chapter is picked.

- id: JRN-13802
  steps: In the chooser, switch to Chemistry and pick "The d- and f-Block Elements".
  expected: The viewer opens on that chapter's first card. The header says "Chemistry · Class 12 / The d- and f-Block Elements · 1/<total>".

- id: JRN-13803
  steps: Read up to card 17, close the viewer, open Wit Cards from Home again.
  expected: The chooser shows "Continue: The d- and f-Block Elements · 17/<total>" at the top. Tapping it opens card 17.

- id: JRN-13804
  steps: Inside the viewer, tap the "Chapter" tab at the top.
  expected: A sheet opens over the cards with the subject sub-tabs and the vertical chapter list, and the current subject and chapter are selected.

- id: JRN-13805
  steps: In the sheet, switch the subject to Physics and pick a chapter.
  expected: The sheet closes, the viewer shows that Physics chapter at its saved position, and the horizontal strip now lists Physics chapters with this one highlighted.

- id: JRN-13806
  steps: Scroll the horizontal chapter strip and tap another chapter.
  expected: The viewer switches to that chapter at its saved position, and the strip highlight and the progress bar update.

- id: JRN-13807
  steps: Tap "Agla chapter".
  expected: The next chapter opens and the strip highlight moves to it.

- id: JRN-13808
  steps: Open Wit Cards from a chapter page (or a deep link to a chapter).
  expected: No chooser. That chapter opens directly, with the tab row and the strip present.

- id: JRN-13809
  steps: Find a chapter with no visible cards in the chooser and tap it.
  expected: It is greyed with "Soon" and does not open.

- id: JRN-13810
  steps: As a NEET student, open the chooser.
  expected: It shows the app's NEET subject tabs and NEET chapters only.

- id: JRN-13811
  steps: View the chooser, the tab row and the strip in light and dark mode, on a phone-size and a large (unfolded) screen.
  expected: The static glass look matches the rest of the app (no live blur, no decorative motion), text is readable and tap targets are ≥ 44 px.

- id: JRN-13812
  steps: Tap "Is chapter ka Rapid Fire" and "Open card" from the viewer.
  expected: Both work as before.

- id: JRN-13813
  steps: On Match's first screen (JEE), tap the Chemistry subject card.
  expected: The chapter chooser opens at once on Chemistry, and its Class 11 / 12 chapter list is fully readable with nothing covering it.

- id: JRN-13814
  steps: On Match's first screen, tap the red "Select chapter" button.
  expected: The chooser opens with every subject as sub-tabs. Choosing 3 chapters across 2 subjects shows "3 chapters chosen" back on the first screen, and the Play button becomes active.

- id: JRN-13815
  steps: With no chapter chosen, tap "Pick a chapter to play".
  expected: The chooser opens. Nothing starts without a chapter.

- id: JRN-13816
  steps: Scroll Match's first screen to the bottom on a phone-size screen and on the unfolded Fold7 size.
  expected: The Level / Play dock never covers the chapter list or any text, and no text shows through the dock.

- id: JRN-13817
  steps: Use Quick Match, Challenge a friend, Join with code and Recent rounds after choosing chapters.
  expected: They work as before. Each chapter keeps its level.
