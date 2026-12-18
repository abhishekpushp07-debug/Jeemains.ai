# Phase 112 journeys · Quiz button → NEET Rapid Fire

- id: JRN-630
  steps: With both addresses empty, open NeetLive Home, the header and the bottom tabs on desktop, iPhone and Android.
  expected: The Quiz / Rapid Fire button is hidden everywhere, exactly as today.
- id: JRN-631
  steps: With the arena value set (in a test build only) to the testing host's `…/api/arena?exam=neet`, a signed-out visitor taps Quiz on desktop.
  expected: The arena opens at `…?exam=neet&class=12` in the same tab.
- id: JRN-632
  steps: A signed-in TEST student with class_level 11, then dropper, then null, taps Quiz.
  expected: The class is 11, then dropper, then 12. Nothing else appears in the URL.
- id: JRN-633
  steps: Repeat on an Android user agent with the Play Store value empty, then with it set.
  expected: Empty: the browser arena opens. Set: the Play Store link opens, as on JeeLive. There is never an App Store button.
- id: JRN-634
  steps: Run the JeeLive-profile unit tests.
  expected: JeeLive's links are unchanged.
