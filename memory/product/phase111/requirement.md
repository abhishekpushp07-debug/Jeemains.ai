# Phase 111: L5 NEET state quota cutoffs A (UP, Maharashtra, Karnataka, Tamil Nadu, Rajasthan)

Version: phase-111 (26 Dec 2026). Owner: "Launch se pehle top 5 states (UP, MH, KA, TN, RJ) daalo; Bihar and Punjab, Delhi, MP bhi, total 9." Plan: launch_plan.md P111 (states 6–9 and the state UI are in P112).

## Goal
Add official NEET UG 2025 **state quota (85 %)** closing ranks and/or marks for 5 states, from official counselling bodies only. Every row must be traceable to a stored source file. A state goes live only once proven; until then it keeps its official link.

## Facts (26 Dec)
- Today the app has MCC 2025 only (`backend/data/colleges/neet/mcc_2025.json`: AIQ 15 %, deemed, central; 591 colleges; rounds R1–Special).
- `features/rank/neet.py` has 11 state counselling links (no cut-offs). The 5 states here have no link.
- The medical college ids live in Mongo `colleges` (medical type) plus `nmc_seats.json`.
- The disk rule applies: raw PDFs and parse output go in /tmp or object storage, and only compact gz data goes in the repo.

## Sources (official only; root's register, to be confirmed by the builder)
| State | Body | Site (to confirm) |
|---|---|---|
| Uttar Pradesh | DGME UP | upneet.gov.in / dgme.up.gov.in |
| Maharashtra | State CET Cell | medical2025.mahacet.org / cetcell.mahacet.org |
| Karnataka | KEA | cetonline.karnataka.gov.in/kea |
| Tamil Nadu | Selection Committee, DME TN | tnmedicalselection.net / tnhealth.tn.gov.in |
| Rajasthan | RUHS / Rajasthan NEET UG Medical & Dental Admission Board | rajugneet2025.in / ruhsraj.org |

## Functional requirements
- REQ-11101 [always] The system shall store, for each of the 5 states, the original official 2025 files (allotment lists, round-wise closing ranks or cut-off marks), with URL, fetch date and SHA-256, never edited.
- REQ-11102 [always] The system shall parse them into one schema: state, year, round, college (our id + the official name), course (MBBS/BDS), quota (government / private-government / management / NRI / other as officially named), category (official names plus the mapping), closing rank (AIR or state merit, labelled) and/or closing marks, and the source file id.
- REQ-11103 [always] The system shall validate every state:
  - each row ties to a source;
  - ranks rise as rounds move on, where expected;
  - categories map;
  - college counts are close to the official seat matrix.
- REQ-11104 [always] The system shall match each official college name to our medical college id, through an exact table plus reviewed fuzzy matches, with zero silent unmatched rows. Any unmatched name is listed and shown under its official name.
- REQ-11105 [always] The system shall serve `GET /api/rank/neet/state?state=&course=&quota=&category=&round=` with the source line.
- REQ-11106 [state] While a state, round or category isn't officially published or isn't proven, the system shall return "not published" plus the official link, never an estimate.
- REQ-11107 [always] The system shall carry a release flag per state: ON only when its validation passes and its spot-check (20 random rows checked against the source files) is 20/20.
- REQ-11108 [always] The system shall record each state's domicile/eligibility note copied from the official text, with its source.
- REQ-11109 [always] The system shall leave MCC data, JEE data, the NEET Rank UI and everything else unchanged in this phase (the UI comes in P112).

## Quality requirements
```
Q-11101  Tag: Data.Traceable
         Scale: served rows without a source file id
         Meter: data check
         Must: 0
         Plan: 0
Q-11102  Tag: Data.SpotCheck
         Scale: random rows matching the source, per state
         Meter: 20 random rows per state, compared with the stored files by a script plus a human-readable table
         Must: 20/20 for a state to be ON
         Plan: 20/20
Q-11103  Tag: Data.Coverage
         Scale: states ON of 5
         Meter: release flags
         Must: every state either ON or clearly "not published" with the reason in evidence
         Plan: 5/5 ON
```
