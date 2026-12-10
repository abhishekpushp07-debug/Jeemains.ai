# Phase 18 journeys · Component colours: JS, charts, PDF, share picture

Cumulative with phases 1–17 (JRN-1..158 stay valid).

- id: JRN-159
  steps: Run colour_map.py check for Phase 18 rows.
  expected: 0 remaining; kept rows with reasons.

- id: JRN-160
  steps: Open the analysis and series insights charts (bridge TEST data) at 390 and 1440 px; toggle light/dark without reload.
  expected: Subjects in their colours; charts recolour on toggle; legends label every series.

- id: JRN-161
  steps: Generate the A4 PDF report for a TEST attempt; render page 1 to a picture.
  expected: NeetLive palette (royal blue headings/actions, royal red wrong, green correct, teal soft grounds, navy text); no pink, no JeeLive red.

- id: JRN-162
  steps: Generate the result share picture and the series share picture with the long preview host and with a short host (e.g. neetlive.ai via configuration in a test).
  expected: NeetLive palette; the address line fits fully inside both pictures in both cases.

- id: JRN-163
  steps: Run the raw-hex guard test over chart components.
  expected: Passes; a scratch raw-hex insert makes it fail.

- id: JRN-164
  steps: Walk Home, Mission, Rank, studio and admin Matched / Score 200 / Levels screens light and dark; contrast walk; speed; JS size.
  expected: No JeeLive red or baby pink; ≥ 4.5 : 1; speed ≤ +5 %; JS ≤ +1 %.
