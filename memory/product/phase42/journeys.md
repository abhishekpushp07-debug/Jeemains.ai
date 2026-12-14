# Phase 42: Journeys (mostly CLI + API, with a little UI)

- id: JRN-558
  steps: Import a v3 fixture with all 12 sections and tabs at their limits.
  expected: It is accepted. In the viewer every tab fits (fit41: 0 failing).

- id: JRN-559
  steps: Import a v3 file with a band tab of 4 points, a caption of 80 chars, a table of 7 rows, and a fact tab without sources.
  expected: Each bad tab is held with its reason. The rest of the college goes live.

- id: JRN-560
  steps: Open IIT Bombay, NIT Trichy, RVCE (v1), test-engineering / test-medical (v2) and the v3 fixture in the viewer.
  expected: All render through `fields.ts` the same as before (v1/v2), and v3 natively.

- id: JRN-561
  steps: Open a college; watch the network.
  expected: First the cover payload (≤ 8 KB gzip), then sections only as the viewer reaches them (current + next).

- id: JRN-562
  steps: Import the same v3 file with a changed fee, then `--rollback <id>`.
  expected: v2 of the college goes live, then the rollback brings v1 back live. All versions are kept.

- id: JRN-563
  steps: Run `pocket engineering_top200 1` and `pocket medical_top200 1`.
  expected: Drafts for #1 of each list, pre-filled with NIRF rank and data-sheet facts, Wikidata facts, Rank-data closing ranks (engineering) and photo candidates with licences. Every pre-filled value has a source and unknowns are empty. Check, import into preview and the QA sheet all run, with a report.

- id: JRN-564
  steps: Validate both list files.
  expected: 200 entries each, in the documented order, each with a source. Ambiguous ones are marked "needs match". No duplicate ids.

- id: JRN-565
  steps: Run the link checker on all live colleges' sources and Updates.
  expected: A report of dead or non-official links. Nothing is silently dropped.

- id: JRN-566
  steps: Search Colleges for "IITB", "aiims delhi", "cmc vellore", "kgmu".
  expected: The right colleges are found (where present) within 50 ms on device.

- id: JRN-567
  steps: Scroll Colleges home quickly through 400+ rows (import the list ids as base stubs in a test DB, or use a test-marked large fixture).
  expected: Smooth, with no blank gaps beyond a frame and no page errors.

- id: JRN-568
  steps: Run the ranking refresh hook with a fake "NIRF 2026" file on a test college.
  expected: Only the rankings section changes, as a new version.

- id: JRN-569
  steps: Run backup export + verify; then try any write via the public API.
  expected: The archive verifies. There are no public write routes.

- id: JRN-570
  steps: Re-run Phase 40/41 checks, Dream, Compare, Cut off / Rank links.
  expected: All pass and nothing live changed.
