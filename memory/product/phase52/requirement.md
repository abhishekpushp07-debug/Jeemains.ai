# Phase 52: Medical colleges 26–50, live in preview (the Phase 50–51 standard)

Version: phase-52. Medical only (engineering frozen). It follows [batch_workflow.md](../colleges_program/batch_workflow.md) "Standing rules" (medical): free-facts engine, no AI writing, vision check for photos (yes / no + slot), MCC cut-offs from the NEET dataset (equal to Rank), Phase 50 presentation (headline + big numbers + visual, in-place reading, hero, Your chance), Phase 51 richness (photo slots, official fees incl. OCR / rendering / "as published", Updates, Hostel life + Campus life with badged representative images).

## Phase 51 fixes first
- **Saveetha's Campus story showed a photo from Włocławek, Poland** ("Center of Technical Sciences…"). Standing rule: a photo is kept only if its title / categories name **this** college (or a landmark Wikidata places at it), **and** nothing in its title, categories or Commons location (Wikidata P17 country / P131) points outside India or to another city. Re-check every live medical photo with this rule (outage-safe, withdraw only).
- **Updates for every live medical college.** For a college not in MCC counselling (CMC Vellore, NIMHANS, Amrita Kochi), Updates shows the NEET (NTA) link plus its own official admissions page and / or its state counselling site. NIMHANS has no MBBS, so its own official admissions page goes there.

## Functional requirements
- REQ-1189 [unwanted] If a photo's title, categories or Commons location point outside India or to another city, then the picker shall reject it.
- REQ-1190 [always] Every live medical college shall have an Updates section with official links and checked dates.
- REQ-1191 [event] When the batch `pocket medical_top200 26-50` runs, the system shall import every non-held college in the range into the preview at the Phase 50–51 standard.
- REQ-1192 [unwanted] If a college is held, then the batch shall leave it unimported with its reason.
- REQ-1193 [always] Each imported college's cut-off numbers shall equal Rank → NEET Cut off for the same college, quota, category and round.
- REQ-1194 [always] Each imported college shall be found by search under its common short name and sit in list order in the NEET Top rail.
- REQ-1195 [event] When the batch finishes, the system shall export a new release bundle that includes it.
- REQ-1196 [always] Engineering colleges and screens shall stay unchanged.

## Quality requirements
```
Q-503  Tag: Trust.NoFakeFacts   Scale: published values without a source URL (batch)   Meter: Q-434 script   Must: 0   Plan: 0
Q-504  Tag: Trust.Fit           Scale: failing tabs, in place + story   Meter: qa.py, 4 variants   Must: 0   Plan: 0
Q-505  Tag: Looks.Checklist     Scale: tabs missing headline / big number / visual, or raw labels / placeholders   Meter: Q-488 script   Must: 0   Plan: 0
Q-506  Tag: Content.Coverage    Scale: published sections per imported college   Meter: count   Must: >= 9 median   Plan: >= 10
Q-507  Tag: Ops.BatchYield      Scale: colleges imported of 25   Meter: batch report   Must: >= 18   Plan: >= 22
Q-508  Tag: Trust.Connected     Scale: cut-off numbers differing from Rank   Meter: deep-link check   Must: 0   Plan: 0
Q-509  Tag: Looks.Photos        Scale: photos not of the college's own campus, wrong slot, or breaking a rule   Meter: independent visual check on 5 random + Saveetha   Must: 0   Plan: 0
Q-510  Tag: Cost.PerCollege     Scale: AI $ per college   Meter: ledger   Must: <= 0.50   Plan: <= 0.05
Q-511  Tag: Data.NoLoss         Scale: engineering colleges / fields changed   Meter: API diff   Must: 0   Plan: 0
```
