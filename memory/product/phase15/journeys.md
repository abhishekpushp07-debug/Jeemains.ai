# Phase 15 journeys · Student shell sheets → tokens

Cumulative with phases 1–14 (JRN-1..141 stay valid).

- id: JRN-142
  steps: Run colour_map.py check for Phase 15 rows.
  expected: 0 Phase 15 rows still literal (kept rows listed with reasons).

- id: JRN-143
  steps: Load landing in dark mode with a cold cache; screenshot the first paint.
  expected: Navy, no near-black flash.

- id: JRN-144
  steps: Walk landing, Home (TEST student), /exams hub, a section list, series hub, /my-days, Mission, Dream, Rank, a guide page, PYQ page at 390 and 1440 px, light and dark.
  expected: Header navy in dark; active nav royal blue; buttons royal blue; danger royal red; live/today orange with dark text; boxes ± 2 px of before (except Mission tiles); testids equal.

- id: JRN-145
  steps: Open the Mission card at 390 and 1440 px.
  expected: The 3 tiles sit evenly in one row (or an even 3-column grid); no orphan tile.

- id: JRN-146
  steps: Run the contrast walk on those screens.
  expected: Body text ≥ 4.5 : 1; no white text on orange or gold.

- id: JRN-147
  steps: Re-measure speed (median of 3); count CSS bytes of the main bundle.
  expected: Speed within +5 %; CSS gzip not larger than +3 % vs Phase 14.
