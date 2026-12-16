# Phase 43a: Free-facts engine (code only, no AI writing)

Version: phase-43a. Program: [colleges_program/plan.md](../colleges_program/plan.md). Cost rules: [colleges_program/cost_plan.md](../colleges_program/cost_plan.md), top section "OWNER DECISIONS" (binding). Builds on Phase 42 ([report_42c.md](../phase42/report_42c.md), section "OPEN" items 1–9).

## Goal
Turn the Phase 42 pocket runner into the **free-facts engine**: every tab of a college is filled by code templates from free, official or open sources (NIRF, Wikidata, our Rank data, MCC, official fee documents, Commons). No model writes any text. Cost per college is $0 (hard cap $0.50). The engine never duplicates a college, never downgrades content that is already live, and runs batches of 25 in the background with a numbers-only report.

43a proves the engine with **dry runs only**. Real imports of the 5 pilot colleges are Phase 43b. Speed gate and production data path are Phase 43c.

## CTO decisions (binding for this phase)
- **No AI at all in 43a.** The cost ledger and the $0.50 cap stay, but no AI fallback is wired. It is added later only if the pilot proves an essential gap that code cannot close.
- **Matching:** merge only on evidence, never on a guess. Same city plus at least one strong key (NIRF institute id, Rank-data institute name, official website domain).
- **MCC PwD:** a category's closing rank counts non-PwD candidates only. PwD candidates get their own rows ("OBC-PwD", "SC-PwD"…), the way MCC publishes horizontal PwD reservation. Documented in `research/MCC.md`.
- **Photos:** variety first. Different subjects, at most 1 photo per sub-place, the college's own Commons category first.
- **Pilot set (used for dry runs here, imported in 43b):** IIT Bombay (eng #3), NIT Tiruchirappalli (eng #9), VIT Vellore (eng #16), AIIMS New Delhi (med #1), Madras Medical College, Chennai (med #16, a state government college).

## Functional requirements
### Matching the 44 "needs match" entries
- REQ-1034 [always] The system shall settle each "needs match" engineering entry as "matched" (an existing id) or "new", with its evidence recorded in the list file.
- REQ-1035 [unwanted] If an entry's evidence is not conclusive, then the system shall keep it "needs match" with the reason written next to it.
- REQ-1036 [always] The list validator shall report 0 entries that share an id with a different college.

### Wikidata extras
- REQ-1037 [always] The Wikidata fetcher shall read founder, motto, campus area, number of students and the English one-line description, each with the item URL as its source.
- REQ-1038 [always] The Wikidata fetcher shall list up to 6 famous alumni ("educated at" this college), ranked by Wikipedia sitelink count, each with the person's Wikidata URL as source.
- REQ-1039 [unwanted] If a person has no English Wikipedia article, then the system shall leave that person out of the alumni list. (interpreted)
- REQ-1040 [always] The Wikidata fetcher shall list the college's fests and clubs that exist as Wikidata items, each with its item URL. (interpreted)

### NIRF
- REQ-1041 [always] The NIRF fetcher shall read the college's 2023, 2024 and 2025 ranks in every NIRF category it appears in (Overall, Engineering / Medical, Research, University).
- REQ-1042 [always] The NIRF data-sheet reader shall add % placed (placed ÷ graduated, per programme), sponsored research projects with their amount, and patents, each with the data-sheet URL and year.

### Fees (official documents only)
- REQ-1043 [always] The system shall store group-level official fees (IIT tuition, NIT tuition, MCC fee lists for central and deemed medical colleges) with the document URL and academic year.
- REQ-1044 [always] A Fees tab built from a group-level fee shall say which group it applies to, for example "Same for all IITs". (interpreted)
- REQ-1045 [unwanted] If no official fee is found for a college, then its Fees section shall show "Not available" with the "Official website" link.

### Photos
- REQ-1046 [always] The photo picker shall choose up to 4 photos of different subjects, with at most 1 photo per sub-place (for example a research park) and no near-duplicates.
- REQ-1047 [always] The photo picker shall rank files from the college's own Commons category above search hits.

### Templates and sections
- REQ-1048 [state] While a college's official website is known, every published section of that college shall show an "Official website" link to its official domain.
- REQ-1049 [always] The engine shall fill About, Rankings, Courses, Admission, Fees, Placements, Opportunities, Campus Life, Campus and Contact through code templates from fetched values only.
- REQ-1050 [unwanted] If a section has no real facts, then the engine shall hide that section.
- REQ-1051 [always] The engine shall take a new college's type from Wikidata "instance of" (for example "deemed university"), with its source.
- REQ-1052 [unwanted] If no official or structured source gives the type, then the engine shall hold the college with the reason "type unknown".
- REQ-1053 [always] A medical Admission tab shall show each category's closing rank from non-PwD candidates only.
- REQ-1054 [always] A medical Admission tab shall show PwD closing ranks as separate rows named like "OBC-PwD".

### Safety
- REQ-1055 [unwanted] If a college already has a published section from earlier content, then the engine shall keep that section live unless its new draft carries at least as many sourced facts. (interpreted)
- REQ-1056 [unwanted] If an entry is "needs match", then the engine shall not import it.
- REQ-1057 [always] The engine shall put zero model-written words into any college.
- REQ-1058 [always] Phase 43a shall run real colleges only as dry runs (no writes to live college data). (interpreted)

### Batch mode and cost
- REQ-1059 [event] When `pocket <list> <a>-<b>` is run, the system shall process every college in that range in the background, one at a time.
- REQ-1060 [unwanted] If a batch is stopped, then re-running it shall resume at the first unfinished college.
- REQ-1061 [unwanted] If one college fails or is held, then the batch shall record the reason and continue with the next college.
- REQ-1062 [always] The batch shall write a numbers-only report: per college, sections live, tabs, sourced facts, photos, held reasons, AI calls, $ cost and seconds.
- REQ-1063 [always] The cost ledger shall record every college's AI $ spend, with a hard stop at $0.50 per college.

### No regressions
- REQ-1064 [always] Everything live today shall keep working: the 382 colleges' plain URLs, the Phase 40/41 viewer, Home, Rapid Fire, Rank, Chapter Stories, Dream and Compare.

## Quality requirements
```
Q-410  Tag: Trust.NoFakeFacts (breaks: trust)
       Scale: draft values without a source URL
       Meter: dry runs on the 5 pilot colleges + 5 others (mixed eng / med, incl. one 151–200 band college)
       Must: 0
       Plan: 0
Q-411  Tag: Cost.PerCollege (breaks: money)
       Scale: AI $ per college in the cost ledger
       Meter: ledger after the 10 dry runs and one 25-college dry batch
       Must: <= 0.50
       Plan: 0.00
Q-412  Tag: Data.NoDuplicates (breaks: trust)
       Scale: list entries matched to the wrong college or a second copy of an existing one
       Meter: list validator + manual spot check of 10 settled entries in the report
       Must: 0
       Plan: 0
Q-413  Tag: Content.Coverage (breaks: "looks empty")
       Scale: sections with real facts per pilot college (dry run)
       Meter: batch report on the 5 pilot colleges
       Must: >= 6 engineering, >= 5 medical
       Plan: >= 8 engineering, >= 7 medical (estimate)
Q-414  Tag: Looks.PhotoVariety (breaks: cosmetic)
       Scale: photos of the same sub-place / near-duplicates among one college's picks
       Meter: dry runs on IIT Madras, IIT Bombay, NIT Trichy, VIT
       Must: <= 1 per sub-place, 0 near-duplicates
       Plan: 4 different subjects where Commons has them
Q-415  Tag: Ops.BatchSpeed (breaks: "it's slow")
       Scale: minutes for a 25-college dry batch
       Meter: `pocket engineering_top200 1-25 --dry`, timed once
       Must: <= 60
       Plan: <= 15 (estimate)
Q-416  Tag: Data.NoLoss (breaks: "it lost my stuff")
       Scale: live colleges or fields changed or lost
       Meter: API diff before / after against the 42c snapshot
       Must: 0
       Plan: 0
Q-417  Tag: Trust.Fit (breaks: cosmetic)
       Scale: tabs failing fit41 after the "Official website" link is added
       Meter: numbers-only QA (qa.py) on IIT Bombay, test-engineering, test-medical, test-v3 at 340×720 and 390×844, light and navy
       Must: 0
       Plan: 0
```
