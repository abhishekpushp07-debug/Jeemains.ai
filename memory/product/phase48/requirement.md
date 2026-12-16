# Phase 48: Medical colleges 1–25, live in preview (+ photo vision check)

Version: phase-48. Same workflow and standing rules as Phases 44–47: [batch_workflow.md](../colleges_program/batch_workflow.md) "Standing rules", and the "OWNER DECISIONS" in [cost_plan.md](../colleges_program/cost_plan.md). The first medical batch: NEET, MCC closing ranks, NMC / state types. Pilots AIIMS New Delhi (#1) and Madras Medical College (#16) are inside 1–25 and must stay same-or-richer.

## CTO decision: photo vision check (the one allowed AI use)
Title rules alone failed three times. A University of Hyderabad photo titled "Academic Building" shows a bicycle on a forest path. So every photo candidate that passes the code rules also gets a **yes / no vision check**: a classifier label ("building", "campus area", "interior", "people", "nature", "event", "sign", "other") plus "shows a college campus: yes / no".
- **No text from it ever enters the app.** It only keeps or rejects a photo.
- **Model:** the cheapest vision-capable model on the Emergent Universal Key (Gemini Flash class), at low image detail.
- **Cost:** every call goes in the cost ledger. Hard cap $0.05 per college, which stays inside the owner's $0.50 cap. Target ≤ $0.02.
- **Fallback:** if the check is down or the cap is reached, the photo is not added (outage-safe, live photos never withdrawn by an outage).
- **Darkness:** the vision label replaces the brittle darkness cut-off for photos it calls "building" (for example COEP's dark stone Main building). Truly dim interiors are still rejected.

## Functional requirements
- REQ-1126 [always] Every photo candidate that passes the code rules shall get a vision label before it goes live.
- REQ-1127 [unwanted] If the vision check says the photo does not show a college campus, or labels it people, nature, event, sign or other, then the picker shall reject it.
- REQ-1128 [unwanted] If the vision check is unavailable or the college's vision budget ($0.05) is spent, then the picker shall add no new photo and withdraw no live photo.
- REQ-1129 [always] The cost ledger shall record each college's vision calls and $.
- REQ-1130 [always] The system shall run the vision check over every live photo of colleges 1–100 (engineering) plus AIIMS and MMC, and withdraw (never delete) the ones it rejects.
- REQ-1131 [event] When the batch `pocket medical_top200 1-25` runs, the system shall import every non-held college in the range into the preview as a new version.
- REQ-1132 [always] A medical college's Admission tab shall show MCC closing ranks per quota and category, with PwD rows separate, and MCC round and year as the source.
- REQ-1133 [always] A medical college's type shall come from an official source (NMC college list, a state DME page, the UGC list, or the college's own home page line).
- REQ-1134 [state] While a college's official website is known from an official source, every published section shall show the "Official website" chip.
- REQ-1135 [always] Each imported college shall be found by search under its common short name (for example "AIIMS Jodhpur", "JIPMER", "CMC Vellore", "MAMC", "KGMU", "IMS BHU") and sit in list order in the NEET Top rail.
- REQ-1136 [always] The batch proof file shall be refreshed after any later change to a college, so it matches the live data.
- REQ-1137 [event] When the batch finishes, the system shall export a new release bundle that includes it.

## Quality requirements
```
Q-462  Tag: Trust.NoFakeFacts   Scale: published values without a source URL (batch)   Meter: Q-434 script   Must: 0   Plan: 0
Q-463  Tag: Trust.Fit           Scale: failing tabs   Meter: qa.py, 4 variants   Must: 0   Plan: 0
Q-464  Tag: Content.Coverage    Scale: live sections with real facts per college   Meter: batch report   Must: >= 6 (>= 5 without a Wikidata item)   Plan: >= 7 median
Q-465  Tag: Ops.BatchYield      Scale: colleges imported of 25   Meter: batch report   Must: >= 18   Plan: >= 23
Q-466  Tag: Cost.PerCollege     Scale: AI $ per college (vision check only)   Meter: ledger   Must: <= 0.05   Plan: <= 0.02
Q-467  Tag: Looks.Photos        Scale: live photos not showing the college's own campus, or breaking any photo rule   Meter: independent visual check on 5 random medical colleges + University of Hyderabad + 3 random engineering colleges   Must: 0   Plan: 0
Q-468  Tag: Looks.PhotoYield    Scale: engineering 1–100 colleges with at least 1 photo, after the vision check   Meter: count before / after   Must: no fewer than before the vision pass, minus the rejected bad photos   Plan: more (COEP-style dark buildings come back)
Q-469  Tag: Data.NoLoss         Scale: colleges / fields changed outside the batch and the planned photo pass   Meter: API diff   Must: 0   Plan: 0
```
