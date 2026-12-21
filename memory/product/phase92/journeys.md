# Phase 92 journeys: content factory + JEE Physics

- id: JRN-9201
  steps: Open GET /api/match/v1/catalog.
  expected: All 29 JEE Physics chapters list a set count above 0 and a content_ceiling.

- id: JRN-9202
  steps: Open the factory report.
  expected: Per Physics chapter it shows coverage, sets per band (L1–30, L31–70, L71–100), content_ceiling, traps, Q↔A pairs, rejects by reason, and $ spent. The median coverage is at least 60%.

- id: JRN-9203
  steps: For every Physics chapter, deal a game at level 20 and at level 50 with the engine.
  expected: L20 deals a full 3-anchor cap in 29/29 chapters. L50 deals a full 4-anchor cap in at least 24/29; any shortfall is listed with its reason.

- id: JRN-9204
  steps: Pick 10 random sets per chapter and check each fact against its source card and quote.
  expected: At least 97% of facts are correct, stated in the source, and fit only their anchor. Every fact has a verbatim quote and a live source id.

- id: JRN-9205
  steps: Run the gates over every stored Physics tile.
  expected: 0 schema, lint or tile-fit failures. Every tile fits 4 lines at ≥12 px at 340 and 430 widths.

- id: JRN-9206
  steps: Inspect the stored trap pairs.
  expected: Each has a correction line of 100 characters or fewer, and none has a fact that is true of both anchors.

- id: JRN-9207
  steps: Rerun the factory on a finished chapter.
  expected: $0 is spent (all cache hits) and the stored sets are unchanged.

- id: JRN-9208
  steps: Run a factory batch with a budget declared below its estimate.
  expected: The run is refused before any paid call.

- id: JRN-9209
  steps: Check the wc_spend ledger for match-jee-phy.
  expected: The total is $12 or less and matches the factory report.

- id: JRN-9210
  steps: Inspect supervisor and processes while the factory runs; set a hold.
  expected: Exactly one wc_matchfac process. The hold stops it at a checkpoint with exit 76, and it resumes from that checkpoint without repeating paid work.

- id: JRN-9211
  steps: Download /api/match/v1/packs/{chapter} for three Physics chapters, then play 200 Python sims per band on each.
  expected: Each pack has a version hash. The sims show 0 orphans, frozen games, games over 1,000 moves or rescues under 5.

- id: JRN-9212
  steps: Open GET /api/match/v1/sets?chapter=jee-phy-11-laws-of-motion.
  expected: The pilot sets are still present, or replaced only by verified sets, with no unexplained drop over 20%.

- id: JRN-9213
  steps: Use the app normally: Home Stories rings, a Chapter Story, the Important deck, Rapid Fire, Rank, Colleges, /match-lab.
  expected: Everything works as before; Match stays invisible to students.
