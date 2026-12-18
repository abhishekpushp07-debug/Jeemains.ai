# Phase 108 journeys · shared chapter language + real Rank API

- id: JRN-596
  steps: Read the checksum record, then scan every public route, the build folder and the page sources for card text, answers or explanations.
  expected: The package checksums match (90/90), and 0 card answers or explanations are reachable publicly.
- id: JRN-597
  steps: Run chapter_crosswalk_iso108.
  expected: 82/82 NeetLive chapters have a primary app key or a written reason, 84/84 app chapters are reachable, and split chapters resolve by topic (e.g. a projectile question → Physics|Kinematics, a circular-motion question → Physics|Circular Motion).
- id: JRN-598
  steps: A TEST student finishes a NEET paper on a disposable DB, then opens the analysis, solutions, my/chapters and the chapter-test catalogue.
  expected: Every chapter row shows the unchanged `chapter` plus `app_chapter` and `app_chapters`. The screens look identical to before.
- id: JRN-599
  steps: Pull feed v1 records that carry chapters.
  expected: The same additive fields appear. The Witcircle byte-diff shows only these declared fields as differences.
- id: JRN-600
  steps: With a stand-in app server that serves the real paths and headers, open Rank and run marks→rank, then predict, college, branch and compare.
  expected: Each request carries X-WC-Build: 1, X-WC-Type neet.12 (neet.11 for class 11) and X-JL-Relay. The answers are shown exactly as served, with AIR / state / UT rank labels as typed and the sources credited. 0 DB writes of rank data.
- id: JRN-601
  steps: The stand-in answers 423 SOON for the college tools.
  expected: The college tools show "jaldi aa raha hai" while marks→rank still works.
- id: JRN-602
  steps: The stand-in is down or slow, then the address and key are unset, then the owner's Rank switch is Off.
  expected: Each case shows a calm state. The student is never signed out and there are no repeated retries. When the address and key are unset or the switch is Off, 0 requests are sent.
- id: JRN-603
  steps: Inspect a rank request sent to the stand-in.
  expected: Only tool inputs are present (marks / percentile, category, state, state rank, class type). No phone, PIN, name or session.
- id: JRN-604
  steps: Read the contract docs.
  expected: app_chapter / app_chapters, the crosswalk and the 3 questions for the app team are documented.
- id: JRN-605
  steps: Full regression (guards, e1_tests, smoke104, app_api_parity_iso107, witcard_iso105, owner_sync_iso106, site_flags_real_iso107, JeeLive suites, A/B, yarn build).
  expected: All green, speed ≤ +5 % and JeeLive unchanged.
