# Phase 75 journeys: ruby logo

Supersedes from phase73a: **JRN-7302** (the splash showed the orb on the aurora and settled into the Quiz portal) and **JRN-7303** (Reduce Motion fade, now restated below).
superseded: [JRN-7302, JRN-7303]

- id: JRN-7501
  steps: Cold-open the web app in dark system mode, then again in light mode.
  expected: The first paint is the gold-glow logo with the ruby "Witcards" lettering and the small "WITCARDS" caption. There's no navy or white flash before it, and the orb splash no longer appears.

- id: JRN-7502
  steps: Watch the splash hand off to Home.
  expected: Within 600 ms the ruby word glides and shrinks into the Home header logo, while the gold glow dissolves into the dark (or light) theme background. There's no jump, flash or double logo at the end.

- id: JRN-7503
  steps: Cold-open with Reduce Motion emulated.
  expected: A plain fade of about 300 ms from the splash to Home.

- id: JRN-7504
  steps: Cold-open straight onto the exam chooser as a first-time user, and separately via a deep link (e.g. /cards/important).
  expected: The splash fades out in ≤600 ms, and the chooser shows the ruby wordmark.

- id: JRN-7505
  steps: Look at the Home header in dark mode and in light mode on 340, 390 and 430 wide screens, zoomed to 300%.
  expected: The ruby word sits on our glass with no gold background, no orange or white fringe and no rectangle around it. It's sharp, readable and the same height on every load, and the header's other buttons haven't moved.

- id: JRN-7506
  steps: Open the phone + PIN sign-in, forgot PIN and recovery code screens in both themes.
  expected: Each shows the ruby wordmark, crisp and fringe-free, and the forms work exactly as before.

- id: JRN-7507
  steps: Compare the in-app wordmark with the owner's "Witcards" art (phase75/ref/owner_logo_witcards.webp) side by side at 200%.
  expected: Every letter, the swoosh and the ruby/gold colours match the owner's art, with nothing redrawn or regenerated.

- id: JRN-7508
  steps: Check app.json, the web manifest, the browser tab title and the Me screen.
  expected: The name still reads "Wit Cards" everywhere, and the app icon, favicon and PWA icons are still the red orb (byte-identical files).

- id: JRN-7509
  steps: Open Me and the Rank big cards on Home.
  expected: They still show the small orb mark, unchanged.

- id: JRN-7510
  steps: After opening, use Home, a chapter's Stories, the Important deck, Rapid Fire, Rank and Colleges.
  expected: Everything behaves exactly as before, including the Quiz portal liquid animation.

- id: JRN-7511
  steps: Measure cold start (5 loads, median) and the size of the new assets.
  expected: Cold start is no more than 100 ms slower than phase73a, and the new assets total ≤450 KB.
