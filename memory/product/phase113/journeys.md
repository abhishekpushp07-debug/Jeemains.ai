# Phase 113 journeys: Match launch quality

superseded: none.

- id: JRN-11301
  steps: Open the W12 audit report and budget_ledger.md.
  expected: Every JEE set has a verdict (ok, fixed or quarantined), and the spend is ≤ $13.

- id: JRN-11302
  steps: Play a round on 3 chapters that had rewritten tiles or fixed fact ids.
  expected: The tiles read correctly, the round works, and the goldens stay 86/86.

- id: JRN-11303
  steps: Look at the ∞ Match bubble, the setup tabs with counts, and the history with New/level badges.
  expected: No badge covers any name, pill or tab label.

- id: JRN-11304
  steps: Open Match for the first time on a fresh guest, then open it again.
  expected: The 3-card guide shows once and can be skipped. The second time, it doesn't show.

- id: JRN-11305
  steps: Turn on Match sounds in settings, play a round, then turn them off.
  expected: Sounds play only when on (off by default). On native, light haptics follow the setting.

- id: JRN-11306
  steps: Play a full round at 4× CPU, then open the results.
  expected: The board holds ≥ 55 fps and the results open in ≤ 400 ms.

- id: JRN-11307
  steps: Submit the same round result twice, and submit an impossible score.
  expected: The duplicate is ignored and the impossible score is rejected. Rewards are granted once.

- id: JRN-11308
  steps: Use resume after a reload, a duel invite, group play and offline practice.
  expected: Everything works as before.
