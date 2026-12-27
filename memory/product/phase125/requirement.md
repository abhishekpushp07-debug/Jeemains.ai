# Phase 125: R1 Official file intake and register (NEET UG 2025 state quota)

Version: phase-125 (28 Dec 2026). Plan: plan_v2_rank_first.md P125. Owner: "Build rank first then all, dont stop."

## Goal
Every official 2025 state-quota file we know of is downloaded, unchanged, proven by its URL and SHA-256, stored privately, and classified. Later phases then only parse and verify. Aggregator numbers are never used for students.

## Inputs
- `phase125/official_urls.txt`: 58 official URLs taken from the owner's research PDFs (Kerala CEE, Bihar BCECEB, Maharashtra DMER and s3waas, Gujarat medadmgujarat ncode, Tamil Nadu tnmedicalselection, Karnataka KEA cetonline, MP DME, UP upneet, WB WBMCC).
- `phase125/aggregator_urls_hint_only.txt`: 70 non-official URLs. **Hints only**, never sources.
- `phase125/owner_uploads/`: the 2 PDFs plus their text extracts. Ranges and tiers are hints only.
- The existing MH R1 and BR R1 data, and the paused Delhi stash `p120a-states-paused`.

## Functional requirements
- REQ-12501 [always] The system shall try every official URL by: (1) the pod, (2) the server-side crawl/search tools, (3) a Wayback capture of the exact official URL. For each file it records the method, the URL, the capture time if any, bytes, pages and SHA-256.
- REQ-12502 [always] The system shall store every fetched original unchanged in private Object Storage under `state-quota-2025/<STATE>/`. Only the register and manifests go in the repo.
- REQ-12503 [always] The system shall classify each file (state, round, doc type, course, rank type printed, language, candidate-wise or aggregate) and confirm the **2025 cycle from the text inside the file**. 2024/2026 files are rejected with a reason.
- REQ-12504 [always] The system shall reject any non-official domain, and never store candidate names or roll numbers in any derivative.
- REQ-12505 [always] The system shall write `phase125/register.json` and a Hinglish `phase125/register.md` (state → round → document → found / blocked / missing, plus the exact title to look for).
- REQ-12506 [always] The system shall load the aggregator figures into an internal hints table, used only to flag big differences later, never served.
- REQ-12507 [always] The system shall run big PDFs niced and memory-capped, and checkpoint downloads to Object Storage (restart-safe).
- REQ-12508 [always] The system shall change nothing students see in this phase.

## Quality requirements
```
Q-12501  Tag: Intake.Coverage
         Scale: official URLs with a definitive outcome (fetched+hashed, or failed with a reason per method)
         Meter: register.json
         Must: 58/58
         Plan: 58/58
Q-12502  Tag: Intake.Privacy
         Scale: names/roll numbers in stored derivatives
         Meter: scan
         Must: 0
         Plan: 0
```
