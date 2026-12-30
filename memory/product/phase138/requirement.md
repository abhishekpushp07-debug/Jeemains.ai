# Phase 138: Wit Cards — choose the chapter first, switch chapter and subject inside the viewer

Version: phase-138 (31 Dec 2026). Owner, with a screenshot of the Wit Cards viewer on the Fold7 (Chemistry · Class 12, The d- and f-Block Elements · 17/40): "Wit cards me card start hone se pehle chapter toh puch lo, and card start hone ke baad bhi tabs do top par. First tab select chapter, jahan vertical list aaye 3 sub tab ke, yani wahan se bhi subject badal sakte aur chapter chun sakte. And horizontal list bhi do, scrollable, Apple water UI wale, taaki scroll karke bhi chapter chun sakte us subject ke."

Reading: "Apple water UI" = Apple's Liquid Glass look. It is built with the app's existing **static glass** (tint, sheen, rim, border, shadow), never live blur and never decorative loops (P133b rule). It ships in the same Android build as the Phase 137 crash fix.

## Functional requirements
- REQ-13801 [event] When a student opens the Wit Cards viewer from an entry that has no chapter (Home, the Wit Cards tab or feed), the system shall first show a chapter chooser before any card (interpreted for the entry points).
- REQ-13802 [always] The chooser shall have subject sub-tabs for the student's exam: JEE = Physics, Chemistry, Maths. NEET uses the same subject tabs the app already uses for NEET elsewhere (interpreted).
- REQ-13803 [always] The chooser shall show the selected subject's chapters as a vertical list grouped Class 11 / Class 12. Each row shows the chapter name, its card count and the student's progress (for example 17/40).
- REQ-13804 [where] Where the student has read cards before, the chooser shall show a "Continue: <chapter> · <n>/<total>" row at the top.
- REQ-13805 [event] When the student picks a chapter, the system shall open that chapter's cards at the student's saved position (first card if new).
- REQ-13806 [event] When the viewer is opened from a specific chapter (a chapter page, a Rapid Fire result, a deep link), the system shall skip the chooser and open that chapter directly.
- REQ-13807 [always] The viewer shall show a top tab row. Its first tab "Chapter" opens the same chooser (subject sub-tabs + vertical list) as a sheet over the cards. The second tab "Cards" is the current deck (interpreted).
- REQ-13808 [always] The viewer shall show a horizontally scrollable strip of the current subject's chapters in the static glass style. The current chapter is highlighted and scrolled into view.
- REQ-13809 [event] When the student taps a chapter in the strip or in the chooser sheet, the system shall switch to that chapter at its saved position, update the header and the progress bar, and close the sheet.
- REQ-13810 [event] When the student changes the subject in the chooser sheet, the system shall update the strip to that subject's chapters.
- REQ-13811 [always] The system shall keep "Is chapter ka Rapid Fire", "Open card", "Agla chapter", the close button, the card design and the reading progress working as now. "Agla chapter" updates the strip highlight.
- REQ-13812 [where] Where a chapter has no visible cards yet, the system shall show it greyed with "Soon" and not open it.
- REQ-13813 [always] The system shall keep the chooser, sheet and strip fast: the chapter list comes from data already on the device (bundled or cached), with no new blocking network call; long lists are virtualised; motion is functional only (≤ 150 ms).
- REQ-13814 [always] The system shall work on the Fold7 outer and inner screens, phones, and the web app, in light and dark mode, with readable touch targets (≥ 44 px).
- REQ-13815 [always] The system shall keep guest limits, saved progress, deep links and existing Wit Cards URLs working.

## Match first screen (owner, 31 Dec, with a screenshot of JEE · Match on the Fold7 outer screen)
Owner: "Match ke first screen par chapters select karna hai pata hi nahi chal raha. Subject par click kare toh chapter wala screen upar aa jana chahiye na, and select chapter ka ek horizontal tab alag se bana do lal colour mein, click kare toh saare subject sub tab mein ho and chapters for selection ho."
The screenshot shows the Level / Play dock at the bottom covering the chapter list ("0 of 75 chapters", "Class 11 …" are visible through the dock). The student cannot tell that a chapter must be picked.
- REQ-13816 [event] When the student taps a subject card on Match's first screen, the system shall open the chapter chooser for that subject at once, with the chapter list fully visible (interpreted: the same chooser component as Wit Cards: subject sub-tabs + Class 11 / 12 vertical list, multi-select as Match allows today).
- REQ-13817 [always] Match's first screen shall show a separate, clearly visible horizontal "Select chapter" button in red. Tapping it opens the chooser with every subject of the exam as sub-tabs and their chapters for selection. It shows the current selection count (for example "3 chapters chosen").
- REQ-13818 [always] The Level / Play dock shall never cover the chapter list. The list ends above the dock, and the dock is opaque enough that no text shows through it.
- REQ-13819 [where] Where no chapter is chosen, the system shall keep "Pick a chapter to play" pointing to the red "Select chapter" button. Tapping "Pick a chapter to play" opens the chooser.
- REQ-13820 [always] The system shall keep Quick Match, Challenge a friend, Join with code, practice rival, Gang War, Cups, Boards, Recent rounds and "each chapter remembers your level" working as now.

## Quality requirements
```
Q-13801  Tag: Speed.Chooser
         Scale: ms from tapping the "Chapter" tab to the chooser list being visible, India-mid lab profile, web production build
         Meter: lab harness, 5 runs, median
         Must: ≤ 300 (estimate)
         Plan: ≤ 150
Q-13802  Tag: Speed.Switch
         Scale: ms from tapping a chapter chip to its first card being visible
         Meter: lab harness, 5 runs, median
         Must: ≤ 600 (estimate)
         Plan: ≤ 300
Q-13803  Tag: Look.Consistency
         Scale: chooser / strip elements that use live blur or decorative animation
         Meter: code review + pixel review in light and dark
         Must: 0
         Plan: 0
Q-13804  Tag: Correctness.Progress
         Scale: chapters whose saved position is lost after switching away and back
         Meter: browser check across 3 chapters
         Must: 0
         Plan: 0
```
