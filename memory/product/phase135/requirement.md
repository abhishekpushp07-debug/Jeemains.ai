# Phase 135: Performance audit — find what the student is actually waiting for, fix the biggest confirmed cause

Version: phase-135 (30 Dec 2026). Owner's brief: act as a senior performance engineer, measure the real app in a local production build with representative data, audit 8 sources of wasted time, rank the findings, fix the highest-impact confirmed bottleneck first, and show before/after numbers under identical conditions.

Builds on P133a/b/c (web Speed Score ~60, repeat visit ~2.4 s, 5 of 12 screens ≤ 600 ms; granular web chunking rejected twice; Home's own screen is 364 DOM nodes). P133 mostly worked on the front end. This phase audits the **whole path**: taps, API calls, server work, database queries, response bytes and renders. Product rules: [overview.md](../overview.md). The P133b one static look stands.

## Ground rules
- Preview only. Nothing published. Production is never measured or load-tested. Witcircle is not touched. No secret or `.env` edits.
- No AI calls (no LLM spend) anywhere in this phase.
- "Local production build" = the exported production web build served the way production serves it (`:3000`) plus the backend in production mode settings where safe (dev routes off for the measured paths). The dev bundle (`:3001`) is never used for timings.
- Same conditions for every before/after pair: same build mode, same data, same lab device profile (the P133 India-mid profile: 4× CPU slowdown + the same network profile), same cache state (cold and warm measured separately), same hour, background content lanes `wc_postgate` and `wc_vrepass` paused during every measurement window and restarted after. Record load average for each window.
- The database is MongoDB, so query plans use `explain("executionStats")` (the Mongo equivalent of EXPLAIN ANALYZE).
- Load tests (k6 or an equivalent) run only against the preview backend on localhost, never against any public URL.

## Functional requirements
- REQ-13501 [always] The system shall measure at least these 8 candidate journeys before any change (interpreted): cold first open → Home usable; repeat open → Home usable; Home → Rapid Fire start → first question readable; answer a question → next question shown; NEET "Meri chances" → result list shown; Colleges list → one college page; JEE Match start → board shown; Stories ring → first slide.
- REQ-13502 [always] The system shall record for each journey: wall time per run (≥ 5 runs, median; p95 where ≥ 20 runs), number of API requests, bytes per response, server time per endpoint, database queries per request, and React commits on the screen.
- REQ-13503 [always] The system shall name the slowest important journey as the one with the largest median wait on the core study loop or first open, and state the user-facing moment the student waits for (interpreted).
- REQ-13504 [always] The system shall audit N+1 queries by counting database queries per request for lists at 3 sizes (for example 10, 50, 200 items).
- REQ-13505 [always] The system shall audit indexes by running `explain("executionStats")` on the filters behind the measured journeys.
- REQ-13506 [always] The system shall recommend an index only when the plan shows a collection scan or docsExamined far above nReturned on a query the measured workload actually runs.
- REQ-13507 [always] The system shall audit sequential work by listing awaited operations in the measured endpoints and app start, marking each one independent or dependent.
- REQ-13508 [always] The system shall audit repeated work by counting identical reads or calculations within one request and across one journey.
- REQ-13509 [always] The system shall audit unnecessary renders with the React Profiler (or the existing commit counter) on the measured screens.
- REQ-13510 [always] The system shall audit the initial JavaScript bundle by listing modules shipped at first load that the first screen does not use, with bytes.
- REQ-13511 [always] The system shall audit API response size by comparing, for every endpoint in the measured journeys, the fields and records returned against the fields and records the screen displays.
- REQ-13512 [always] The system shall audit early resource loading by listing resources fetched before first paint that the first screen does not need.
- REQ-13513 [always] The system shall produce a ranked findings table with, per finding: journey, evidence (numbers), likely user impact, estimated effort, correctness risk, confirmed or suspected.
- REQ-13514 [always] The system shall fix the highest-impact confirmed finding first, as its own pocket with a same-conditions A/B.
- REQ-13515 [optional] Where further confirmed findings have low correctness risk, the system shall fix up to 2 more, each as its own pocket with its own A/B (interpreted).
- REQ-13516 [unwanted] If a pocket's A/B shows no improvement beyond the baseline run-to-run spread, then the system shall drop that pocket and keep the files under `phase135/dropped/`.
- REQ-13517 [unwanted] If a pocket makes any other measured journey slower beyond noise, then the system shall drop that pocket.
- REQ-13518 [always] The system shall return the same results after every kept change: identical response content for the fields screens use, the same questions and answers served for the same seed, the same scores, coins and ranks.
- REQ-13519 [always] The system shall keep data freshness: any new cache uses a lifetime no longer than the data's existing refresh rule, and content updates still show on the next app open.
- REQ-13520 [always] The system shall keep permissions: personal routes stay `private, no-store`, and no cache key can serve one student's data to another.
- REQ-13521 [unwanted] If a new index is added, then the system shall create it through the app's existing index setup with a build that does not block reads.
- REQ-13522 [always] The system shall use representative data: the real preview content, plus seeded heavy-user test accounts marked `perf135` (for example about 3,000 answers, 200 battles, 50 saved colleges) (interpreted).
- REQ-13523 [event] When the phase closes, the system shall delete every `perf135` test account and its data. No failure mode beyond "report the count deleted".
- REQ-13524 [always] The system shall keep the look, both light and dark modes, URLs, deep links, offline behaviour and the service worker unchanged.
- REQ-13525 [always] The system shall not retry granular web chunking unless new evidence is shown first in the findings table.
- REQ-13526 [always] The system shall write `phase135/evidence.md`: the journey timings, the ranked findings table, each change, before/after individual runs with median (and p95 where useful), query counts, response sizes, and the remaining bottleneck.

## Quality requirements
```
Q-13501  Tag: Speed.SlowestJourney
         Scale: median ms of the chosen slowest journey, same conditions
         Meter: lab harness, ≥ 5 interleaved runs per side
         Must: faster by more than the baseline run-to-run spread, and ≥ 15 % (estimate)
         Plan: ≥ 35 % faster (estimate)
Q-13502  Tag: Server.Endpoint
         Scale: p95 ms of the fixed endpoint(s), local k6 (or equivalent) on localhost, 20 VUs for 60 s (estimate)
         Meter: load tool, same data, 2 runs per side
         Must: not worse than before
         Plan: ≥ 30 % lower p95 (estimate)
Q-13503  Tag: DB.QueriesPerRequest
         Scale: database queries per request for the fixed list at 10 / 50 / 200 items
         Meter: Mongo command counter
         Must: does not grow with list size where an N+1 was fixed
         Plan: constant
Q-13504  Tag: Correctness.Results
         Scale: differences in screen-used fields between before and after responses, same inputs
         Meter: response diff script + full backend suite + golden vectors
         Must: 0
         Plan: 0
Q-13505  Tag: Security.Permissions
         Scale: personal responses that are publicly cacheable or served across students
         Meter: header check + two-account cross check
         Must: 0
         Plan: 0
Q-13506  Tag: Look.Regression
         Scale: look changes in the light + dark pixel review of the measured screens
         Meter: shots harness
         Must: 0
         Plan: 0
Q-13507  Tag: Freshness
         Scale: minutes a content change takes to appear on the next app open
         Meter: change one test record, reopen
         Must: no longer than before the phase
         Plan: same
```
