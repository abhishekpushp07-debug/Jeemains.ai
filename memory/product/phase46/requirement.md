# Phase 46: Engineering colleges 51–75, live in preview

Version: phase-46. Same workflow and standing rules as Phases 44–45: [batch_workflow.md](../colleges_program/batch_workflow.md) "Standing rules", and the "OWNER DECISIONS" in [cost_plan.md](../colleges_program/cost_plan.md). No AI, $0 per college, preview only, a new release bundle at the end.

New standing rules from Phase 45:
- **Landscape filter.** The photo picker rejects forests, rivers, hills, valleys, lakes, sunsets and sky, and any photo whose title names a place other than the college or its campus, unless the photo also names a campus building. IIT Mandi's "Burnt Pine Forest Salgi" and "Uhl below IIT Mandi" are the examples.
- **Colleges that no longer admit students** (by their official site) stay held with that reason. No substitute college is listed in their place. SSN (#47) is the example.

## Functional requirements
- REQ-1111 [event] When the batch `pocket engineering_top200 51-75` runs, the system shall import every non-held college in the range into the preview as a new version.
- REQ-1112 [unwanted] If a college is held (needs match, type unknown, no longer admitting, check failed), then the batch shall leave it unimported with its reason.
- REQ-1113 [unwanted] If a photo shows a landscape or a place other than the college without a campus building in its title, then the picker shall reject it.
- REQ-1114 [state] While a college's official website is known from an official source, every published section shall show the "Official website" chip.
- REQ-1115 [always] Each imported college shall be found by search under its common short name and sit in list order in the engineering Top rail.
- REQ-1116 [event] When the batch finishes, the system shall export a new release bundle that includes it.
- REQ-1117 [always] Everything else in the preview shall stay unchanged.

## Quality requirements
```
Q-448  Tag: Trust.NoFakeFacts   Scale: published values without a source URL (batch)   Meter: Q-434 script   Must: 0   Plan: 0
Q-449  Tag: Trust.Fit           Scale: failing tabs   Meter: qa.py, 4 variants   Must: 0   Plan: 0
Q-450  Tag: Content.Coverage    Scale: live sections with real facts per college   Meter: batch report   Must: >= 6 (>= 5 without a Wikidata item)   Plan: >= 8 median
Q-451  Tag: Ops.BatchYield      Scale: colleges imported of 25   Meter: batch report   Must: >= 18   Plan: >= 23
Q-452  Tag: Cost.PerCollege     Scale: AI $ per college   Meter: ledger   Must: <= 0.50   Plan: 0.00
Q-453  Tag: Looks.Photos        Scale: photos of another campus / panoramas / events / people / wildlife / landscapes / repeated places   Meter: photo report + the independent visual check on 5 random colleges + re-check of IIT Mandi   Must: 0   Plan: 0
Q-454  Tag: Data.NoLoss         Scale: non-batch colleges / fields changed   Meter: API diff   Must: 0   Plan: 0
```
