# Phase 36c — Journeys

Requirement: [requirement.md](requirement.md). All earlier journeys stay valid (nothing superseded). Words on every screen are unchanged.

- id: JRN-445
  steps: Fresh device, open the app, reach the sign-in / sign-up screen (light, then navy).
  expected: Glass panel on pearl-aqua (light) or Royal Navy (navy) with hairline rims; same words and buttons as before; "continue as guest" still works and lands on Home.

- id: JRN-446
  steps: Enter phone, open PIN entry, type a wrong PIN, then open Forgot PIN.
  expected: PIN boxes are glass with a luminous focused box; the existing wrong-PIN message shows in the glass error style; Forgot PIN screen has the same finish and still resets the PIN with the new PIN entered twice.

- id: JRN-447
  steps: Open the exam chooser (first run or exam switch) and pick NEET, then switch back to JEE.
  expected: JEE card in pale teal water glass, NEET card in baby-pink + light-teal water glass; selection still switches the exam and Home shows that exam.

- id: JRN-448
  steps: Open the Mission tab.
  expected: Water Glass placeholder with a vector illustration and the existing words; no new buttons or actions.

- id: JRN-449
  steps: Open three different Wit Cards bottom sheets (e.g. Story streak sheet, a study filter or option sheet, a Me settings sheet) and close each by swipe and by tapping outside.
  expected: All three share the same frosted glass sheet with grabber and soft rim; each opens and closes as before.

- id: JRN-450
  steps: Trigger a toast on a Wit Cards screen (e.g. mark a favourite, or copy/share confirmation).
  expected: Glass toast with readable text; dismisses on its own as before.

- id: JRN-451
  steps: As a new guest, open an empty list (e.g. Favourites with none saved, Battles history with none, Colleges with a search that finds nothing).
  expected: A soft vector illustration sits above the existing empty-state words; no bitmap images loaded for it.

- id: JRN-452
  steps: Turn the network off (or block the API) and open a Wit Cards screen that loads data; tap retry after restoring the network.
  expected: Glass error state with the existing words and retry; retry loads the content.

- id: JRN-453
  steps: Throttle the network and open a subject, a chapter and Colleges.
  expected: Glass shimmer skeletons shaped like the coming rows/cards show instead of a bare spinner; content replaces them without a layout jump.

- id: JRN-454
  steps: Turn on Reduce Motion (or Smooth Mode) and repeat JRN-453.
  expected: Skeletons are still glass blocks with no shimmer animation.

- id: JRN-455
  steps: Visit every swept surface at 340x720 and 390x844, JEE and NEET, light and navy.
  expected: 0 cut or overlapping texts; 0 contrast failures; no black text on navy; 0 page errors.

- id: JRN-456
  steps: Open Home, Rapid Fire (play one sprint) and Rank World.
  expected: Light Home, the diamond disc, Rank cards and rings look as in iteration_41; Rapid Fire and Rank screens look exactly as before 36c.
