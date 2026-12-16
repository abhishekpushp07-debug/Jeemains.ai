# Phase 47: Journeys

- id: JRN-623
  steps: Open the Campus story of IIT Delhi and of University of Hyderabad.
  expected: No people, award events, single trees, plant shots, tree-lined roads, dim rooms or notice boards. Only clear campus-place photos remain, or the honest no-photo fallback.

- id: JRN-624
  steps: Read the batch report for engineering 76–100.
  expected: 25 rows. At least 18 colleges are imported, and each held one gives its reason. AI is $0 on every row. 0 values without a source. The website flag matches the live data.

- id: JRN-625
  steps: Open 5 random imported colleges from 76–100, plus 2 random colleges from 1–75, and look through every story and tab, photos included.
  expected: At least 6 sections with real facts each (5 for a college with no Wikidata item). Rankings with years, and the Official website chip on each section. Every photo is a clear, credited photo of the college's own campus, or the honest fallback is shown. Every tab fits one screen.

- id: JRN-626
  steps: Search each sampled college's common short name, then open the JEE Top rail.
  expected: The right college comes first, with no duplicates. The rail is in list order up to #100 (held colleges absent).

- id: JRN-627
  steps: Check the new release bundle and the regression (saved checks, colleges 1–75, Home, Rapid Fire, Rank, Chapter Stories, Dream, API diff).
  expected: All imported colleges are in the bundle and no test-marked college. A second scratch load changes nothing. Everything passes with 0 page errors. Nothing outside the batch and the planned re-pick changed.
