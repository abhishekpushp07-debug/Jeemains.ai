# Phase 43b: Journeys (pilot, live in preview)

- id: JRN-583
  steps: Open Colleges, open IIT Bombay, and go through every story and tab.
  expected: At least 7 sections with real facts. Rankings show NIRF 2023–2025 rows with years. Placements show % placed and median salary with the NIRF year. About shows Wikidata facts and famous alumni. Admission shows JEE Advanced closing ranks from our Rank data. Every tab shows its source, and every section has an "Official website" link to iitb.ac.in. Sections that were richer before (Courses, Fees) are still the earlier ones. Every tab fits one screen, with no vertical scrolling.

- id: JRN-584
  steps: Open NIT Trichy (search "NIT Trichy") and go through every story.
  expected: The existing nit-trichy college is updated, with no second NIT Tiruchirappalli in search or in the list. At least 7 sections with real facts. The Official website link goes to nitt.edu.

- id: JRN-585
  steps: Search "VIT" and open VIT Vellore.
  expected: It is found, and only the Vellore campus. Its type comes from an official source shown in the sources. At least 6 sections with real facts. There are no photos of another VIT campus. Fees show the official fee with its year, or "Not available" with the Official website link.

- id: JRN-586
  steps: Switch to NEET, search "AIIMS Delhi", open AIIMS New Delhi, then open Admission.
  expected: The MCC 2025 R1 Open Seat Quota shows OBC 206 and a separate "OBC-PwD" row (31,622). Every row names MCC as the source, with the round and year. At least 6 sections with real facts. The Official website link goes to aiims.edu.

- id: JRN-587
  steps: In NEET, search "Madras Medical College" and "MMC", then open it.
  expected: It is found by both names. Its type ("Government") comes from an official source. At least 6 sections with real facts, with MCC closing-rank rows where MCC has them.

- id: JRN-588
  steps: Look at the photo stories of all 5 colleges.
  expected: Every photo is sharp (served at 720 px or more), not stretched, of that college's own campus, and credited with author and licence. No two photos of the same place in one college. A college with no free photo shows the honest fallback, never another college's photo passed off as its own.

- id: JRN-589
  steps: Open each of the 5 colleges on a slow phone profile (4× CPU, Fast 3G).
  expected: The cover appears within 1.5 s. Sections load as you reach them. Turning the internet off and reopening a viewed college still works from cache.

- id: JRN-590
  steps: Roll IIT Bombay back one version, open it, then re-import it.
  expected: The rollback shows exactly the earlier page. The re-import brings the pilot page back. All versions are kept.

- id: JRN-591
  steps: Read the pilot report and the cost ledger.
  expected: One row per college with sections, tabs, sourced facts, photos, fees found yes / no, seconds, and AI $0.00. 0 published values without a source.

- id: JRN-592
  steps: Re-run the regression: Home, Colleges home (both streams, the Top rail), search "IITB", Dream, Compare → College world and → Cut off, Rapid Fire, Rank, Chapter Stories.
  expected: All work as before. The API diff shows no change to any non-pilot college. The new pilot colleges sit in list order in their stream's rail.
