# Phase 12 journeys · Light tokens

Cumulative with phases 1–11 (JRN-1..121 stay valid).

- id: JRN-122
  steps: Run the token script: parse app-theme.css (light) and index.css and compare with the 06 §3 light table.
  expected: 0 differences; token names unchanged except the added .exam-color-neet-ug.

- id: JRN-123
  steps: Diff app-theme.css / index.css against the Phase 11 commit for fonts, radius, spacing, type scale, z-index, motion, --success*, --review*.
  expected: 0 changes in those.

- id: JRN-124
  steps: List files changed in this phase.
  expected: Only app-theme.css, index.css, the browser-bar colour source, tests, memory.

- id: JRN-125
  steps: Read TOKENS.md contrast table.
  expected: Every body-text pair ≥ 4.5 : 1, large text ≥ 3 : 1.

- id: JRN-126
  steps: Open landing, Home (TEST student), a section list, /owner-login, /super-admin at 390 and 1440 px, light mode.
  expected: Primary buttons and active nav in royal blue; soft grounds baby pink; no layout change (boxes ± 2 px, same testid count); pictures indexed beside the before-pictures.

- id: JRN-127
  steps: Read the browser-bar meta colour at runtime in light mode.
  expected: The light value from the single source.

- id: JRN-128
  steps: Re-measure speed (median of 3).
  expected: Within +5 % of SPEED_BASELINE.md.
