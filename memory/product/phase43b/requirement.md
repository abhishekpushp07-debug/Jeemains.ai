# Phase 43b: 5-college pilot, live in preview

Version: phase-43b. Builds on [phase43a](../phase43a/requirement.md) and its [report](../phase43a/report.md). Cost rules: [colleges_program/cost_plan.md](../colleges_program/cost_plan.md) "OWNER DECISIONS".

## Goal
The free-facts engine's first real colleges. Five colleges go **live in the preview** (not production) with free official facts only, $0 AI, every tab fitting one screen. They are IIT Bombay (eng #3), NIT Tiruchirappalli (eng #9), VIT Vellore (eng #16), AIIMS New Delhi (med #1) and Madras Medical College, Chennai (med #16). The pilot measures coverage, time and cost, so batches 44–59 can run the same way.

## CTO decisions (binding)
- **Types from an official source, never a guess.** A small curated file `data/colleges/types_official.json` holds a type only with the official URL that states it. Examples: the UGC list of deemed universities, or the college's own home page saying "Deemed to be University u/s 3 of the UGC Act" for VIT. For Madras Medical College, the NMC college list or the Tamil Nadu DME page saying "Government". The engine reads this file before Wikidata. Robots.txt and refusals are respected as always.
- **Fees from official documents only:** at most **one official fee page or PDF per college** (or per group, e.g. JoSAA / an IIT's own fee notice), on an official domain, robots-allowed. Its URL is recorded in `data/colleges/fee_sources.json` and read by `research.net` with the source and academic year. This is not a crawl. If no such document is found or it is refused, the fee stays "Not available" with the Official website link.
- **Never-downgrade stays:** IIT Bombay's and NIT Trichy's richer earlier sections stay live where they carry more sourced facts.
- **Photos** go through the existing picture pipeline (licence re-check → thumb / 720 / 1080 WebP + blur → object storage → credit). Never hot-linked.
- **Preview only.** Production delivery is Phase 43c.
- **No AI.** The ledger must show $0 for all 5.

## Functional requirements
- REQ-1065 [always] The engine shall publish the 5 pilot colleges into the preview database as new versions, keeping all earlier versions.
- REQ-1066 [always] The engine shall read a new college's type from `types_official.json` before Wikidata, with the official URL as its source.
- REQ-1067 [unwanted] If neither source gives a type, then the engine shall keep the college held as "type unknown".
- REQ-1068 [always] The engine shall read a college's fees only from the official document listed for it in `fee_sources.json`, with its URL and academic year.
- REQ-1069 [unwanted] If the listed fee document is refused or missing, then the Fees section shall show "Not available" with the Official website link.
- REQ-1070 [always] Each pilot college's photos shall be stored in object storage with their licence and author credit.
- REQ-1071 [always] Each published section of a pilot college shall show the "Official website" link (IIT Bombay included).
- REQ-1072 [always] The 3 new pilot colleges (VIT, AIIMS New Delhi, Madras Medical College) shall be found by search under their common names ("VIT", "AIIMS Delhi", "Madras Medical College", "MMC").
- REQ-1073 [always] The 3 new pilot colleges shall appear in their stream's Colleges home in list order.
- REQ-1074 [event] When a pilot college is rolled back, the system shall bring its previous live version back exactly.
- REQ-1075 [always] The pilot shall write a numbers-only pilot report: per college, sections live, tabs, sourced facts, photos, fees found yes / no, AI $, seconds.
- REQ-1076 [always] Everything else live today shall stay unchanged: the other 377 base colleges, Home, Rapid Fire, Rank (incl. Compare → College world), Chapter Stories, Dream.

## Quality requirements
```
Q-418  Tag: Trust.NoFakeFacts (breaks: trust)
       Scale: published values without a source URL, across the 5 pilot colleges
       Meter: script over the live preview data of the 5
       Must: 0
       Plan: 0
Q-419  Tag: Trust.Fit (breaks: cosmetic)
       Scale: failing tabs (fit + contrast)
       Meter: qa.py numbers-only on all 5, at 340×720 and 390×844, light and navy
       Must: 0
       Plan: 0
Q-420  Tag: Content.Coverage (breaks: "looks empty")
       Scale: live sections with real facts per college
       Meter: pilot report
       Must: >= 7 for IIT Bombay and NIT Trichy, >= 6 for VIT, >= 6 for each medical college
       Plan: >= 9 engineering, >= 8 medical (estimate)
Q-421  Tag: Cost.PerCollege (breaks: money)
       Scale: AI $ per college
       Meter: cost ledger
       Must: <= 0.50
       Plan: 0.00
Q-422  Tag: Speed.ColdOpen (breaks: "it's slow")
       Scale: ms from tapping a pilot college to its cover rendered (mobile web, 4× CPU slowdown, Fast 3G)
       Meter: browser timing, 3 runs each on IIT Bombay and AIIMS New Delhi
       Must: <= 1500
       Plan: <= 800 (estimate)
Q-423  Tag: Speed.CoverPayload
       Scale: KB gzip of the cover payload
       Meter: measure on all 5
       Must: <= 8
       Plan: <= 4
Q-424  Tag: Looks.Photos (breaks: cosmetic)
       Scale: pilot photo tabs with a blurry (< 720 px served), stretched, wrong-campus or duplicate-place picture
       Meter: numbers from the picture pipeline + photo report (sizes, sub-place, category)
       Must: 0
       Plan: 0
Q-425  Tag: Data.NoLoss (breaks: "it lost my stuff")
       Scale: non-pilot live colleges / fields changed
       Meter: API diff before / after
       Must: 0
       Plan: 0
```
