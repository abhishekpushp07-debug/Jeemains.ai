# Phase 125 journeys: official file intake

superseded: none.

- id: JRN-12501
  steps: Open phase125/register.md and register.json.
  expected: All 58 official URLs are listed. Each one is either fetched (method, bytes, pages, SHA-256, 2025 confirmed) or failed with the reason for each of the 3 methods.

- id: JRN-12502
  steps: Pick 5 fetched files, download them from Object Storage and hash them.
  expected: The SHA-256 equals the register. Each file opens unchanged.

- id: JRN-12503
  steps: Scan every stored derivative.
  expected: No candidate names or roll numbers.

- id: JRN-12504
  steps: Look for any aggregator URL among the sources.
  expected: None. The aggregator values appear only in the internal hints table.

- id: JRN-12505
  steps: Use NEET Rank in preview.
  expected: Unchanged from before this phase.
