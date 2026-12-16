# Phase 45: Engineering colleges 26–50, live in preview

Version: phase-45. The same workflow and rules as [phase44](../phase44/requirement.md): [batch_workflow.md](../colleges_program/batch_workflow.md), the "OWNER DECISIONS" in [cost_plan.md](../colleges_program/cost_plan.md), no AI, $0. Every rule fixed in Phase 44 applies from the start: the official website from official sources, the stricter photo picker (no other campus, no panorama, no event / people / wildlife, captions match), truthful report flags, "Central University" type, and the SOA exception (≥5 sourced sections when the college has no Wikidata item).

## Goal
Engineering top-200 positions 26–50 go live in the preview, one college per pocket, in one background batch. Then a new release bundle.

## Functional requirements
- REQ-1104 [event] When the batch `pocket engineering_top200 26-50` runs, the system shall import every non-held college in the range into the preview as a new version.
- REQ-1105 [unwanted] If a college is held (needs match, type unknown, check failed), then the batch shall leave it unimported with its reason in the batch report.
- REQ-1106 [state] While a college's official website is known from an official source, every published section shall show the "Official website" chip.
- REQ-1107 [always] Each imported college's photos shall be of its own campus, at most 1 per place, with none that are panoramas, events, people or wildlife, and each credited.
- REQ-1108 [always] Each imported college shall be found by search under its common short name and sit in list order in the engineering Top rail.
- REQ-1109 [event] When the batch finishes, the system shall export a new release bundle that includes it.
- REQ-1110 [always] Everything else in the preview shall stay unchanged: earlier colleges, Home, Rapid Fire, Rank, Chapter Stories, Dream, Compare.

## Quality requirements
```
Q-441  Tag: Trust.NoFakeFacts   Scale: published values without a source URL (batch)   Meter: Q-418 script   Must: 0   Plan: 0
Q-442  Tag: Trust.Fit           Scale: failing tabs   Meter: qa.py, 340×720 + 390×844, light + navy   Must: 0   Plan: 0
Q-443  Tag: Content.Coverage    Scale: live sections with real facts per college   Meter: batch report   Must: >= 6 (>= 5 without a Wikidata item)   Plan: >= 8 median
Q-444  Tag: Ops.BatchYield      Scale: colleges imported of 25   Meter: batch report   Must: >= 18   Plan: >= 23
Q-445  Tag: Cost.PerCollege     Scale: AI $ per college   Meter: ledger   Must: <= 0.50   Plan: 0.00
Q-446  Tag: Looks.Photos        Scale: photos of another campus / panoramas / events / people / wildlife / repeated places   Meter: photo report + the independent visual check on 5 random colleges   Must: 0   Plan: 0
Q-447  Tag: Data.NoLoss         Scale: non-batch colleges / fields changed   Meter: API diff   Must: 0   Plan: 0
```
