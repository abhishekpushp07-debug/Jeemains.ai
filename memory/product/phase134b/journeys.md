# Phase 134b journeys: NEET Match writer (owner's Anthropic key)

superseded: none (P134's 111 sets stay live unless a new set replaces them).

- id: JRN-13451
  steps: With ANTHROPIC_API_KEY missing or out of credit, start the writer.
  expected: It pauses with a clear status ("Anthropic key missing / credit khatam"). No Emergent call is made, and $0 is booked.

- id: JRN-13452
  steps: With a funded key, run the writer.
  expected: The calibration is logged first and meets its bars. Chapters are then written one by one and checkpointed. The status line shows spent / cap / chapters done, and the run stops at the $40 cap.

- id: JRN-13453
  steps: Read coverage.md.
  expected: Live sets per level for every NEET chapter. Chapters below the round minimum are marked "Coming soon". Coverage is ≥ 70 %.

- id: JRN-13454
  steps: Root reviews 40 random live NEET sets.
  expected: At most 1 has a wrong pair, two-fit, fragment or vague anchor. Every source_quote is verbatim in a verified NEET card.

- id: JRN-13455
  steps: NEET Home and the Match APIs without the dev override.
  expected: "Match · Soon" still shows, and NEET sessions are refused (portal OFF).

- id: JRN-13456
  steps: Run the goldens, a JEE Match round and the JEE set counts check.
  expected: 86/86, the JEE round plays as before, and the JEE counts are unchanged.

- id: JRN-13457
  steps: Revert the release, then re-apply it.
  expected: The exact counts come back. Quarantined sets are kept.
