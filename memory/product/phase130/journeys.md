# Phase 130 journeys: Delhi + rank engine + college catalog

superseded: none.

- id: JRN-13001
  steps: As a NEET student, pick Delhi with an AIR and a category.
  expected: Delhi is ON, labelled "MCC · Delhi quota (DU / GGSIPU) · AIR", with rounds R1 → final and a source line per row. Values match the official MCC rows (full-row check, 0 mismatches).

- id: JRN-13002
  steps: Pick Kerala or Tamil Nadu with only an AIR in the profile.
  expected: No fit band compares the AIR with a KEAM or TN merit rank. Kerala offers the official lookup. Tamil Nadu shows "Apna Tamil Nadu merit rank daalo" with an input.

- id: JRN-13003
  steps: Pick each ON state with an AIR (and a state rank where asked).
  expected: Fit bands appear only between same-type ranks. The state's own category names are shown, mapped from the profile category. A state without an equivalent category shows all its categories with no default pick (interpreted).

- id: JRN-13004
  steps: In any ON state, use the quota, course and round filters.
  expected: The groups are as printed, MBBS/BDS filter correctly, rounds are ordered R1 → final with the final marked, and missing rounds show "Not published".

- id: JRN-13005
  steps: Open the marks ↔ AIR table.
  expected: Only official printed points with their source, no fitted curve, no interpolated values.

- id: JRN-13006
  steps: Call GET /api/rank/neet/state/meta, and the current app's existing state calls.
  expected: Meta lists 12 states + Other with flag, rank type, body, link and rounds. The existing calls return the same shape and values as before (contract tests pass). A repeat call with its ETag returns 304.

- id: JRN-13007
  steps: From a Bihar row (e.g. Patna Medical College), a Kerala row and a Tamil Nadu row, open the college.
  expected: Each opens a names-only college page (no logo/photo box) with that state's quota rows by round, quota and category, plus the source line.

- id: JRN-13008
  steps: Read phase130/evidence.md.
  expected: Catalog coverage 100 % of served state-row colleges. The fuzzy match review sample shows 0 wrong merges. 0 silent unmatched rows. The Delhi full-row check has 0 mismatches. The value snapshot diff is 0.

- id: JRN-13009
  steps: Open existing college pages (IITs, NITs, AIIMS) and use JEE Rank and the MCC-only flow.
  expected: Exactly as before.
