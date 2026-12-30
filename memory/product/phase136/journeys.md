# Phase 136 journeys: NEET Match round 3 (Emergent key, $40)

superseded: none. P134b journeys stay valid. JRN-13451 (Anthropic-only pause) was already replaced by the Emergent path in P134b.

- id: JRN-13601
  steps: Read the writer's status line during and after the run.
  expected: It shows spent / $40 / chapters done / live sets / playable chapters. The final spent is ≤ $40, and OpenAI + Anthropic spend is $0.

- id: JRN-13602
  steps: Simulate an Emergent budget or balance error on one call.
  expected: The writer pauses with "Universal Key balance low", books $0 for that call, and resumes from the same chapter checkpoint.

- id: JRN-13603
  steps: Read evidence.md.
  expected: It shows the pilot (Sonnet 5.5 vs Opus 5.5 writer: $ spent, live sets, live sets per $, winner) and the checker calibration (caught %, two-fit, good flagged %), and the calibration meets its bars.

- id: JRN-13604
  steps: Read coverage.md.
  expected: Every NEET chapter shows live sets per level, marked playable (≥ 9) or "Coming soon". The totals by subject match the database.

- id: JRN-13605
  steps: Independent review of 40 random live NEET sets (new ones weighted ≥ 30 of 40).
  expected: At most 1 has a wrong pair, two-fit, fragment, non-NCERT trivia or vague anchor. Every source_quote is verbatim in a verified card of that chapter. Anchors are ≤ 24 characters and tiles ≤ 28.

- id: JRN-13606
  steps: Play 3 NEET Match rounds in a playable Botany chapter and in a playable Zoology chapter (dev override if the portal is OFF).
  expected: The board shows 3–4 anchors from the same chapter, no reviewed sibling pair together, every tile fits on the board, and the round scores correctly.

- id: JRN-13607
  steps: Open NEET Home and Match without the dev override.
  expected: If the gate is met, Match is ON, only playable chapters can start, and the rest show "Coming soon". If the gate is not met, "Match · Soon" shows and NEET sessions are refused.

- id: JRN-13608
  steps: Try to start a NEET Match on a "Coming soon" chapter through the API.
  expected: A clear refusal (4xx with a message), never a 500 and never a short or empty board.

- id: JRN-13609
  steps: Run the goldens, a JEE Match round and the JEE counts check.
  expected: 86/86. The JEE round plays as before, and the JEE counts are unchanged (4,088 published).

- id: JRN-13610
  steps: Revert the round-3 release, then re-apply it.
  expected: The exact counts come back each way, and the quarantined sets are kept.
