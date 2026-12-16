# Phase 43a: Journeys (mostly CLI + API, one small UI change)

- id: JRN-571
  steps: Settle the 44 "needs match" engineering entries, then run the list validator.
  expected: Every entry is "matched" or "new" with its evidence written in the list, or still "needs match" with a written reason. NIT Tiruchirappalli (#9) is matched to nit-trichy, not iiit-trichy. DTU (#30) is matched to dtu-delhi, not igdtuw-delhi. BITS Pilani (#11) is matched to bits-pilani. The validator says OK with 0 shared ids.

- id: JRN-572
  steps: Dry-run the engine on IIT Bombay (engineering #3).
  expected: The draft has NIRF ranks for 2023–2025 in at least 2 categories, % placed and research / patent numbers with the data-sheet year, Wikidata facts (founder, motto, campus area, students) where Wikidata has them, up to 6 famous alumni each with a source, an IIT tuition fee marked as the same for all IITs with an official document source, and an "Official website" link (iitb.ac.in) on every section. 0 values without a source. Ledger: 0 AI calls, $0.

- id: JRN-573
  steps: Dry-run the engine on AIIMS New Delhi (medical #1).
  expected: The MCC 2025 R1 Open-seat OBC closing rank comes from non-PwD candidates (in the low hundreds, not 31,622). PwD closing ranks appear as separate rows such as "OBC-PwD". Fees come from an official fee list with its year, or show "Not available" with the official website link. 0 values without a source.

- id: JRN-574
  steps: Dry-run the engine on IIT Madras (engineering #1) and look at the photo picks in the report.
  expected: At most 1 photo of the IITM Research Park. Up to 4 photos of different subjects, no near-duplicates, all free-licence with author credit, own-category files first.

- id: JRN-575
  steps: Dry-run the engine on VIT Vellore (engineering #16, a new college).
  expected: Its type comes from Wikidata "instance of" with the item URL as source. A section with no facts is hidden. Fees show "Not available" with the official website link unless an official fee document is found.

- id: JRN-576
  steps: Dry-run the engine on NIT Tiruchirappalli (engineering #9) and Madras Medical College (medical #16).
  expected: NIT Trichy is no longer held as "needs match" and its draft targets nit-trichy. Madras Medical College gets a type from a structured source or is held with "type unknown". Each has at least 6 (engineering) / 5 (medical) sections with real facts, or the report says exactly which facts were missing.

- id: JRN-577
  steps: Dry-run the engine on one college from the 151–200 band with little public data.
  expected: Sections with no facts are hidden. No tab is empty, no placeholder or made-up text appears, and the report lists what is "Not available".

- id: JRN-578
  steps: Run `pocket engineering_top200 1-25 --dry` in the background, stop it after a few colleges, then run it again.
  expected: The second run resumes at the first unfinished college and does not redo finished ones. A held entry is recorded with its reason and the batch continues. The numbers-only report has one row per college (sections, tabs, facts, photos, held reason, AI calls, $, seconds). The ledger has one line per college, all $0. The whole batch takes no more than 60 minutes.

- id: JRN-579
  steps: In a scratch database, run the engine on IIT Bombay, which already has published sections from earlier content, then roll it back.
  expected: Each earlier section stays live unless the new draft carries at least as many sourced facts. Empty ("coming soon") sections are filled. Rollback brings the earlier version back. All versions are kept. Live preview data is untouched.

- id: JRN-580
  steps: Try to import a "needs match" entry and an entry with no known type, without --dry.
  expected: Both are refused with their reasons. No college is created or changed.

- id: JRN-581
  steps: Open IIT Bombay, test-engineering and test-medical in the college viewer and look at each section.
  expected: Every published section shows an "Official website" link. Tapping it opens the official site and does not move to the next tab. Numbers-only QA: 0 failing tabs at 340×720 and 390×844, light and navy.

- id: JRN-582
  steps: Re-run the Phase 42 regression: API diff, Home, Colleges home, search "IITB", Dream, Compare, Rapid Fire, Rank, Chapter Stories, full backend suite.
  expected: Plain URLs identical for all 382 live colleges (only the planned additions differ). Every screen works as before. The full backend suite passes.
