# Phase 130b: Never blank: owner's research ranges as labelled "andaza", plus Rajasthan's official board site

Version: phase-130b (28 Dec 2026). Owner (28 Dec): "Lekin hume data dena hai ya toh official ya jo maine diya hai. Khali nahi chorna hai range is important." This **supersedes** the P125/plan_v2 ruling "aggregator numbers are never shown to students" (REQ-12506, plan_v2 §ruling): the owner now wants his research ranges shown wherever no official value exists. Official values stay first and are never mixed with estimates. Built on the P130 engine (one engine, two source kinds: `official` and `andaza`).

## Inputs
- `phase125/owner_uploads/claude_closing_rank_ranges_11_states.txt`, section 7 CSV (one row per college × quota × round, low/high per category, tier, conf, rank_type, source key) and its rules (x0.88, x1.35/x1.10, x2.0, round to 100), section 2 (source keys → URLs), section 3 (marks → AIR ranges and anchors), and section 5 (conflicts it rejected).
- Rajasthan: the rajugneet2025.in R1–R6 files already fetched in P129 (recorded as rejected), and that site's own pages naming "Chairman, NEET UG Medical & Dental Admission/Counseling Board, SMS Medical College, Jaipur".
- Owner uploads to come (Gujarat, Karnataka, UP, TN GQ R1) via `phase125/ingest_upload.py`.

## Functional requirements
- REQ-13051 [always] The system shall import the owner's CSV into a separate `andaza` source kind with each row's state, college, course, quota, round, category, low, high, tier, confidence, rank type and source key, applying the doc's own rules exactly as written.
- REQ-13052 [state] While an official value exists for a state, college, course, quota, category and round, the system shall show only the official value.
- REQ-13053 [state] While no official value exists for that cell and an andaza row exists, the system shall show the andaza range "<low> – <high>" in place of "Not published".
- REQ-13054 [always] The system shall mark every andaza value with a visible chip "Andaza · official nahi", plus its tier and the source site names.
- REQ-13055 [event] When a student taps the andaza chip, the system shall show "Yeh official PDF se nahi hai. Owner ki research (<sites>) se range hai. Official file milte hi badal denge."
- REQ-13056 [always] The system shall give andaza values a distinct look (dashed outline, no official source line), never the official style (interpreted).
- REQ-13057 [always] The system shall show the rank type of each andaza range as the doc states it. TN AIR ranges the doc converted from state rank are labelled "Andaza AIR (state rank se convert kiya gaya)".
- REQ-13058 [always] The system shall compute andaza fit bands as Safe below low, Possible within the range and Reach above high, with every such band labelled "andaza".
- REQ-13059 [unwanted] If a value is listed in the doc's section 5 as rejected or conflicting, or is from a 2024/2026 table, then the system shall not import it.
- REQ-13060 [state] While a state has neither official nor andaza values, the system shall show "Abhi data nahi mila" with the official link (no state is ever silently blank).
- REQ-13061 [always] The system shall show a marks → AIR table with the official 2025 points first and the doc's section 3 ranges between them, each range marked andaza.
- REQ-13062 [always] The system shall accept rajugneet2025.in as Rajasthan's official 2025 counselling-board site, with the site's own board page stored as provenance (supersedes REQ-12902 for this domain only).
- REQ-13063 [always] The system shall turn Rajasthan ON from those files after the full-row 0-mismatch check, labelled "NEET UG Medical & Dental Admission/Counseling Board, Rajasthan (rajugneet2025.in, archived)".
- REQ-13064 [event] When an owner-uploaded official file passes intake (2025 cycle, official title, SHA-256) and the full-row check, the system shall replace the andaza values it covers with official values.
- REQ-13065 [always] The system shall store no names or roll numbers from any source.
- REQ-13066 [always] The system shall leave every official value unchanged (snapshot diff 0 on official cells).

## Quality requirements
```
Q-13051  Tag: Data.Honesty (breaks: trust)
         Scale: andaza values shown without the "Andaza · official nahi" chip, or in official style
         Meter: API + UI scan over every state
         Must: 0
         Plan: 0
Q-13052  Tag: Data.ImportFidelity
         Scale: andaza cells differing from the owner's CSV after applying its rules
         Meter: script over every imported cell
         Must: 0
         Plan: 0
Q-13053  Tag: Data.NoBlank (owner: "khali nahi chorna")
         Scale: ON-or-andaza states showing an empty list for a college/category the doc covers
         Meter: script over the 12 states
         Must: 0
         Plan: 0
Q-13054  Tag: Regression.Official
         Scale: changed official values
         Meter: snapshot diff
         Must: 0
         Plan: 0
Q-13055  Tag: Data.FullRow.RJ
         Scale: served Rajasthan values differing from the board's PDFs
         Meter: header-driven second reader, every row
         Must: 0
         Plan: 0
```
AI budget: $0.
