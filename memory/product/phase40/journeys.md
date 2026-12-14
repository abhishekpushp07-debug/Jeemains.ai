# Phase 40: Journeys

Data: IIT Bombay, NIT Trichy and RVCE (v1 read as stories) plus test-engineering and test-medical. Use touch emulation where gestures are needed.

superseded: JRN-521 (info cards scroll vertically) is replaced by JRN-535 and JRN-536.

- id: JRN-533
  steps: Open test-engineering → tap the Campus ring.
  expected: The viewer opens on Campus tab 1 of N. Segment bars show N segments. The photo is full-bleed with caption and credit.

- id: JRN-534
  steps: Tap right 3 times, then tap left once.
  expected: Each tap moves one tab forward or back instantly (≤ 100 ms) with no stutter. The bars and "tab n / N" follow.

- id: JRN-535
  steps: Go to Rankings, Fees and Admission and try to scroll up or down on every tab.
  expected: Nothing scrolls. Each tab's content fits the screen at 340×720. Long content appears as extra tabs.

- id: JRN-536
  steps: On a tab, wait without touching.
  expected: It stays for 60 s and then moves to the next tab. On the last tab it cube-turns to the next section.

- id: JRN-537
  steps: Press pause, wait 70 s, press play. Hold the screen 5 s, release.
  expected: Nothing advances while paused or held, and the timer resumes after.

- id: JRN-538
  steps: Swipe left, then swipe right.
  expected: A horizontal cube turn to the next section, then back. There is never vertical movement.

- id: JRN-539
  steps: In Updates tap an item; in Contact tap Call / Mail / Website / Map.
  expected: The action runs (link opens) and the tab doesn't change.

- id: JRN-540
  steps: Watch the first 3 sections, close (swipe down), reopen the college.
  expected: The viewer resumes at section 4. Rings 1–3 on the cover are grey.

- id: JRN-541
  steps: Reach the last section's end tab.
  expected: Dream, Compare, Cut off dekho and Agla college all work.

- id: JRN-542
  steps: Turn on Reduce Motion and swipe between sections.
  expected: A cross-fade, no cube turn.

- id: JRN-543
  steps: View test-medical fully, go offline, reopen test-medical, then open a college not viewed before.
  expected: test-medical opens from cache with its photos. The new one shows the glass error with Retry.

- id: JRN-544
  steps: View 5 colleges fully one after another.
  expected: No slowdown; memory stays within budget.

- id: JRN-545
  steps: Open Chapter Stories (Laws of Motion), Home Stories, Colleges home, Dream, Compare, and Cut off from a cover.
  expected: All behave exactly as before (iteration_38/46/48 checks pass).
