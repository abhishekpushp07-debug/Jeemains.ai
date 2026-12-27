# Phase 124 journeys: content perfection

superseded: none.

- id: JRN-12401
  steps: Open the content_health report after the release.
  expected: At least 35 of the 42 NEET chapters (Plan: all 42) have ≥ 20 live verified RF questions. Every new question links to its source Wit Card.

- id: JRN-12402
  steps: Check 10 random new NEET questions against their source cards.
  expected: The fact matches the card, there is exactly one correct option, and the explanation is drawn from the card.

- id: JRN-12403
  steps: Open the BITSAT and Stories verdict reports and the ledger.
  expected: Every processed item has a verdict, spend is within each cap, and no story slide shows a broken formula.

- id: JRN-12404
  steps: Play a NEET RF round in a previously thin chapter, a BITSAT round, and open 3 Formula stories.
  expected: The rounds fill without repeats, nothing quarantined appears, and the stories render.

- id: JRN-12405
  steps: Revert each release, then re-apply it. Run integrity/bundlecheck.
  expected: Exact counts both ways. ALL EQUAL.
