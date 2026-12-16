# Phase 45: Journeys

- id: JRN-613
  steps: Read the batch report for engineering 26–50.
  expected: 25 rows. At least 18 colleges are imported, and each held one gives its reason. AI is $0 on every row. 0 values without a source. The "Official website on every section" flag matches the live data.

- id: JRN-614
  steps: Open 5 random imported colleges from 26–50 and look through every story and tab, photos included.
  expected: At least 6 sections with real facts each (5 for a college with no Wikidata item). Rankings with years, Admission closing ranks where our Rank data has them, and the Official website chip on each section. Every photo is of the college's own campus and credited, with no panoramas, events, people, wildlife or repeated place. Every tab fits one screen.

- id: JRN-615
  steps: Search each imported college's common short name (for example "IIIT Delhi", "NIT Warangal", "Amrita", "Thapar") and open the JEE Top rail.
  expected: Each finds the right college first, with no duplicates. The rail is in list order up to #50.

- id: JRN-616
  steps: Look at the new release bundle's manifest and double-load it into a scratch database.
  expected: All imported colleges are in it and no test-marked college. The second load changes nothing.

- id: JRN-617
  steps: Re-run the regression (4 saved checks, Home, Rapid Fire, Rank, Chapter Stories, Dream, 1–25 colleges) and the API diff.
  expected: All pass with 0 page errors. Non-batch colleges are unchanged.
