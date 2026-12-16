# Phase 53: Medical colleges 51–75, live in preview (the Phase 50–51 standard)

Version: phase-53. Medical only (engineering frozen). Same standard, rules and checks as [Phase 52](../phase52/requirement.md), plus every standing rule added in Phase 52 (batch_workflow.md "Standing rules", medical). Positions 51–75 hold more private, deemed and state colleges, so official fee documents (state brochures, own prospectus, OCR / rendering / "as published") and NMC / UGC types matter most here.

## Functional requirements
- REQ-1197 [event] When the batch `pocket medical_top200 51-75` runs, the system shall import every non-held college in the range into the preview at the Phase 50–51 standard.
- REQ-1198 [unwanted] If a college is held, then the batch shall leave it unimported with its reason.
- REQ-1199 [always] Each imported college's cut-off numbers shall equal Rank → NEET Cut off for the same college, quota, category and round.
- REQ-1200 [always] Every imported college shall have Updates, Hostel life and Campus life, and a Fees section only when an official fee was found.
- REQ-1201 [always] Each imported college shall be found by search under its common short name and sit in list order in the NEET Top rail.
- REQ-1202 [event] When the batch finishes, the system shall export a new release bundle that includes it.
- REQ-1203 [always] Engineering colleges and screens, and medical colleges outside the batch, shall stay unchanged.

## Quality requirements
```
Q-512  Tag: Trust.NoFakeFacts   Scale: published values without a source URL (batch)   Meter: Q-434 script   Must: 0   Plan: 0
Q-513  Tag: Trust.Fit           Scale: failing tabs, in place + story   Meter: qa.py, 4 variants   Must: 0   Plan: 0
Q-514  Tag: Looks.Checklist     Scale: tabs missing headline / big number / visual, or raw labels / placeholders   Meter: Q-488 script   Must: 0   Plan: 0
Q-515  Tag: Content.Coverage    Scale: published sections per imported college   Meter: count   Must: >= 9 median   Plan: >= 10
Q-516  Tag: Ops.BatchYield      Scale: colleges imported of 25   Meter: batch report   Must: >= 18   Plan: >= 22
Q-517  Tag: Trust.Connected     Scale: cut-off numbers differing from Rank   Meter: deep-link check   Must: 0   Plan: 0
Q-518  Tag: Looks.Photos        Scale: photos not of the college's own campus, wrong slot, or breaking a rule   Meter: independent visual check on 5 random   Must: 0   Plan: 0
Q-519  Tag: Cost.PerCollege     Scale: AI $ per college   Meter: ledger   Must: <= 0.50   Plan: <= 0.05
Q-520  Tag: Data.NoLoss         Scale: engineering + non-batch medical colleges / fields changed   Meter: API diff   Must: 0   Plan: 0
```
