# Phase 48: Journeys

- id: JRN-628
  steps: Open the Campus story of University of Hyderabad, then of COEP.
  expected: There is no bicycle-on-a-forest-path photo and no notice board. Every photo shows the campus, or the honest fallback is shown. COEP's Main building photo may now be back if the vision check calls it a building.

- id: JRN-629
  steps: Read the cost ledger after the vision pass and the batch.
  expected: Each college row shows its vision calls and $. No college goes over $0.05. AI writes no text anywhere.

- id: JRN-630
  steps: Read the batch report for medical 1–25.
  expected: 25 rows. At least 18 colleges are imported, and each held one gives its reason. 0 values without a source. The report matches the live data.

- id: JRN-631
  steps: Switch to NEET and open 5 random imported medical colleges. Look through every story and tab, Admission and photos included.
  expected: At least 6 sections with real facts each. NIRF Medical ranks with years. Admission shows MCC closing ranks per quota and category, with PwD rows separate, and names the MCC round and year. The type comes from an official source, and the Official website chip is on each section. Photos are of the college's own campus, credited, or the honest fallback is shown. Every tab fits one screen.

- id: JRN-632
  steps: Open AIIMS New Delhi and Madras Medical College.
  expected: Same or richer than after 43b. AIIMS OBC 206 with a separate OBC-PwD row. MMC Open 695.

- id: JRN-633
  steps: In NEET, search "AIIMS Jodhpur", "JIPMER", "CMC Vellore", "MAMC", "KGMU" and "IMS BHU", then open the NEET Top rail.
  expected: Each finds the right college first, with no duplicates. The rail is in list order (AIIMS New Delhi #1, PGIMER / CMC … as the list says), with held colleges absent.

- id: JRN-634
  steps: Check the new release bundle and the regression (saved checks, engineering 1–100, Home, Rapid Fire, Rank, Chapter Stories, Dream, API diff).
  expected: All imported colleges are in the bundle and no test-marked college. A second scratch load changes nothing. Everything passes with 0 page errors. Nothing outside the batch and the planned photo pass changed.
