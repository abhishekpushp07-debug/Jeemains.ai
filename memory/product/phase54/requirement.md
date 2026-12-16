# Phase 54: Medical colleges 76–100, live in preview, then stop for the owner

Version: phase-54. Medical only (engineering frozen). Same standard, rules and checks as [Phase 53](../phase53/requirement.md), plus every standing rule added up to Phase 53. This completes the owner's "first 100 medical colleges". After this phase the work **stops for the owner's review** ("we'll do only 100 colleges each … we'll see afterwards").

Final held sweep (in this phase, after the batch): one retry each, official sources only, for every held medical college in 1–100 (type, too thin, needs match), and the engineering holds PSG / AU CoE (they stay held if still refused). Engineering imports stay frozen: a settled engineering hold is recorded but **not imported** until the owner unfreezes engineering.

## Functional requirements
- REQ-1204 [event] When the batch `pocket medical_top200 76-100` runs, the system shall import every non-held college in the range into the preview at the Phase 50–51 standard.
- REQ-1205 [unwanted] If a college is held, then the batch shall leave it unimported with its reason.
- REQ-1206 [always] Each imported college's cut-off numbers shall equal Rank → NEET Cut off for the same college, quota, category and round.
- REQ-1207 [event] When the batch finishes, the system shall retry every held medical college in 1–100 once with official sources, and import those that now qualify.
- REQ-1208 [always] A summary file `colleges_program/medical_100_summary.md` shall list all 100 positions: live / held (reason), sections, fees yes / no, photo slots, cut-off tie.
- REQ-1209 [event] When the phase finishes, the system shall export a new release bundle with every live college.
- REQ-1210 [always] Engineering colleges and screens, and medical colleges outside the batch, shall stay unchanged (apart from held colleges imported by the sweep).

## Quality requirements
```
Q-521  Tag: Trust.NoFakeFacts   Scale: published values without a source URL (all live medical)   Meter: Q-434 script   Must: 0   Plan: 0
Q-522  Tag: Trust.Fit           Scale: failing tabs, in place + story (all live medical)   Meter: qa.py, 4 variants   Must: 0   Plan: 0
Q-523  Tag: Looks.Checklist     Scale: tabs missing headline / big number / visual, or raw labels / placeholders   Meter: Q-488 script   Must: 0   Plan: 0
Q-524  Tag: Ops.Medical100      Scale: medical positions 1–100 live   Meter: summary   Must: >= 80   Plan: >= 88
Q-525  Tag: Trust.Connected     Scale: cut-off numbers differing from Rank (all live medical)   Meter: deep-link check   Must: 0   Plan: 0
Q-526  Tag: Looks.Photos        Scale: photos not of the college's own campus, wrong slot, or breaking a rule   Meter: independent visual check on 6 random   Must: 0   Plan: 0
Q-527  Tag: Cost.Total          Scale: AI $ for medical 1–100 (vision + image set)   Meter: ledger   Must: <= 50 (100 × 0.50)   Plan: <= 5
Q-528  Tag: Data.NoLoss         Scale: engineering colleges / fields changed   Meter: API diff   Must: 0   Plan: 0
```
