# Phase 14 journeys · The red-meaning map

Cumulative with phases 1–13 (JRN-1..135 stay valid).

- id: JRN-136
  steps: Re-run the colour scan; compare with COLOUR_MAP.csv.
  expected: Every literal has a row; 0 rows with class unknown or no target.

- id: JRN-137
  steps: Pick 15 rows at random that came from JeeLive reds; open each file:line.
  expected: Each class (brand-action vs danger-wrong) matches what the element does; the reason column explains it.

- id: JRN-138
  steps: Check 06 §5 rows against the CSV.
  expected: Every guide row is covered.

- id: JRN-139
  steps: Read app-theme.css for the new tokens; run tokens_light / tokens_dark.
  expected: New tokens present in light and dark; existing tokens 0 differences.

- id: JRN-140
  steps: Read the Phase 15–18 work lists.
  expected: Counts per file; totals equal the CSV row counts per phase.

- id: JRN-141
  steps: List changed files; open landing and Home light + dark.
  expected: Only app-theme.css (additive), scripts, memory; screens look exactly as after Phase 13.
