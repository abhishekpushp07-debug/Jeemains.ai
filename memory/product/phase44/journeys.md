# Phase 44: Journeys

- id: JRN-605
  steps: Compare NIT Trichy with IIT Bombay.
  expected: NIT Trichy shows its established year (1964), with no "—". Every other Compare row looks as before.

- id: JRN-606
  steps: Read the batch report for engineering 1–25.
  expected: 25 rows. At least 18 colleges are imported. Each held college gives its reason (needs match, type unknown or check failed). AI is $0 on every row. 0 values without a source.

- id: JRN-607
  steps: Open 5 random imported colleges from the batch and go through every story and tab.
  expected: At least 6 sections with real facts each. Rankings with years, Admission closing ranks from our Rank data, and an Official website link on each section. Photos are sharp, credited, of the college's own campus and of different places. Every tab fits one screen.

- id: JRN-608
  steps: Search "IITD", "IIT Madras", "IIT Kharagpur" and "NIT Surathkal".
  expected: Each finds the right college first, with no duplicates.

- id: JRN-609
  steps: Open Colleges home (JEE) and look at the Top rail.
  expected: The imported colleges appear in list order (IIT Madras #1, IIT Delhi #2, IIT Bombay #3 …).

- id: JRN-610
  steps: Open IIT Bombay, NIT Trichy and VIT (pilots inside 1–25).
  expected: Same or richer than after 43b. Nothing is downgraded.

- id: JRN-611
  steps: Look at the new release bundle's manifest.
  expected: It includes every imported batch college, with no test-marked college. A second load into a scratch database changes nothing.

- id: JRN-612
  steps: Re-run the regression (4 saved checks, Home, Rapid Fire, Rank, Chapter Stories, Dream) and the API diff.
  expected: All pass with 0 page errors. Non-batch colleges are unchanged.
