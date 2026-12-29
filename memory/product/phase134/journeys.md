# Phase 134 journeys: NEET Match content (portal OFF)

superseded: none.

- id: JRN-13401
  steps: As a NEET student, open NEET Home.
  expected: Still "Match · Soon" exactly as before. No NEET Match entry is reachable, and the API refuses NEET Match sessions while the portal is OFF.

- id: JRN-13402
  steps: In preview with the dev Match override (dev routes only), open a NEET Match round for a Botany, a Zoology, a Physics and a Chemistry chapter.
  expected: Each round deals NEET sets of the chosen chapter, the board plays to the result screen, and every pair matches its source Wit Card.

- id: JRN-13403
  steps: Read the coverage report.
  expected: Live sets per level for every NEET chapter across the 4 subjects. Chapters below the minimum are marked "Coming soon". Coverage is ≥ 60 %.

- id: JRN-13404
  steps: Review 40 random live NEET sets.
  expected: At most 1 has a wrong pair or two tiles that both fit. Every tile's source text is in its source card.

- id: JRN-13405
  steps: Run the golden vectors and a JEE Match round, and check the JEE Match set counts.
  expected: 86/86, the JEE round plays as before, and the JEE live/quarantined/retired counts are unchanged.

- id: JRN-13406
  steps: Revert the release, then re-apply it.
  expected: The exact counts come back. Quarantined sets are kept and never served.

- id: JRN-13407
  steps: Read the ledger and evidence.md.
  expected: Spend ≤ $12 with the calibration results, and the reserve untouched. integrity118 + bundlecheck118 are ALL EQUAL.
