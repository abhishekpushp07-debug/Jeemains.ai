# Phase 133a journeys: web route split + lighter glass

superseded: none.

- id: JRN-13301
  steps: Load the production web export fresh (empty cache) on a 4× CPU, fast-3G profile.
  expected: The JS fetched before Home paints is ≤ 560 KB br. Home paints and works. Other screens load when opened, with no blank or error flash.

- id: JRN-13302
  steps: Open each deep link directly: /rank-neet-chances, /colleges, a chapter page, /match, /battles, /settings and a story.
  expected: Each opens as before. Back goes where it used to. Dev routes stay blocked in production mode.

- id: JRN-13303
  steps: Open Home, Subject, Colleges, Match setup, Quiz arena, Rank (and Meri chances), Me, Stories and Formula, in light and dark, at 390 px and 673 px.
  expected: They look the same as before (pixel review). Tap → paint is not slower than before on any screen.

- id: JRN-13304
  steps: Run the Speed Score A/B in the same hour.
  expected: The new build scores at least as high as before.

- id: JRN-13305
  steps: Play a JEE RF round, a JEE Match round and a Battles Replay, and use NEET Rank "Meri chances".
  expected: Everything works as before. The full suite, goldens and bundlecheck are green.
