# Phase 44: Engineering colleges 1–25 (first real batch), live in preview

Version: phase-44. Workflow: [colleges_program/batch_workflow.md](../colleges_program/batch_workflow.md). Builds on 43a–c (reports in phase43a/, phase43b/, phase43c/). Cost rules: [colleges_program/cost_plan.md](../colleges_program/cost_plan.md) "OWNER DECISIONS".

## Goal
Engineering top-200 positions 1–25 go live in the preview through the free-facts engine, one college per pocket, run as one background batch. No AI ($0), every value sourced, every tab one screen. The pilots already inside 1–25 (IIT Bombay #3, NIT Trichy #9, VIT #16) are re-checked, never downgraded. At the end, a new release bundle is exported so the batch reaches production on the next Deploy.

## CTO decisions (binding)
- **Pocket 0: Compare "Established —".** Compare must read a college's established year from v3 / engine data when the old v1 fact is missing (NIT Trichy shows "Established —" today). This is the smallest reader change; Compare's look is unchanged.
- **Pocket 1: official type lists in bulk.** Fill `types_official.json` for held colleges from official lists only: UGC's lists of Central / State / Deemed / Private universities, AICTE, NMC. Each entry carries the official URL and the matching line. One download per list, cached, so this costs almost nothing per college. A college still not found stays held "type unknown".
- **Fees:** add a `fee_sources.json` entry only when one official fee page or PDF is found quickly on the college's own domain (or a group document such as an IIT / NIT notice). Otherwise "Not available" + the Official website link. No time sink: at most one search per college.
- **"Needs match" entries in 1–25** stay held unless the evidence settles them.
- **Testing:** the builder's own checks per college (numbers only). One independent e2e at the end on 5 random colleges from the batch plus the regression.

## Functional requirements
- REQ-1093 [always] Compare shall show the established year from the college's newest published data.
- REQ-1094 [unwanted] If no source gives the established year, then Compare shall show "—" as today.
- REQ-1095 [always] The type lookup shall read UGC / AICTE / NMC official lists, each type stored with its official URL and matching line.
- REQ-1096 [event] When the batch `pocket engineering_top200 1-25` runs, the system shall import every non-held college in the range into the preview as a new version.
- REQ-1097 [unwanted] If a college is held (needs match, type unknown, check failed), then the batch shall leave it unimported with its reason in the batch report.
- REQ-1098 [always] Each imported college shall show its photos from object storage with licence and author credit.
- REQ-1099 [always] Each imported college shall be found by search under its common short name (for example "IITD", "IIT Madras", "NIT Surathkal").
- REQ-1100 [always] Each imported college shall sit in list order in the engineering Top rail.
- REQ-1101 [event] When the batch finishes, the system shall export a new release bundle that includes the batch.
- REQ-1102 [always] The batch report shall give per college: status, sections live, tabs, sourced facts, photos, fees found yes / no, AI $, seconds.
- REQ-1103 [always] Everything else live in the preview shall keep working: non-batch colleges unchanged, Home, Rapid Fire, Rank, Chapter Stories, Dream, Compare.

## Quality requirements
```
Q-434  Tag: Trust.NoFakeFacts (breaks: trust)
       Scale: published values without a source URL across the batch
       Meter: Q-418 script over the live data of all imported colleges
       Must: 0
       Plan: 0
Q-435  Tag: Trust.Fit (breaks: cosmetic)
       Scale: failing tabs (fit + contrast)
       Meter: qa.py on every imported college, 340×720 and 390×844, light and navy
       Must: 0
       Plan: 0
Q-436  Tag: Content.Coverage (breaks: "looks empty")
       Scale: live sections with real facts per imported college
       Meter: batch report
       Must: >= 6 each
       Plan: >= 8 median
Q-437  Tag: Ops.BatchYield
       Scale: colleges imported out of 25
       Meter: batch report
       Must: >= 18
       Plan: >= 23
Q-438  Tag: Cost.PerCollege (breaks: money)
       Scale: AI $ per college
       Meter: cost ledger
       Must: <= 0.50
       Plan: 0.00
Q-439  Tag: Looks.Photos (breaks: cosmetic)
       Scale: photo tabs that are blurry, stretched, of the wrong campus, or repeat a place
       Meter: photo report + 5-random-college check
       Must: 0
       Plan: 0
Q-440  Tag: Data.NoLoss
       Scale: non-batch colleges / fields changed
       Meter: API diff before / after
       Must: 0
       Plan: 0
```
