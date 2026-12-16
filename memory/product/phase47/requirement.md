# Phase 47: Engineering colleges 76–100, live in preview

Version: phase-47. Same workflow and standing rules as Phases 44–46: [batch_workflow.md](../colleges_program/batch_workflow.md) "Standing rules", and the "OWNER DECISIONS" in [cost_plan.md](../colleges_program/cost_plan.md). No AI, $0 per college, preview only, a new release bundle at the end.

New standing rule from Phase 46 (CTO): **photos must name a campus subject.** A photo is kept only when its title or a file category names a campus subject: building, block, hall, main building, gate, library, department, hostel (max 1), auditorium, lecture hall, academic area, campus view, aerial, convocation hall, central facility, or a named campus landmark that Wikidata places at the college. Single trees and plant species (Latin names), award / event shots, rooms that are dim or nearly empty, notice boards and signs are rejected, as well as everything the earlier rules reject. **The honest no-photo fallback beats a weak photo.**

## Functional requirements
- REQ-1118 [unwanted] If a photo's title and categories name no campus subject, then the picker shall reject it.
- REQ-1119 [unwanted] If a photo is too dark (mean brightness of its thumbnail under a set threshold) or shows a notice board or sign, then the picker shall reject it. (interpreted)
- REQ-1120 [event] When the batch `pocket engineering_top200 76-100` runs, the system shall import every non-held college in the range into the preview as a new version.
- REQ-1121 [unwanted] If a college is held, then the batch shall leave it unimported with its reason.
- REQ-1122 [state] While a college's official website is known from an official source, every published section shall show the "Official website" chip.
- REQ-1123 [always] Each imported college shall be found by search under its common short name and sit in list order in the engineering Top rail.
- REQ-1124 [event] When the batch finishes, the system shall export a new release bundle that includes it.
- REQ-1125 [always] Everything else in the preview shall stay unchanged, apart from the planned photo re-pick.

## Quality requirements
```
Q-455  Tag: Trust.NoFakeFacts   Scale: published values without a source URL (batch)   Meter: Q-434 script   Must: 0   Plan: 0
Q-456  Tag: Trust.Fit           Scale: failing tabs   Meter: qa.py, 4 variants   Must: 0   Plan: 0
Q-457  Tag: Content.Coverage    Scale: live sections with real facts per college   Meter: batch report   Must: >= 6 (>= 5 without a Wikidata item)   Plan: >= 8 median
Q-458  Tag: Ops.BatchYield      Scale: colleges imported of 25   Meter: batch report   Must: >= 18   Plan: >= 23
Q-459  Tag: Cost.PerCollege     Scale: AI $ per college   Meter: ledger   Must: <= 0.50   Plan: 0.00
Q-460  Tag: Looks.Photos        Scale: live photos that break any photo rule (other campus, panorama, event, people, wildlife, landscape, tree / plant, dark, sign, repeat)   Meter: independent visual check on 5 random colleges of 76–100 + IIT Delhi + University of Hyderabad + 2 random colleges of 1–75   Must: 0   Plan: 0
Q-461  Tag: Data.NoLoss         Scale: colleges / fields changed outside the batch and the planned re-pick   Meter: API diff   Must: 0   Plan: 0
```
