# Phase 46: Journeys

- id: JRN-618
  steps: Open IIT Mandi's Campus story.
  expected: No forest, river or other landscape photo. Only photos of the IIT Mandi campus remain, or the honest no-photo fallback.

- id: JRN-619
  steps: Read the batch report for engineering 51–75.
  expected: 25 rows. At least 18 colleges are imported, and each held one gives its reason. AI is $0 on every row. 0 values without a source. The website flag matches the live data.

- id: JRN-620
  steps: Open 5 random imported colleges from 51–75 and look through every story and tab, photos included.
  expected: At least 6 sections with real facts each (5 for a college with no Wikidata item). Rankings with years, and the Official website chip on each section. Photos are of the college's own campus and credited, with no panoramas, events, people, wildlife, landscapes or repeats, or the honest fallback is shown. Every tab fits one screen.

- id: JRN-621
  steps: Search each sampled college's common short name, then open the JEE Top rail.
  expected: The right college comes first, with no duplicates. The rail is in list order up to #75 (held colleges absent).

- id: JRN-622
  steps: Check the new release bundle and the regression (4 saved checks, colleges 1–50, Home, Rapid Fire, Rank, Chapter Stories, Dream, API diff).
  expected: All imported colleges are in the bundle and no test-marked college. A second scratch load changes nothing. Everything passes with 0 page errors, and non-batch colleges are unchanged.
